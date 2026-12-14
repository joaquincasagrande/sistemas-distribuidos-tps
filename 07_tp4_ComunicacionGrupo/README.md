# TP4 — Comunicación en Grupo (Multicast UDP Atómico)

Implementación práctica de un sistema de comunicación en grupo sobre **sockets UDP** con **IP Multicast**, **coordinador central** para mensajes externos y **entrega atómica** mediante un protocolo de confirmación en dos fases (**2PC**).

## Qué se implementó

- **Grupo cerrado de 3 nodos (`nodo1`, `nodo2`, `nodo3`):**
  - Escuchan el grupo multicast (`224.1.1.1:5007`) y utilizan un socket unicast efímero para confirmaciones y consultas.
  - **`nodo1` ([`Coordinador`](classes/coordinador.py)):** hereda de [`Miembro`](classes/miembro.py), asigna `msg_id` secuenciales (orden total) y coordina las dos fases:
    1. **Fase 1 (`PREPARE`):** difunde el mensaje al grupo con reintentos y espera `ACK`s únicos de los otros 2 miembros.
    2. **Fase 2 (`COMMIT` / `ABORT`):** si todos confirman, emite `COMMIT` y los nodos entregan el mensaje; si vence el timeout sin consenso, emite `ABORT` y todos lo descartan.
  - **Recuperación ante pérdida de decisión (`QUERY` / `STATUS`):** si un miembro permanece en estado `PENDIENTE` tras confirmar, consulta al coordinador en lugar de auto-abortar.
- **4.ª computadora externa ([`Externo`](classes/externo.py) / [externo.py](externo.py)):** fuera del grupo multicast; envía mensajes por unicast al coordinador (`COORDINATOR_PORT=6000`) y recibe el resultado (`COMMIT` o `ABORT`).

## Estructura

```text
07_tp4_ComunicacionGrupo/
├── classes/
│   ├── message_types.py   # Enum MessageTypes y serialización JSON
│   ├── miembro.py         # Clase base Miembro (multicast, pending, 2PC)
│   ├── coordinador.py     # Clase Coordinador(Miembro) (secuenciador + 2PC)
│   └── externo.py         # Clase Externo (cliente unicast fuera del grupo)
├── nodo1.py               # Arranque del coordinador (miembro 1)
├── nodo2.py               # Arranque del miembro 2
├── nodo3.py               # Arranque del miembro 3
├── externo.py             # Arranque de la 4.ª computadora (interactivo o CLI)
├── test_tp4.py            # Pruebas automatizadas (5 tests: 2PC, orden, request_id y límites)
├── Dockerfile
└── docker-compose.yml
```

## Cómo probarlo

### Opción 1: 4 terminales locales
Desde la carpeta `07_tp4_ComunicacionGrupo/`:

1. **Terminal 1 (Coordinador):** `python nodo1.py`
2. **Terminal 2 (Miembro 2):** `python nodo2.py`
3. **Terminal 3 (Miembro 3):** `python nodo3.py`
4. **Terminal 4 (Externo):** `python externo.py` (o envío puntual: `python externo.py "42"`)

- **Inciso b:** escribir un mensaje en `nodo1`, `nodo2` o `nodo3` → los 3 muestran `[COMMIT #...]`.
- **Inciso c:** enviar un mensaje desde `externo.py` → los 3 miembros lo entregan y `externo` recibe `COMMIT`.
- **Inciso a (atomicidad):** cerrar `nodo3` (`Ctrl+C`) y enviar un mensaje → el coordinador emite `ABORT` y ningún nodo lo entrega.

### Opción 2: Docker Compose
Desde la carpeta `07_tp4_ComunicacionGrupo/`:

```powershell
# Levantar los 4 contenedores
docker compose up --build -d

# Ver logs de los 3 miembros del grupo
docker compose logs -f nodo1 nodo2 nodo3

# Enviar un mensaje desde la 4.ª computadora (externo)
docker compose exec externo python externo.py "Hola desde afuera"

# Simular caída de un nodo para verificar atomicidad (ABORT)
docker compose stop nodo3
docker compose exec externo python externo.py "Mensaje sin quorum"

# Detener y limpiar contenedores
docker compose down
```

### Pruebas automatizadas
Desde `07_tp4_ComunicacionGrupo/`:

```powershell
python -m unittest test_tp4.py -v
```

## Alcance omitido intencionalmente
- No se implementa autenticación criptográfica de paquetes (`ACK`, `COMMIT`, `ABORT`, `STATUS`) ni verificación de origen contra atacantes en red: el práctico asume un entorno confiable (red local o bridge Docker) sin nodos maliciosos.

