# Nivel 3: Memoria Compartida Distribuida (Entorno Heterogéneo)

## Arquitectura y funcionamiento

En este nivel se implementa una **Memoria Compartida Distribuida (DSM)** sobre un entorno heterogéneo compuesto por dos nodos con distintos sistemas operativos que comparten estado en tiempo real a través de un almacén en memoria centralizado (**Redis**):

- **Nodo 1 — Linux (`escritor_linux.py` en Ubuntu WSL):** Inicializa y escribe una estructura de datos compartida en Redis bajo una clave común.
- **Nodo 2 — Windows (`lector_windows.py` en Windows nativo):** Lee la estructura almacenada desde el mismo servidor Redis, interpreta los datos generados por Linux y actualiza el estado compartido.

## Salidas de ejecución

### 1. Escritura desde Linux (`python3 escritor_linux.py`)

```text
[Nodo Linux] Estructura escrita en Redis:
{'origen': 'Linux (x86_64)', 'contador': '10', 'estado': 'INICIALIZADO_POR_LINUX'}

[Nodo Windows] Datos leídos desde Redis:
{'origen': 'Linux (x86_64)', 'contador': '35', 'estado': 'MODIFICADO_POR_WINDOWS', 'ultimo_nodo': 'Windows (AMD64)'}

[Nodo Windows] Datos actualizados en Redis:
{'origen': 'Linux (x86_64)', 'contador': '60', 'estado': 'MODIFICADO_POR_WINDOWS', 'ultimo_nodo': 'Windows (AMD64)'}