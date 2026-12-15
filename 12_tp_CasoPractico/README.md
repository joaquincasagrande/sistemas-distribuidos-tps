# Caso Práctico: Nombrado en Sistemas Distribuidos (Docker, Microservicios C# .NET 8 y Service Discovery)
**Cátedra:** Sistemas Distribuidos — 4to año (Ingeniería en Sistemas de Información — UTN FRCU)  
**Docentes:** Ing. Mg. Ulises Rapallini / Ernesto Ledesma  
**Alumno:** Barreto martin, Casagrande Joaquin, Juan Pablo Graciani 
---

## Estructura del Proyecto

```text
12_tp_CasoPractico/
├── InventoryService/
│   ├── Controllers/
│   │   └── InventoryController.cs   # API REST de inventario (/api/inventory/{productId})
│   ├── Dockerfile                   # Build multi-stage .NET 8 SDK -> ASP.NET Runtime
│   ├── InventoryService.csproj
│   └── Program.cs
├── OrdersService/
│   ├── Controllers/
│   │   └── OrdersController.cs      # Cliente HTTP que consume http://inventory-service:8080
│   ├── Dockerfile                   # Build multi-stage .NET 8 SDK -> ASP.NET Runtime
│   ├── OrdersService.csproj
│   └── Program.cs
├── docker-compose.yml               # Orquestación de microservicios sobre ecommerce-network
└── README.md                        # Respuestas teóricas, arquitectura, evidencias y análisis
```

---

## Parte 1: Respuestas Conceptuales

### 1. Nombre, identificador y dirección (`inventory-service` vs. `172.18.0.5`)

1. **¿Qué diferencia existe entre el nombre `inventory-service` y la dirección `172.18.0.5`?**  
   `inventory-service` es un **nombre lógico** legible por humanos y estable que designa el rol del servicio sin revelar dónde se ejecuta. `172.18.0.5` es una **dirección de red** (punto de acceso físico/virtual) que indica dónde localizar el contenedor actualmente en la red `ecommerce-network` y que puede cambiar al reiniciar o recrear la instancia.
2. **¿Qué se entiende por nombre dentro de un sistema distribuido?**  
   Es una cadena de símbolos utilizada para referenciar una entidad (proceso, servicio, archivo, nodo) y permitir su localización o acceso.
3. **¿Qué se entiende por identificador?**  
   Es un nombre especial que cumple tres propiedades estrictas: refiere como máximo a una única entidad, cada entidad tiene como máximo un identificador y nunca se reutiliza para otra entidad distinta (por ejemplo, un UUID o un ID de contenedor Docker).
4. **¿Qué se entiende por dirección?**  
   Es el nombre de un punto de acceso (*access point*) donde se puede contactar a una entidad en la red (por ejemplo, una combinación `IP:puerto`).
5. **¿Una dirección puede utilizarse como identificador? Justifique.**  
   No es recomendable. Una entidad puede migrar y cambiar de dirección (rompiendo la permanencia del identificador), y una misma dirección IP puede ser reasignada posteriormente a otro contenedor o servicio distinto (violando la no reutilización).
6. **¿Puede una misma entidad tener diferentes nombres? Proporcione un ejemplo.**  
   Sí (alias o múltiples puntos de montaje). Por ejemplo, el mismo contenedor de inventario puede responder como `inventory-service`, mediante su alias `api.inventory.empresa.com` o por su ID corto de contenedor en Docker.
7. **¿Puede un mismo nombre representar diferentes instancias de un servicio?**  
   Sí. En arquitecturas escalables (como DNS Round-Robin, Docker Swarm o Kubernetes Services), un único nombre lógico (`inventory-service`) se resuelve hacia un conjunto de múltiples réplicas detrás de un balanceador de carga.

### 2. Resolución de nombres

1. **¿Qué significa resolver un nombre?**  
   Es el proceso de traducir un nombre lógico (`inventory-service`) en la dirección física o punto de acceso actual (`172.18.0.5`) donde reside la entidad.
2. **¿Qué componente transforma `inventory-service` en una dirección?**  
   El servidor DNS interno embebido en el motor de Docker (`127.0.0.11`), que mantiene el registro dinámico de los contenedores conectados a la misma red definida por el usuario (`ecommerce-network`).
3. **¿Por qué conviene utilizar nombres en lugar de IP configuradas directamente?**  
   Porque desacopla el código de la aplicación respecto de la topología de red; si las IPs cambian dinámicamente, los clientes no requieren recompilación ni cambios de configuración.
4. **¿Qué ocurre si `inventory-service` cambia su dirección IP?**  
   Docker actualiza automáticamente su registro interno en `127.0.0.11`. Cuando `orders-service` realiza la siguiente petición HTTP a `http://inventory-service:8080`, el nombre se resuelve a la nueva IP sin errores.
5. **¿Qué relación existe entre resolución de nombres y transparencia de ubicación?**  
   La resolución dinámica es el mecanismo que hace posible la **transparencia de ubicación**: permite que los clientes accedan a los recursos por su nombre lógico sin saber en qué host o dirección IP física se encuentran alojados.

### 3. Espacios de nombres (`api.inventory.empresa.com`)

1. **¿Qué es un espacio de nombres?**  
   Es el conjunto de reglas sintácticas y estructurales que definen cómo se construyen, organizan y validan los nombres válidos dentro de un sistema distribuido (generalmente representado como un grafo dirigido o árbol).
2. **¿Corresponde a un esquema plano o jerárquico?**  
   Corresponde a un esquema **jerárquico**, organizado en dominios anidados separados por puntos.
3. **Identifique los diferentes niveles del nombre.**  
   De derecha a izquierda (de raíz a hoja):
   - `.` (Raíz DNS)
   - `com` (Dominio de Nivel Superior / TLD)
   - `empresa` (Dominio de segundo nivel / organización)
   - `inventory` (Subdominio funcional del microservicio)
   - `api` (Host o interfaz específica del servicio)
4. **¿Qué ventajas presenta un espacio de nombres jerárquico?**  
   Evita colisiones globales de nombres, permite delegar la administración de subárboles a distintas áreas o equipos y facilita la escalabilidad mediante resolución paso a paso.
5. **¿Por qué DNS utiliza una estructura jerárquica?**  
   Porque sería inviable almacenar y actualizar millones de registros de Internet en una única tabla plana centralizada; la jerarquía permite distribuir la carga y delegar zonas autoritativas por dominio.

### 4. DNS (*Domain Name System*)

1. **¿Qué función cumple DNS?**  
   Traducir nombres de dominio legibles por humanos en direcciones IP (`A`/`AAAA`) y otros registros de infraestructura (`CNAME`, `MX`, `SRV`, `NS`).
2. **¿Por qué DNS puede considerarse un sistema distribuido?**  
   Porque su base de datos está particionada en miles de zonas administradas por servidores independientes alrededor del mundo que cooperan mediante protocolos estándar para resolver consultas.
3. **¿Qué información almacena un servidor DNS?**  
   Registros de recursos (*Resource Records*): direcciones IPv4 (`A`), IPv6 (`AAAA`), servidores de nombres autoritativos (`NS`), alias (`CNAME`), servidores de correo (`MX`) y ubicación de servicios (`SRV`).
4. **¿Qué diferencia existe entre un nombre de dominio y una dirección IP?**  
   El nombre de dominio es una etiqueta simbólica jerárquica pensada para personas y estabilidad lógica; la dirección IP es un identificador numérico binario utilizado por los routers de capa 3 para enrutar paquetes.
5. **¿Qué ventajas proporciona el uso de caché?**  
   Reduce drasticamente la latencia de resolución para consultas repetidas y disminuye el tráfico y la carga sobre los servidores raíz y TLD.
6. **¿Qué ocurriría si las aplicaciones tuvieran que conocer directamente las IP de todos los servicios?**  
   Se produciría un fuerte acoplamiento: cualquier cambio de servidor, reinicio de contenedor o migración a la nube rompería las aplicaciones hasta actualizar manualmente todas las configuraciones.

### 5. Nombrado en arquitecturas modernas

1. **¿Por qué resulta inconveniente configurar manualmente las IP de los microservicios?**  
   Porque en entornos de contenedores y nube las instancias son efímeras, se crean y destruyen automáticamente por escalado o fallos, y sus IPs cambian constantemente.
2. **¿Qué ocurre cuando un contenedor es eliminado y creado nuevamente?**  
   El motor de contenedores le asigna una nueva dirección IP disponible del pool de la red virtual, invalidando cualquier referencia estática a su IP anterior.
3. **¿Por qué un nombre puede permanecer estable aunque cambie la dirección?**  
   Porque el nombre está vinculado a la definición lógica del servicio en el plano de control (Docker Compose, Service Discovery o Kubernetes) y se vuelve a enlazar dinámicamente con la nueva IP cada vez que nace una instancia.
4. **¿Qué se entiende por Service Discovery?**  
   Es el mecanismo automatizado mediante el cual los microservicios registran su ubicación actual al iniciarse y los clientes consultan dinámicamente qué instancias saludables están disponibles para atender un nombre de servicio.
5. **¿Qué relación existe entre Service Discovery y nombrado?**  
   Service Discovery implementa un servicio de directorio dinámico de alto nivel que resuelve nombres lógicos de servicios hacia una o múltiples direcciones físicas activas en tiempo real.
6. **¿Qué diferencias existen entre DNS tradicional y descubrimiento de servicios?**  
   El DNS tradicional fue diseñado para cambios relativamente lentos y depende fuertemente de cachés con TTL (que pueden devolver IPs obsoletas durante minutos); el Service Discovery está diseñado para alta volatilidad, integra *health checks* activos para excluir instancias caídas al instante y soporta metadatos y balanceo de carga.

---

## Parte 2: Desarrollo del Caso Práctico (Ejercicios 1 al 15)

### Ejercicios 1 al 5: Redes Docker, Resolución Interna y Cambio de IP

#### Comandos ejecutados y evidencias

```powershell
# Ejercicio 1: Creación e inspección de red bridge
docker network create ecommerce-network
docker network inspect ecommerce-network

# Ejercicio 2: Despliegue de inventory-service
docker run -d --name inventory-service --network ecommerce-network nginx
docker inspect -f "{{.Name}} -> IP: {{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}} | Red: {{range $k, $v := .NetworkSettings.Networks}}{{$k}}{{end}} | Estado: {{.State.Status}}" inventory-service

# Ejercicio 3: Cliente Alpine resolviendo por nombre lógico
docker run -dit --name orders-service --network ecommerce-network alpine
docker exec orders-service apk add --no-cache bind-tools curl
docker exec orders-service nslookup inventory-service
docker exec orders-service getent hosts inventory-service

# Ejercicio 4 y 5: Recreación con nueva IP y comparación con DNS de Internet
docker stop inventory-service && docker rm inventory-service
docker run -d --name dummy-ip --network ecommerce-network alpine sleep 300
docker run -d --name inventory-service --network ecommerce-network nginx
docker exec orders-service nslookup inventory-service
docker exec orders-service nslookup www.google.com
```

#### Análisis de resultados

- **Ejercicio 1 (Red Docker):** Crea una red virtual aislada (`driver: bridge`) con subred propia (ej. `172.18.0.0/16`). Todos los contenedores adjuntos a `ecommerce-network` pueden comunicarse entre sí y comparten el servidor DNS interno de Docker (`127.0.0.11`), el cual registra automáticamente el `--name` de cada contenedor.
- **Ejercicio 2 y 3 (Resolución interna):** `orders-service` resolvió `inventory-service` hacia su IP interna (`172.18.0.2`) a través de `127.0.0.11` sin necesidad de conocer ni configurar direcciones IP.
- **Ejercicio 4 (Cambio de dirección):** Al eliminar y recrear `inventory-service` (con `dummy-ip` ocupando la IP anterior), el contenedor recibió una **nueva IP** (`172.18.0.4`), pero mantuvo intacto su **nombre** (`inventory-service`). No fue necesario modificar nada en `orders-service`, demostrando **transparencia de ubicación**.
- **Ejercicio 5 (DNS tradicional vs. Docker DNS):** `nslookup www.google.com` delega la consulta fuera de la red de contenedores hacia los servidores DNS públicos configurados en el host, mientras que `inventory-service` se resuelve localmente dentro del ámbito de `ecommerce-network`.

---

### Ejercicios 6 al 10: Microservicios en C# (.NET 8) y Docker Compose

#### Arquitectura implementada

```text
+--------------------+   HTTP GET http://inventory-service:8080/api/inventory/P001   +-----------------------+
|   orders-service   | ------------------------------------------------------------> |   inventory-service   |
|  (ASP.NET Core 8)  | <------------------------------------------------------------ |   (ASP.NET Core 8)    |
+--------------------+        JSON: {"productId":"P001","stock":25,"server":"..."}   +-----------------------+
          |                                                                                      |
          +---------------------------- Red Bridge: ecommerce-network ---------------------------+
                                        Resolución DNS interna (127.0.0.11)
```

#### Ejecución y comprobación (`docker compose up` y `down / up`)

```powershell
docker compose up --build -d
docker compose ps
docker inspect -f "{{.Name}} -> {{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}" inventory-service orders-service
curl.exe http://localhost:8080/api/orders/P001

# Ejercicio 10: Recreación completa de contenedores
docker compose down
docker compose up -d
curl.exe http://localhost:8080/api/orders/P001
```

- **Comparación IP directa vs. nombre lógico (Ejercicio 7):** En `OrdersController.cs`, utilizar `http://inventory-service:8080/api/inventory/{productId}` permite que tras ejecutar `docker compose down` y `docker compose up -d` (donde Docker destruye la red y vuelve a crear los contenedores asignándoles nuevas IPs), la comunicación siga funcionando inmediatamente sin tocar una sola línea de código C#.

---

### Ejercicio 11: Múltiples instancias (`inventory-service` escalado)

1. **¿Debería `OrdersService` conocer las tres IP (`172.18.0.10`, `.11`, `.12`)?**  
   No. El cliente debe invocar únicamente el nombre lógico único `inventory-service`.
2. **¿Qué problemas generaría?**  
   Acoplamiento fuerte, necesidad de implementar lógica de reintentos y selección de nodos dentro de cada microservicio cliente, y fallos ante escalado dinámico (*auto-scaling*).
3. **¿Qué mecanismo debería localizar las instancias?**  
   Un sistema de **Service Discovery** combinado con un **Balanceador de Carga** (o DNS dinámico con múltiples registros `A` / VIP).
4. **¿Cómo se relaciona con balanceo de carga?**  
   Al resolver `inventory-service`, el balanceador o el Service Discovery distribuye las peticiones entre las tres IPs saludables (mediante Round-Robin, Least Connections, etc.).
5. **¿Qué ocurre si una instancia falla?**  
   El mecanismo de *health check* detecta que esa IP dejó de responder y la remueve temporalmente del pool de resolución, redirigiendo el tráfico únicamente hacia las dos instancias activas sin afectar a `OrdersService`.

---

### Ejercicio 12: Service Discovery

1. **¿Qué información mantiene Service Discovery?**  
   El registro de servicios activos: nombre lógico del servicio, direcciones IP y puertos de cada instancia, metadatos (versión, zona, etiquetas) y estado de salud (*healthy / unhealthy*).
2. **¿Cómo se registran nuevas instancias?**  
   Mediante **auto-registro** (el microservicio invoca la API del registro al arrancar y envía *heartbeats* periódicos) o **registro de terceros** (el orquestador como Docker Swarm o Kubernetes registra el contenedor automáticamente al crearlo).
3. **¿Cómo se detectan instancias no disponibles?**  
   A través de **Health Checks activos** (el Service Discovery consulta periódicamente un endpoint `/health`) o expiración de **Heartbeats / TTL** enviados por la instancia.
4. **¿Qué relación existe con nombrado?**  
   Actúa como la función de resolución en tiempo real que vincula un nombre de servicio estable con un conjunto dinámico de direcciones de red.
5. **¿Por qué es importante en microservicios?**  
   Porque permite el escalado horizontal elástico, despliegues sin tiempo de inactividad (*rolling updates*) y tolerancia a fallos automática en entornos donde las IPs son efímeras.

---

### Ejercicio 13: Kubernetes (`Kubernetes Service` y `Pods`)

1. **¿Qué problema de nombrado resuelve `Kubernetes Service`?**  
   Proporciona un nombre DNS estable (`inventory-service.<namespace>.svc.cluster.local`) y una dirección IP virtual fija (*ClusterIP*) frente a un conjunto dinámico de Pods efímeros.
2. **¿Por qué no conviene referenciar directamente las IP de los Pods?**  
   Porque los Pods en Kubernetes son mortales: ante un fallo, actualización o escalado son destruidos y reemplazados por Pods nuevos con direcciones IP completamente diferentes.
3. **¿Qué ocurre si un Pod es reemplazado?**  
   El controlador de Endpoints / EndpointSlices detecta los *labels* del nuevo Pod, elimina la IP del Pod muerto y agrega la IP del nuevo Pod detrás del `Kubernetes Service`.
4. **¿El cliente necesita conocer el cambio?**  
   No. `OrdersService` sigue enviando sus peticiones HTTP a `http://inventory-service` sin enterarse de que los Pods subyacentes cambiaron.
5. **¿Cómo se relaciona con transparencia de ubicación?**  
   Aísla completamente al consumidor respecto de en qué nodo físico del clúster o en qué IP de Pod se ejecuta cada réplica del servicio.

---

### Ejercicio 14: Cuadro Comparativo de Mecanismos de Nombrado

| Mecanismo | Nombre utilizado | Quién resuelve | Destino | ¿Puede cambiar la IP? |
| :--- | :--- | :--- | :--- | :--- |
| **DNS Internet** | `www.ejemplo.com` | Servidores DNS jerárquicos | Servidor / Balanceador | **Sí** (se actualiza el registro `A` y se propaga tras el TTL) |
| **Docker** | `inventory-service` | DNS interno de Docker (`127.0.0.11`) | Contenedor | **Sí** (Docker actualiza el mapeo automáticamente al recrear) |
| **Kubernetes** | `inventory-service` | CoreDNS + `Kubernetes Service` (ClusterIP) | Conjunto de Pods | **Sí** (los Pods cambian de IP manteniendo estable el Service) |
| **IP directa** | `172.18.0.5` | No existe resolución | Host / Contenedor específico | **La referencia queda obsoleta** (rompe la comunicación) |

---

### Ejercicio 15: Conclusión Técnica

En un sistema distribuido, la relación fundamental entre **ENTIDAD / SERVICIO $\rightarrow$ NOMBRE $\rightarrow$ RESOLUCIÓN $\rightarrow$ DIRECCIÓN** constituye el pilar arquitectónico que habilita la escalabilidad y la tolerancia a fallos:

- Una **entidad o servicio** (como `inventory-service`) representa una capacidad funcional del negocio que puede ejecutarse en uno o varios nodos.
- El **nombre** proporciona una referencia lógica, legible y estable en el tiempo para identificar dicho servicio.
- La **resolución** (implementada mediante DNS interno de Docker, Service Discovery o Kubernetes Services) actúa como nivel de indirección dinámico que traduce el nombre en una o más **direcciones** de red (`IP:puerto`) vigentes en ese instante.

Separar el nombre lógico de la dirección física es indispensable en arquitecturas modernas porque los componentes son dinámicos: pueden migrar de servidor, reiniciarse tras un fallo, escalar horizontalmente de 1 a $N$ réplicas o ser reemplazados durante un despliegue continuo. Gracias a la resolución dinámica de nombres, todos estos cambios ocurren de forma transparente para los clientes (`orders-service`), eliminando el acoplamiento a direcciones IP estáticas y garantizando la continuidad operativa del sistema distribuido.