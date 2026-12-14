# Sincronización de Relojes Distribuida - Algoritmo de Berkeley (C++ / Sockets TCP)

Implementación del algoritmo de sincronización interna de Berkeley para **3 computadoras** (1 Nodo Maestro y 2 Nodos Esclavos) comunicadas mediante sockets TCP.

## Arquitectura

* **Computadora 1 (`maestro.cpp`):** Actúa como servidor TCP y coordinador. Recibe las conexiones de los esclavos, difunde su hora local, recolecta los desfases de cada nodo, calcula el promedio global (incluyendo su propio reloj) y envía el ajuste relativo que debe aplicar cada máquina.
* **Computadoras 2 y 3 (`esclavo.cpp`):** Actúan como clientes TCP. Se conectan al maestro, reciben su hora de referencia, calculan y envían su diferencia local (`reloj_local - hora_maestro`), y aplican la corrección recibida.

## Resultados de ejecucion

Terminal 1 — Nodo Maestro (Computadora 1)

=== NODO MAESTRO (COMPUTADORA 1) ===
Reloj local inicial: 180.00 min
Esperando conexion de 2 computadoras esclavas...

[Red] Esclavo #2 conectado
[Red] Esclavo #3 conectado
[Consulta] Esclavo #2 diferencia: -10.00 min
[Consulta] Esclavo #3 diferencia: +25.00 min

[Ajuste Local] Promedio: +5.00 min -> Nuevo reloj maestro: 185.00 min
[Envio] Ajuste a Esclavo #2: +15.00 min
[Envio] Ajuste a Esclavo #3: -20.00 min

Terminal 2 — Nodo Esclavo (Computadora 2)
=== NODO ESCLAVO (COMPUTADORA 2) ===
Reloj local inicial: 170.00 min
[Red] Hora recibida del maestro: 180.00 min
[Calculo] Diferencia enviada: -10.00 min
[Ajuste] Correccion recibida: +15.00 min
[Resultado] Nuevo reloj sincronizado: 185.00 min

Terminal 3 — Nodo Esclavo (Computadora 3)
=== NODO ESCLAVO (COMPUTADORA 3) ===
Reloj local inicial: 205.00 min
[Red] Hora recibida del maestro: 180.00 min
[Calculo] Diferencia enviada: +25.00 min
[Ajuste] Correccion recibida: -20.00 min
[Resultado] Nuevo reloj sincronizado: 185.00 min