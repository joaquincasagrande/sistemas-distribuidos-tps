import redis
import platform

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

# Escribimos una estructura tipo Hash en la memoria compartida de Redis
r.hset("bloque_compartido:100", mapping={
    "origen": f"{platform.system()} ({platform.machine()})",
    "contador": 10,
    "estado": "INICIALIZADO_POR_LINUX"
})

datos = r.hgetall("bloque_compartido:100")
print("[Nodo Linux] Estructura escrita en Redis:")
print(datos)