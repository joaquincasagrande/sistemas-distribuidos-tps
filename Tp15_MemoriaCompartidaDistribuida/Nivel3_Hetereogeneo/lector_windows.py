import redis
import platform

r = redis.Redis(host="localhost", port=6379, decode_responses=True)

# 1. Leer lo que escribió el nodo Linux
datos_previos = r.hgetall("bloque_compartido:100")
print("[Nodo Windows] Datos leídos desde Redis:")
print(datos_previos)

# 2. Modificar el mismo valor compartido
nuevo_contador = int(datos_previos["contador"]) + 25
r.hset("bloque_compartido:100", mapping={
    "contador": nuevo_contador,
    "estado": "MODIFICADO_POR_WINDOWS",
    "ultimo_nodo": f"{platform.system()} ({platform.machine()})"
})

datos_actualizados = r.hgetall("bloque_compartido:100")
print("\n[Nodo Windows] Datos actualizados en Redis:")
print(datos_actualizados)