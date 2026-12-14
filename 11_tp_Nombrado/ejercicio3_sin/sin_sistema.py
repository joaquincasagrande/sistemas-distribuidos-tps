from abc import ABC, abstractmethod
from dataclasses import dataclass
import sys
import time
from typing import Any, Dict, Optional, Tuple


@dataclass
class RecursoFisico:
    uri_sin: str
    tipo: str
    ubicacion_fisica: Dict[str, Any]
    sistema_nativo: str
    timestamp_registro: float


class AdaptadorNombrado(ABC):
    """Interfaz común que deben implementar todos los subsistemas de nombrado nativos."""

    @abstractmethod
    def registrar(self, clave_nativa: str, datos_fisicos: Dict[str, Any]) -> None:
        pass

    @abstractmethod
    def resolver(self, clave_nativa: str) -> Optional[Dict[str, Any]]:
        pass

    @abstractmethod
    def listar(self) -> Dict[str, Dict[str, Any]]:
        pass


class AdaptadorArchivos(AdaptadorNombrado):
    """Conector hacia Sistemas de Archivos Distribuidos (ej. GlusterFS / NFS)."""

    def __init__(self):
        self._tabla_bricks: Dict[str, Dict[str, Any]] = {}

    def registrar(self, clave_nativa: str, datos_fisicos: Dict[str, Any]) -> None:
        self._tabla_bricks[clave_nativa] = datos_fisicos

    def resolver(self, clave_nativa: str) -> Optional[Dict[str, Any]]:
        return self._tabla_bricks.get(clave_nativa)

    def listar(self) -> Dict[str, Dict[str, Any]]:
        return self._tabla_bricks


class AdaptadorProcesos(AdaptadorNombrado):
    """Conector hacia el gestor de procesos distribuidos (Nodo + PID + Cola IPC)."""

    def __init__(self):
        self._tabla_procesos: Dict[str, Dict[str, Any]] = {}

    def registrar(self, clave_nativa: str, datos_fisicos: Dict[str, Any]) -> None:
        self._tabla_procesos[clave_nativa] = datos_fisicos

    def resolver(self, clave_nativa: str) -> Optional[Dict[str, Any]]:
        return self._tabla_procesos.get(clave_nativa)

    def listar(self) -> Dict[str, Dict[str, Any]]:
        return self._tabla_procesos


class AdaptadorServicios(AdaptadorNombrado):
    """Conector hacia directorios de servicios (DNS / Portmapper / Consul)."""

    def __init__(self):
        self._registro_servicios: Dict[str, Dict[str, Any]] = {}

    def registrar(self, clave_nativa: str, datos_fisicos: Dict[str, Any]) -> None:
        self._registro_servicios[clave_nativa] = datos_fisicos

    def resolver(self, clave_nativa: str) -> Optional[Dict[str, Any]]:
        return self._registro_servicios.get(clave_nativa)

    def listar(self) -> Dict[str, Dict[str, Any]]:
        return self._registro_servicios


class AdaptadorMemoria(AdaptadorNombrado):
    """Conector hacia Memoria Compartida Distribuida (DSM - Nodo propietario y dirección virtual)."""

    def __init__(self):
        self._tabla_paginas_dsm: Dict[str, Dict[str, Any]] = {}

    def registrar(self, clave_nativa: str, datos_fisicos: Dict[str, Any]) -> None:
        self._tabla_paginas_dsm[clave_nativa] = datos_fisicos

    def resolver(self, clave_nativa: str) -> Optional[Dict[str, Any]]:
        return self._tabla_paginas_dsm.get(clave_nativa)

    def listar(self) -> Dict[str, Dict[str, Any]]:
        return self._tabla_paginas_dsm


class AdaptadorGenerico(AdaptadorNombrado):
    """Conector extensible para otros recursos distribuidos (sensores IoT, colas, impresoras)."""

    def __init__(self):
        self._recursos: Dict[str, Dict[str, Any]] = {}

    def registrar(self, clave_nativa: str, datos_fisicos: Dict[str, Any]) -> None:
        self._recursos[clave_nativa] = datos_fisicos

    def resolver(self, clave_nativa: str) -> Optional[Dict[str, Any]]:
        return self._recursos.get(clave_nativa)

    def listar(self) -> Dict[str, Dict[str, Any]]:
        return self._recursos


class SistemaNombradoIntegral:
    """Interfaz unificada entre sistemas de nombrado heterogéneos y el sistema distribuido."""

    def __init__(self, ttl_cache_segundos: int = 5):
        self.ttl = ttl_cache_segundos
        self.adaptadores: Dict[str, Tuple[str, AdaptadorNombrado]] = {
            "archivo": ("DFS-GlusterFS", AdaptadorArchivos()),
            "proceso": ("GestorProcesos-SD", AdaptadorProcesos()),
            "servicio": ("DNS-Portmapper", AdaptadorServicios()),
            "memoria": ("DSM-Redis/NUMA", AdaptadorMemoria()),
            "otro": ("DirectorioRecursos-IoT", AdaptadorGenerico()),
        }
        self._cache: Dict[str, Tuple[RecursoFisico, float]] = {}

    def _parsear_uri(self, uri: str) -> Tuple[str, str]:
        if not uri.startswith("sin://"):
            raise ValueError(f"URI inválida (debe iniciar con 'sin://'): {uri}")
        cuerpo = uri[len("sin://") :]
        partes = cuerpo.split("/", 1)
        if len(partes) != 2 or not partes[1]:
            raise ValueError(f"Formato esperado 'sin://<tipo>/<dominio>/<recurso>': {uri}")
        tipo, clave_nativa = partes[0].lower(), partes[1]
        if tipo not in self.adaptadores:
            raise ValueError(f"Tipo de recurso no soportado '{tipo}'. Válidos: {list(self.adaptadores.keys())}")
        return tipo, clave_nativa

    def registrar_recurso(self, uri: str, ubicacion_fisica: Dict[str, Any]) -> None:
        tipo, clave_nativa = self._parsear_uri(uri)
        nombre_sistema, adaptador = self.adaptadores[tipo]
        adaptador.registrar(clave_nativa, ubicacion_fisica)
        # Invalidar caché si existía una versión previa (soporte a migración)
        self._cache.pop(uri, None)
        print(f"[SIN-BIND] {uri}  ==>  [{nombre_sistema}] {ubicacion_fisica}")

    def resolver(self, uri: str) -> RecursoFisico:
        ahora = time.time()
        if uri in self._cache:
            recurso, expira = self._cache[uri]
            if ahora < expira:
                print(f"[SIN-CACHE HIT]  {uri} -> {recurso.ubicacion_fisica}")
                return recurso

        tipo, clave_nativa = self._parsear_uri(uri)
        nombre_sistema, adaptador = self.adaptadores[tipo]
        datos = adaptador.resolver(clave_nativa)
        if datos is None:
            raise KeyError(f"Recurso no encontrado en {nombre_sistema}: {uri}")

        recurso = RecursoFisico(
            uri_sin=uri,
            tipo=tipo,
            ubicacion_fisica=datos,
            sistema_nativo=nombre_sistema,
            timestamp_registro=ahora,
        )
        self._cache[uri] = (recurso, ahora + self.ttl)
        print(f"[SIN-RESOLVE]    {uri}  ==>  [{nombre_sistema}] {datos}")
        return recurso

    def migrar_recurso(self, uri: str, nueva_ubicacion: Dict[str, Any]) -> None:
        """Actualiza la ubicación física manteniendo intacto el nombre lógico SIN."""
        print(f"\n[SIN-MIGRACIÓN] Moviendo recurso {uri} sin alterar su identificador lógico...")
        self.registrar_recurso(uri, nueva_ubicacion)


def ejecutar_demo():
    sin = SistemaNombradoIntegral(ttl_cache_segundos=10)

    print("=== 1. REGISTRO UNIFICADO DE RECURSOS HETEROGÉNEOS ===")
    sin.registrar_recurso(
        "sin://archivo/datalink/documentos/contrato.pdf",
        {"volumen": "datavolume", "bricks": ["node1:/data/brick1", "node2:/data/brick1"], "montaje": "/mnt/dfs/documentos/contrato.pdf"},
    )
    sin.registrar_recurso(
        "sin://proceso/cluster-utn/worker-calculo-01",
        {"nodo": "192.168.10.12", "pid": 4821, "estado": "RUNNING", "canal_ipc": "tcp://192.168.10.12:7001"},
    )
    sin.registrar_recurso(
        "sin://servicio/produccion/autenticacion-ldap",
        {"host": "auth.utn.local", "ip": "10.0.2.15", "puerto": 389, "protocolo": "LDAP/TCP"},
    )
    sin.registrar_recurso(
        "sin://memoria/dsm-cluster/matriz-compartida-A",
        {"nodo_propietario": "nodo1-linux", "direccion_base": "0x1000", "tamanio_bytes": 4096, "consistencia": "secuencial"},
    )
    sin.registrar_recurso(
        "sin://otro/planta-frcu/sensor-temperatura-rack2",
        {"gateway": "mqtt://10.0.5.90:1883", "topico": "utn/frcu/rack2/temp", "unidad": "Celsius"},
    )

    print("\n=== 2. RESOLUCIÓN TRANSPARENTE Y PRUEBA DE CACHÉ ===")
    sin.resolver("sin://archivo/datalink/documentos/contrato.pdf")
    sin.resolver("sin://archivo/datalink/documentos/contrato.pdf")  # Segunda lectura sale desde caché
    sin.resolver("sin://proceso/cluster-utn/worker-calculo-01")
    sin.resolver("sin://servicio/produccion/autenticacion-ldap")
    sin.resolver("sin://memoria/dsm-cluster/matriz-compartida-A")
    sin.resolver("sin://otro/planta-frcu/sensor-temperatura-rack2")

    print("\n=== 3. INDEPENDENCIA DE UBICACIÓN (MIGRACIÓN DE PROCESO) ===")
    sin.migrar_recurso(
        "sin://proceso/cluster-utn/worker-calculo-01",
        {"nodo": "192.168.10.19", "pid": 9104, "estado": "MIGRATED_RUNNING", "canal_ipc": "tcp://192.168.10.19:7001"},
    )
    sin.resolver("sin://proceso/cluster-utn/worker-calculo-01")


if __name__ == "__main__":
    if "--interactivo" in sys.argv:
        sin = SistemaNombradoIntegral()
        while True:
            opcion = input("\n[1] Registrar  [2] Resolver  [3] Demo completa  [0] Salir > ").strip()
            if opcion == "1":
                u = input("URI (sin://<tipo>/<ruta>): ").strip()
                loc = input("Ubicación física (ej. nodo2:8080): ").strip()
                sin.registrar_recurso(u, {"endpoint": loc})
            elif opcion == "2":
                u = input("URI a resolver: ").strip()
                try:
                    sin.resolver(u)
                except Exception as e:
                    print("Error:", e)
            elif opcion == "3":
                ejecutar_demo()
            elif opcion == "0":
                break
    else:
        ejecutar_demo()