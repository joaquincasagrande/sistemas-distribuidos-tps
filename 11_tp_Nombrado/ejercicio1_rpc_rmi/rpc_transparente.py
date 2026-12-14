import json
import math
import socket
import threading
import time

PORTMAPPER_HOST = "127.0.0.1"
PORTMAPPER_PORT = 9000


class PortmapperRPC:
    """Servicio de directorio que mapea nombres de procedimientos a (host, puerto_dinamico)."""

    def __init__(self, host=PORTMAPPER_HOST, port=PORTMAPPER_PORT):
        self.host = host
        self.port = port
        self.tabla_servicios = {}
        self.lock = threading.Lock()

    def iniciar(self):
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((self.host, self.port))
        srv.listen(10)
        print(f"[Portmapper] Escuchando en puerto fijo {self.port}...")
        while True:
            conn, _ = srv.accept()
            threading.Thread(target=self._atender, args=(conn,), daemon=True).start()

    def _atender(self, conn):
        with conn:
            req = json.loads(conn.recv(4096).decode("utf-8"))
            accion = req.get("accion")
            with self.lock:
                if accion == "REGISTER":
                    proc = req["procedimiento"]
                    self.tabla_servicios[proc] = (req["host"], req["port"])
                    print(f"[Portmapper] Registrado '{proc}' -> {req['host']}:{req['port']}")
                    resp = {"status": "OK"}
                elif accion == "LOOKUP":
                    proc = req["procedimiento"]
                    destino = self.tabla_servicios.get(proc)
                    resp = {"status": "OK", "destino": destino} if destino else {"status": "NOT_FOUND"}
                else:
                    resp = {"status": "ERROR"}
            conn.sendall(json.dumps(resp).encode("utf-8"))


class ServidorRPC:
    """Servidor que expone procedimientos en un puerto dinámico asignado por el SO."""

    def __init__(self, host="127.0.0.1"):
        self.host = host
        self.procedimientos = {}
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # Puerto 0 indica al sistema operativo que asigne un puerto efímero libre
        self.sock.bind((self.host, 0))
        self.puerto_dinamico = self.sock.getsockname()[1]

    def registrar_procedimiento(self, nombre, funcion):
        self.procedimientos[nombre] = funcion
        with socket.create_connection((PORTMAPPER_HOST, PORTMAPPER_PORT)) as s:
            msg = {
                "accion": "REGISTER",
                "procedimiento": nombre,
                "host": self.host,
                "port": self.puerto_dinamico,
            }
            s.sendall(json.dumps(msg).encode("utf-8"))
            s.recv(1024)

    def iniciar(self):
        self.sock.listen(10)
        print(f"[ServidorRPC] Escuchando en puerto dinámico {self.puerto_dinamico}...")
        while True:
            conn, _ = self.sock.accept()
            threading.Thread(target=self._ejecutar_llamada, args=(conn,), daemon=True).start()

    def _ejecutar_llamada(self, conn):
        with conn:
            req = json.loads(conn.recv(4096).decode("utf-8"))
            proc = req["procedimiento"]
            args = req["args"]
            if proc in self.procedimientos:
                resultado = self.procedimientos[proc](*args)
                resp = {"status": "OK", "resultado": resultado}
            else:
                resp = {"status": "ERROR", "mensaje": f"Procedimiento {proc} no existe"}
            conn.sendall(json.dumps(resp).encode("utf-8"))


class ClienteRPCStub:
    """Stub transparente: el cliente invoca métodos locales y el stub resuelve red y puertos."""

    def __init__(self, pm_host=PORTMAPPER_HOST, pm_port=PORTMAPPER_PORT):
        self.pm_host = pm_host
        self.pm_port = pm_port

    def _resolver_puerto(self, nombre_proc):
        with socket.create_connection((self.pm_host, self.pm_port)) as s:
            s.sendall(json.dumps({"accion": "LOOKUP", "procedimiento": nombre_proc}).encode("utf-8"))
            resp = json.loads(s.recv(4096).decode("utf-8"))
        if resp["status"] != "OK":
            raise RuntimeError(f"No se pudo resolver el procedimiento remoto: {nombre_proc}")
        return tuple(resp["destino"])

    def __getattr__(self, nombre_proc):
        def llamada_remota(*args):
            host, puerto = self._resolver_puerto(nombre_proc)
            print(f"[ClientStub] '{nombre_proc}' resuelto dinámicamente a {host}:{puerto}")
            with socket.create_connection((host, puerto)) as s:
                s.sendall(json.dumps({"procedimiento": nombre_proc, "args": args}).encode("utf-8"))
                resp = json.loads(s.recv(4096).decode("utf-8"))
            return resp["resultado"]

        return llamada_remota


if __name__ == "__main__":
    threading.Thread(target=PortmapperRPC().iniciar, daemon=True).start()
    time.sleep(0.2)

    srv = ServidorRPC()
    threading.Thread(target=srv.iniciar, daemon=True).start()
    srv.registrar_procedimiento("factorial", lambda n: math.factorial(n))
    srv.registrar_procedimiento("convertir_usd_ars", lambda usd, cotiz: round(usd * cotiz, 2))
    time.sleep(0.2)

    # El cliente NO conoce puertos ni IPs de los servidores; solo usa nombres lógicos
    rpc = ClienteRPCStub()
    print("\n--- Invocaciones RPC Transparentes ---")
    print("Resultado factorial(6):", rpc.factorial(6))
    print("Resultado convertir_usd_ars(150, 1180.5):", rpc.convertir_usd_ars(150, 1180.5))
    