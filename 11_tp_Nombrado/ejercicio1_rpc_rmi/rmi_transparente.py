import json
import socket
import threading
import time

REGISTRY_HOST = "127.0.0.1"
REGISTRY_PORT = 9100


class RMIRegistry:
    """Directorio de objetos remotos (equivalente a java.rmi.registry)."""

    def __init__(self, host=REGISTRY_HOST, port=REGISTRY_PORT):
        self.host = host
        self.port = port
        self.objetos = {}
        self.lock = threading.Lock()

    def iniciar(self):
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((self.host, self.port))
        srv.listen(10)
        print(f"[RMIRegistry] Activo en puerto fijo {self.port}...")
        while True:
            conn, _ = srv.accept()
            threading.Thread(target=self._atender, args=(conn,), daemon=True).start()

    def _atender(self, conn):
        with conn:
            req = json.loads(conn.recv(4096).decode("utf-8"))
            with self.lock:
                if req["accion"] == "BIND":
                    uri = req["uri"]
                    self.objetos[uri] = {
                        "host": req["host"],
                        "port": req["port"],
                        "metodos": req["metodos"],
                    }
                    print(f"[RMIRegistry] Objeto enlazado '{uri}' -> {req['host']}:{req['port']}")
                    resp = {"status": "OK"}
                elif req["accion"] == "LOOKUP":
                    ref = self.objetos.get(req["uri"])
                    resp = {"status": "OK", "referencia": ref} if ref else {"status": "NOT_FOUND"}
                else:
                    resp = {"status": "ERROR"}
            conn.sendall(json.dumps(resp).encode("utf-8"))


class ServidorRMI:
    """Aloja instancias de objetos remotos y despacha métodos mediante un Skeleton."""

    def __init__(self, host="127.0.0.1"):
        self.host = host
        self.instancias = {}
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.bind((self.host, 0))
        self.puerto_dinamico = self.sock.getsockname()[1]

    def exportar_objeto(self, uri, objeto):
        self.instancias[uri] = objeto
        metodos = [m for m in dir(objeto) if not m.startswith("_") and callable(getattr(objeto, m))]
        with socket.create_connection((REGISTRY_HOST, REGISTRY_PORT)) as s:
            msg = {
                "accion": "BIND",
                "uri": uri,
                "host": self.host,
                "port": self.puerto_dinamico,
                "metodos": metodos,
            }
            s.sendall(json.dumps(msg).encode("utf-8"))
            s.recv(1024)

    def iniciar(self):
        self.sock.listen(10)
        print(f"[SkeletonRMI] Despachando objetos en puerto dinámico {self.puerto_dinamico}...")
        while True:
            conn, _ = self.sock.accept()
            threading.Thread(target=self._skeleton_dispatch, args=(conn,), daemon=True).start()

    def _skeleton_dispatch(self, conn):
        with conn:
            req = json.loads(conn.recv(4096).decode("utf-8"))
            obj = self.instancias.get(req["uri"])
            metodo = getattr(obj, req["metodo"])
            resultado = metodo(*req["args"])
            conn.sendall(json.dumps({"resultado": resultado}).encode("utf-8"))


class RemoteObjectProxy:
    """Proxy local que oculta la serialización y conexión TCP al cliente."""

    def __init__(self, uri, host, port, metodos_validos):
        self._uri = uri
        self._host = host
        self._port = port
        self._metodos = metodos_validos

    def __getattr__(self, nombre_metodo):
        if nombre_metodo not in self._metodos:
            raise AttributeError(f"El objeto remoto '{self._uri}' no expone '{nombre_metodo}'")

        def invocar(*args):
            with socket.create_connection((self._host, self._port)) as s:
                payload = {"uri": self._uri, "metodo": nombre_metodo, "args": args}
                s.sendall(json.dumps(payload).encode("utf-8"))
                return json.loads(s.recv(4096).decode("utf-8"))["resultado"]

        return invocar


class Naming:
    @staticmethod
    def lookup(uri):
        with socket.create_connection((REGISTRY_HOST, REGISTRY_PORT)) as s:
            s.sendall(json.dumps({"accion": "LOOKUP", "uri": uri}).encode("utf-8"))
            resp = json.loads(s.recv(4096).decode("utf-8"))
        if resp["status"] != "OK":
            raise RuntimeError(f"Objeto remoto no encontrado: {uri}")
        ref = resp["referencia"]
        print(f"[Naming.lookup] '{uri}' resuelto a {ref['host']}:{ref['port']} (métodos: {ref['metodos']})")
        return RemoteObjectProxy(uri, ref["host"], ref["port"], ref["metodos"])


# --- Ejemplo de Objeto de Negocio Remoto ---
class CuentaBancariaRemota:
    def __init__(self, titular, saldo_inicial=0):
        self.titular = titular
        self.saldo = saldo_inicial

    def depositar(self, monto):
        self.saldo += monto
        return f"Depósito de ${monto} acreditado. Nuevo saldo: ${self.saldo}"

    def consultar_saldo(self):
        return f"Titular: {self.titular} | Saldo actual: ${self.saldo}"


if __name__ == "__main__":
    threading.Thread(target=RMIRegistry().iniciar, daemon=True).start()
    time.sleep(0.2)

    srv_rmi = ServidorRMI()
    threading.Thread(target=srv_rmi.iniciar, daemon=True).start()
    srv_rmi.exportar_objeto("rmi://banco-utn/cuenta-01", CuentaBancariaRemota("Juan Pablo Graciani", 5000))
    time.sleep(0.2)

    print("\n--- Invocaciones RMI Transparentes ---")
    cuenta = Naming.lookup("rmi://banco-utn/cuenta-01")
    print(cuenta.consultar_saldo())
    print(cuenta.depositar(2500))
    print(cuenta.consultar_saldo())