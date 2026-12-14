import requests
import time

URL_MEMORIA = "http://nodo1:5000/memoria"

print("--- Nodo 2 iniciando acceso a Memoria Compartida Distribuida ---")

# 1. Leer estado inicial
resp = requests.get(URL_MEMORIA)
estado_inicial = resp.json()
print(f"[Lectura inicial en Nodo 2] {estado_inicial}")

# 2. Modificar el valor compartido
nuevo_valor = estado_inicial["valor"] + 42
print(f"[Escritura desde Nodo 2] Escribiendo valor {nuevo_valor} en dirección {estado_inicial['direccion']}...")
resp_post = requests.post(URL_MEMORIA, json={"valor": nuevo_valor, "nodo": "nodo2"})
print(f"[Respuesta del gestor DSM] {resp_post.json()}")

# 3. Verificar coherencia leyendo nuevamente
time.sleep(1)
resp_final = requests.get(URL_MEMORIA)
print(f"[Lectura de verificación en Nodo 2] {resp_final.json()}")
