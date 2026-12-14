<<<<<<< HEAD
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
=======
# Sistemas Distribuidos — Trabajos Prácticos y Laboratorios

**Universidad Tecnológica Nacional (UTN)**  
**Facultad Regional Concepción del Uruguay (FRCU)**  
*Carrera:* Ingeniería en Sistemas de Información  
*Nivel:* 4.° Año — 2.° Cuatrimestre  

---

## 👥 Información del Grupo y Cátedra

- **Cátedra:** Sistemas Distribuidos
- **Equipo Docente:**
  - Ulises Rapallini
  - Ernesto Ledesma
- **Integrantes del Grupo:**
  - Martín Barreto
  - Joaquin Casagrande
  - Juan Pablo Graciani

---

## 📌 Alcance y Propósito del Repositorio

El presente repositorio consolida las implementaciones prácticas, simulaciones distribuidas, laboratorios de infraestructura y pruebas de concepto (PoC) desarrolladas a lo largo de la asignatura **Sistemas Distribuidos**.

### Delimitación de Contenido

1. **Enfoque Práctico:** Este espacio almacena **únicamente el código fuente, archivos de configuración, scripts de compilación y orquestación con Docker Compose** correspondientes a las entregas que requieren implementación.
2. **Documentación Teórica:** Las respuestas a los cuestionarios conceptuales y teóricos no forman parte de este repositorio.
3. **Identificadores Numéricos:** Se asignó un prefijo numérico correlativo (`01_` a `20_`) a cada trabajo para el seguimiento interno.
4. **Excepción de Entrega — TP8 (Servicios con Apache Kafka):** Por requerimientos formales de entrega y la complejidad de su arquitectura basada en microservicios desacoplados (NestJS, React, MongoDB y Apache Kafka), el **Trabajo Práctico N.° 8** se encuentra alojado en su propio repositorio independiente:  
   👉 [TP8-Activacion-de-Servicios-con-Kafka](https://github.com/joaquincasagrande/TP8-Activacion-de-Servicios-con-Kafka)

---

## 🗂️ Estructura General de Carpetas (Planificación Completa)

Estructura global de trabajos prácticos y casos de estudio según las unidades del programa de la cátedra:

```text
.
├── Unidad 1: Introducción y Arquitecturas
│   ├── 01_tp0_Diagnostico
│   ├── 02_tp1_Conceptos_y_Definiciones
│   ├── 03_CasoPractico1_Caracteristicas
│   └── 04_CasoPractico2_Arquitecturas
│
├── Unidad 2: Comunicación en Sistemas Distribuidos
│   ├── 05_CasoPractico3_Paso_Mensajes
│   ├── 06_tp3_Comunicacion
│   ├── 07_tp4_ComunicacionGrupo
│   ├── 08_tp_RPC
│   ├── 09_tp_RMI
│   └── 10_TareaClase_Comunicacion
│
├── Unidad 3: Nombrado en Sistemas Distribuidos
│   ├── 11_tp_Nombrado
│   └── 12_CasoPractico4_Nombrado
│
├── Unidad 4: Sincronización en Sistemas Distribuidos
│   └── 13_tp_Sincronizacion
│
├── Unidad 5: Procesamiento Distribuido
│   ├── 14_tp_Procesamiento_Distribuido
│   └── 15_CasoPractico5_Memoria_Compartida_Distribuida
│
├── Unidad 6: Sistemas de Archivos Distribuidos
│   ├── 16_TareaClase_Sistemas_Archivos_Distribuidos
│   └── 17_CasoPractico6_Sistemas_Archivos_Distribuidos
│
├── Unidad 7: Arquitecturas Distribuidas
│   └── 18_tp_Backend_Loopback
│
├── Unidad 8: Replicación, Consistencia y Disponibilidad
│   └── 19_tp_Replic_Consist_Disp
│
└── Evaluaciones y Exámenes
    └── 20_Parciales_Muestra
```


## 💻 Módulos Prácticos Incluidos en este Repositorio

Carpetas con desarrollo de código e infraestructura presentes en este repositorio de GitHub:

```text
Sistemas-Distribuidos-TPs/
├── 05_CasoPractico3_Paso_Mensajes/
├── 06_tp3_Comunicacion/
├── 07_tp4_ComunicacionGrupo/
├── 08_tp_RPC/
├── 09_tp_RMI/
├── 10_TareaClase_Comunicacion/
├── 11_tp_Nombrado/
├── 12_CasoPractico4_Nombrado/
├── 13_tp_Sincronizacion/
├── 15_CasoPractico5_Memoria_Compartida_Distribuida/
├── 17_CasoPractico6_Sistemas_Archivos_Distribuidos/
└── 18_tp_Backend_Loopback/
```
>>>>>>> c8608059df339910b6d381e2be2080afb7341c8e
