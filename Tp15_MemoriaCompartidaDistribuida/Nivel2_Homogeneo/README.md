# Nivel 2: Memoria Compartida Distribuida (Entorno Homogéneo)

## Arquitectura y funcionamiento

En este nivel se implementa una simulación de **Memoria Compartida Distribuida (DSM)** sobre un entorno homogéneo compuesto por dos contenedores Docker (`nodo1` y `nodo2`) ejecutando la misma imagen base (`python:3.11-slim`) e interconectados a través de una red bridge dedicada (`dsmnet`):

- **`nodo1` (`nodo1_server.py`):** Actúa como gestor y propietario de la región de memoria compartida (dirección virtual `0x1000`), exponiendo operaciones de lectura (`GET`) y escritura (`POST`) mediante HTTP/REST.
- **`nodo2` (`nodo2_client.py`):** Actúa como nodo remoto que consulta el estado inicial de la dirección `0x1000`, envía una operación de escritura (`valor = 42`) y vuelve a leer la dirección para verificar la consistencia del dato.

## Salida de ejecución (`nodo2_client.py`)

```text
--- Nodo 2 iniciando acceso a Memoria Compartida Distribuida ---
[Lectura inicial en Nodo 2] {'direccion': '0x1000', 'ultimo_escritor': 'nodo1 (inicial)', 'valor': 0} {'direccion': '0x1000', 'ultimo_escritor': 'nodo1 (inicial)', 'valor': 0}
[Escritura desde Nodo 2] Escribiendo valor 42 en dirección 0x1000...
[Respuesta del gestor DSM] {'estado': {'direccion': '0x1000', 'ultimo_escritor': 'nodo2', 'valor': 42}, 'mensaje': 'Memoria actualizada correctamente'}
[Lectura de verificación en Nodo 2] {'direccion': '0x1000', 'ultimo_escritor': 'nodo2', 'valor': 42}