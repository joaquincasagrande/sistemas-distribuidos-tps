# TP 11: Nombres y Direcciones en Sistemas Distribuidos
**Cátedra:** Sistemas Distribuidos — 4to año (Ingeniería en Sistemas de Información — UTN FRCU)  
**Docentes:** Ing. Mg. Ulises Rapallini / Ernesto Ledesma  
**Alumno:** Barreto martin, Casagrande Joaquin, Juan Pablo Graciani 


---

## Estructura del Proyecto

```text
11_tp_Nombrado/
├── ejercicio1_rpc_rmi/
│   ├── rpc_transparente.py   # Implementación RPC con Portmapper y puertos efímeros
│   └── rmi_transparente.py   # Implementación RMI con Registry, Stub/Proxy y Skeleton
├── ejercicio3_sin/
│   └── sin_sistema.py        # Sistema de Nombrado Integral (SIN) con caché TTL y adaptadores
└── README.md                 # Documentación, diseño, comparación teórica y resultados de ejecución
```

---

## Ejercicio 1: Diseño e Implementación de RPC y RMI Transparentes

### Arquitectura y Mecanismo de Resolución

Para brindar **transparencia de acceso y de ubicación**, los clientes invocan procedimientos o métodos remotos utilizando únicamente nombres lógicos, sin conocer direcciones IP ni puertos físicos de los servidores:

```text
  [1. Registro al iniciar (puerto dinámico OS: 0 -> ej. 58542 / 58218)]
  Servidor RPC / Objeto RMI  ------------------->  Portmapper (9000) / RMI Registry (9100)
                                                          ^
  [2. Consulta por nombre lógico]                         |
  Cliente (Stub / Proxy)  --------------------------------+
       |  (Obtiene IP + Puerto dinámico)
       v
  [3. Invocación transparente]
  Servidor RPC / Skeleton RMI  --->  Ejecuta procedimiento o método y devuelve resultado
```

1. **Resolución de puertos:** Los servidores enlazan su socket en el puerto `0` (`bind(("127.0.0.1", 0))`), delegando al sistema operativo la asignación de un **puerto efímero libre** en tiempo de ejecución, lo que evita colisiones de puertos estáticos.
2. **Resolución de nombres:**
   - **En RPC (`rpc_transparente.py`):** El servidor registra `(nombre_procedimiento, host, puerto_dinamico)` en el **Portmapper** (puerto fijo `9000`). El `ClienteRPCStub` intercepta la llamada local mediante `__getattr__`, consulta el puerto al Portmapper por nombre de procedimiento y abre el socket TCP de forma transparente.
   - **En RMI (`rmi_transparente.py`):** El servidor instancia objetos remotos, los asocia a un URI lógico (`rmi://banco-utn/cuenta-01`) en el **RMI Registry** (puerto fijo `9100`) y atiende las invocaciones mediante un **Skeleton**. El cliente ejecuta `Naming.lookup(...)` y obtiene un `RemoteObjectProxy` local con los métodos remotos.

### Ejecución y Resultados Obtenidos

**1A. RPC Transparente (`py .\ejercicio1_rpc_rmi\rpc_transparente.py`):**
```text
[Portmapper] Escuchando en puerto fijo 9000...
[ServidorRPC] Escuchando en puerto dinámico 58542...
[Portmapper] Registrado 'factorial' -> 127.0.0.1:58542
[Portmapper] Registrado 'convertir_usd_ars' -> 127.0.0.1:58542

--- Invocaciones RPC Transparentes ---
[ClientStub] 'factorial' resuelto dinámicamente a 127.0.0.1:58542
Resultado factorial(6): 720
[ClientStub] 'convertir_usd_ars' resuelto dinámicamente a 127.0.0.1:58542
Resultado convertir_usd_ars(150, 1180.5): 177075.0
```

**1B. RMI Transparente (`py .\ejercicio1_rpc_rmi\rmi_transparente.py`):**
```text
[RMIRegistry] Activo en puerto fijo 9100...
[SkeletonRMI] Despachando objetos en puerto dinámico 58218...
[RMIRegistry] Objeto enlazado 'rmi://banco-utn/cuenta-01' -> 127.0.0.1:58218

--- Invocaciones RMI Transparentes ---
[Naming.lookup] 'rmi://banco-utn/cuenta-01' resuelto a 127.0.0.1:58218 (métodos: ['consultar_saldo', 'depositar'])
Titular: Juan Pablo Graciani | Saldo actual: $5000
Depósito de $2500 acreditado. Nuevo saldo: $7500
Titular: Juan Pablo Graciani | Saldo actual: $7500
```

---

## Ejercicio 2: Comparación entre DNS y GNS

| Característica | DNS (*Domain Name System*) | GNS (*Global Name Service* - DEC) |
| :--- | :--- | :--- |
| **Propósito principal** | Traducir nombres de dominio jerárquicos de Internet a direcciones IP y registros de recursos. | Servicio de nombres global diseñado para perdurar a largo plazo soportando reorganizaciones estructurales del árbol. |
| **Identificación de nodos** | Basada exclusivamente en la ruta jerárquica del dominio (ej. `frcu.utn.edu.ar`). | Cada directorio posee un **Identificador de Directorio (DI)** único e invariable, independiente de su posición en el árbol. |
| **Reorganización / Fusión de árboles** | Compleja: modificar la jerarquía superior invalida los nombres previos y obliga a reconfigurar zonas y enlaces. | Nativa y transparente: permite fusionar dos árboles globales (ej. fusión de dos organizaciones) sin invalidar nombres antiguos mediante tablas de directorios bien conocidos. |
| **Mecanismo de resolución** | Navegación iterativa y recursiva desde servidores raíz con delegación de zonas y caché por TTL. | Resolución mediante tablas de directorios locales/globales que mapean el `DI` invariable a la ubicación física actual del directorio. |
| **Adopción y escala** | Estándar mundial de Internet con millones de servidores delegados. | Diseño experimental histórico (base conceptual para sistemas modernos con IDs persistentes). |

### Ventajas y Desventajas

- **DNS:**
  - *Ventajas:* Alta escalabilidad horizontal mediante delegación de zonas; bajo tiempo de respuesta gracias al almacenamiento en caché distribuido con TTL; tolerancia a fallos mediante servidores primarios y secundarios replicados.
  - *Desventajas:* Rigidez ante cambios estructurales en la jerarquía (renombrar un dominio raíz rompe las referencias previas); propagación demorada de cambios por expiración de caché (TTL); originalmente carecía de autenticación nativa (requirió extensiones como DNSSEC).
- **GNS:**
  - *Ventajas:* Independencia total frente a reestructuraciones del espacio de nombres gracias a los `DI` inmutables; soporta la fusión de árboles administrativos independientes sin colisiones ni pérdida de referencias históricas.
  - *Desventajas:* Mayor complejidad administrativa y sobrecarga de mantenimiento en las tablas de directorios bien conocidos (*well-known directory tables*) a medida que crecen las reorganizaciones históricas; no logró adopción masiva frente a DNS.

---

## Ejercicio 3: Sistema de Nombrado Integral (SIN)

### Análisis y Diseño de la Arquitectura

En un sistema distribuido heterogéneo conviven múltiples subsistemas de nombrado incompatibles entre sí (rutas POSIX/DFS para archivos, PIDs por nodo para procesos, IP:puerto/DNS para servicios, direcciones virtuales para memoria compartida). El **Sistema de Nombrado Integral (SIN)** actúa como una capa intermedia (*Middleware / Facade*) que unifica el acceso bajo el esquema URI **`sin://<tipo_recurso>/<dominio>/<identificador>`**:

```text
                        +---------------------------------------+
                        |   Aplicación / Cliente Distribuido    |
                        +-------------------+-------------------+
                                            |  sin://archivo/datalink/documentos/contrato.pdf
                                            v
+---------------------------------------------------------------------------------------+
|                        SISTEMA DE NOMBRADO INTEGRAL (SIN)                             |
|  1. Parser de URI   -->   2. Caché con TTL   -->   3. Enrutador de Adaptadores        |
+-------+-------------------+-------------------+-------------------+-------------------+
        |                   |                   |                   |
        v                   v                   v                   v
+---------------+   +---------------+   +---------------+   +---------------+
| Adaptador     |   | Adaptador     |   | Adaptador     |   | Adaptador     |
| ARCHIVOS      |   | PROCESOS      |   | SERVICIOS     |   | MEMORIA / OTRO|
| (Gluster/DFS) |   | (Nodo + PID)  |   | (DNS/Portmap) |   | (DSM / IoT)   |
+---------------+   +---------------+   +---------------+   +---------------+
```

- **Extensibilidad:** Cada subsistema nativo implementa la interfaz abstracta `AdaptadorNombrado` (`registrar`, `resolver`, `listar`), permitiendo incorporar nuevos tipos de recursos sin modificar el núcleo del SIN.
- **Rendimiento:** Incorpora caché local con expiración por TTL (`[SIN-CACHE HIT]`) para evitar consultas repetitivas a los adaptadores subyacentes.
- **Independencia de ubicación:** Permite migrar un recurso físico (ej. reubicar un proceso de `192.168.10.12` a `192.168.10.19`) invalidando la caché y actualizando el enlace interno sin alterar su URI lógica `sin://...`.

### Ejecución y Resultados Obtenidos (`py .\ejercicio3_sin\sin_sistema.py`)

```text
=== 1. REGISTRO UNIFICADO DE RECURSOS HETEROGÉNEOS ===
[SIN-BIND] sin://archivo/datalink/documentos/contrato.pdf  ==>  [DFS-GlusterFS] {'volumen': 'datavolume', 'bricks': ['node1:/data/brick1', 'node2:/data/brick1'], 'montaje': '/mnt/dfs/documentos/contrato.pdf'}
[SIN-BIND] sin://proceso/cluster-utn/worker-calculo-01  ==>  [GestorProcesos-SD] {'nodo': '192.168.10.12', 'pid': 4821, 'estado': 'RUNNING', 'canal_ipc': 'tcp://192.168.10.12:7001'}
[SIN-BIND] sin://servicio/produccion/autenticacion-ldap  ==>  [DNS-Portmapper] {'host': 'auth.utn.local', 'ip': '10.0.2.15', 'puerto': 389, 'protocolo': 'LDAP/TCP'}
[SIN-BIND] sin://memoria/dsm-cluster/matriz-compartida-A  ==>  [DSM-Redis/NUMA] {'nodo_propietario': 'nodo1-linux', 'direccion_base': '0x1000', 'tamanio_bytes': 4096, 'consistencia': 'secuencial'}
[SIN-BIND] sin://otro/planta-frcu/sensor-temperatura-rack2  ==>  [DirectorioRecursos-IoT] {'gateway': 'mqtt://10.0.5.90:1883', 'topico': 'utn/frcu/rack2/temp', 'unidad': 'Celsius'}

=== 2. RESOLUCIÓN TRANSPARENTE Y PRUEBA DE CACHÉ ===
[SIN-RESOLVE]    sin://archivo/datalink/documentos/contrato.pdf  ==>  [DFS-GlusterFS] {'volumen': 'datavolume', 'bricks': ['node1:/data/brick1', 'node2:/data/brick1'], 'montaje': '/mnt/dfs/documentos/contrato.pdf'}
[SIN-CACHE HIT]  sin://archivo/datalink/documentos/contrato.pdf -> {'volumen': 'datavolume', 'bricks': ['node1:/data/brick1', 'node2:/data/brick1'], 'montaje': '/mnt/dfs/documentos/contrato.pdf'}
[SIN-RESOLVE]    sin://proceso/cluster-utn/worker-calculo-01  ==>  [GestorProcesos-SD] {'nodo': '192.168.10.12', 'pid': 4821, 'estado': 'RUNNING', 'canal_ipc': 'tcp://192.168.10.12:7001'}
[SIN-RESOLVE]    sin://servicio/produccion/autenticacion-ldap  ==>  [DNS-Portmapper] {'host': 'auth.utn.local', 'ip': '10.0.2.15', 'puerto': 389, 'protocolo': 'LDAP/TCP'}
[SIN-RESOLVE]    sin://memoria/dsm-cluster/matriz-compartida-A  ==>  [DSM-Redis/NUMA] {'nodo_propietario': 'nodo1-linux', 'direccion_base': '0x1000', 'tamanio_bytes': 4096, 'consistencia': 'secuencial'}
[SIN-RESOLVE]    sin://otro/planta-frcu/sensor-temperatura-rack2  ==>  [DirectorioRecursos-IoT] {'gateway': 'mqtt://10.0.5.90:1883', 'topico': 'utn/frcu/rack2/temp', 'unidad': 'Celsius'}

=== 3. INDEPENDENCIA DE UBICACIÓN (MIGRACIÓN DE PROCESO) ===

[SIN-MIGRACIÓN] Moviendo recurso sin://proceso/cluster-utn/worker-calculo-01 sin alterar su identificador lógico...
[SIN-BIND] sin://proceso/cluster-utn/worker-calculo-01  ==>  [GestorProcesos-SD] {'nodo': '192.168.10.19', 'pid': 9104, 'estado': 'MIGRATED_RUNNING', 'canal_ipc': 'tcp://192.168.10.19:7001'}
[SIN-RESOLVE]    sin://proceso/cluster-utn/worker-calculo-01  ==>  [GestorProcesos-SD] {'nodo': '192.168.10.19', 'pid': 9104, 'estado': 'MIGRATED_RUNNING', 'canal_ipc': 'tcp://192.168.10.19:7001'}
```