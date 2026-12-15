# TP: Invocación a Métodos Remotos (Java RMI)

**Cátedra:** Sistemas Distribuidos — 4to año (Ingeniería en Sistemas de Información — UTN FRCU)  
**Docentes:** Ing. Mg. Ulises Rapallini / Ernesto Ledesma  
**Alumno:** Barreto Martin, Casagrande Joaquin, Juan Pablo Graciani  

---

## Estructura del Proyecto

```text
09_tp_RMI_Java/
├── InfoClientesRemota.java      # Ejercicio A: Interfaz remota (extends Remote)
├── InfoClientes.java            # Ejercicio B: Implementación remota (extends UnicastRemoteObject)
├── ServidorObjetosRemoto.java   # Ejercicio C: Registro del objeto en rmiregistry (Naming.rebind)
├── PruebaServer.java            # Ejercicio C: Punto de entrada para activar el servidor RMI
├── ClienteLocal.java            # Ejercicio D: Búsqueda del objeto remoto (Naming.lookup)
├── PruebaCliente.java           # Ejercicio D: Cliente que invoca los métodos remotos
└── README.md                    # Documentación técnica, diseño y resultados de ejecución
```

---

## Arquitectura y Flujo de Comunicación en Java RMI

En **Java RMI (Remote Method Invocation)**, la comunicación distribuida entre objetos se resuelve de forma transparente mediante interfaces remotas, el servicio de nombres `rmiregistry` (puerto `1099`) y proxies dinámicos generados por `UnicastRemoteObject`:

```text
+-------------------+      1. Naming.lookup("rmi://127.0.0.1:1099/InfoClientes")      +-------------------+
|   PruebaCliente   | --------------------------------------------------------------> |   rmiregistry     |
|  (ClienteLocal)   | <-------------------------------------------------------------- |   (Puerto 1099)   |
+-------------------+           Retorna Stub/Proxy de InfoClientesRemota              +-------------------+
         |                                                                                     ^
         | 2. Invocación transparente de métodos remotos                                       |
         |    (obtenerClientePorId, agregarCliente, listarClientes)                            | 0. Naming.rebind
         |    Serialización de argumentos y retorno mediante Java Serialization                |    al iniciar
         v                                                                                     |
+-------------------+                                                                 +-------------------+
|   PruebaServer    | -------------------------------------------------------------------------+
|  (InfoClientes)   |   Ejecuta métodos en memoria del servidor y devuelve resultado
+-------------------+
```

---

## Desarrollo de los Ejercicios (A, B, C y D)

### Ejercicio A: Interfaz Remota (`InfoClientesRemota.java`)
Define el contrato de operaciones disponibles remotamente extendiendo `java.rmi.Remote`. Todos los métodos declaran `throws RemoteException` para gestionar fallos de red o comunicación:
* `obtenerClientePorId(int id)`: consulta la ficha de un cliente específico.
* `listarClientes()`: retorna la nómina completa de clientes registrados.
* `agregarCliente(int id, String nombre, String email, String ciudad)`: da de alta un nuevo cliente en la memoria del servidor.

### Ejercicio B: Implementación de la Clase Remota (`InfoClientes.java`)
* **B.a:** Extiende `java.rmi.server.UnicastRemoteObject` e implementa `InfoClientesRemota`, manteniendo una colección sincronizada en memoria del servidor.
* **B.b (Stub y Skeleton):** En versiones clásicas de Java (JDK 1.4/5) se ejecutaba `rmic InfoClientes` para generar estáticamente `InfoClientes_Stub.class` y `InfoClientes_Skel.class`. En los JDK modernos utilizados en este entorno, `UnicastRemoteObject` genera los *stubs* dinámicamente en tiempo de ejecución al exportar el objeto.

### Ejercicio C: Servidor de Objetos Remotos (`ServidorObjetosRemoto.java` y `PruebaServer.java`)
Instancia `InfoClientes` en la memoria del servidor y lo publica en el demonio `rmiregistry` (puerto `1099`) mediante `Naming.rebind("rmi://127.0.0.1:1099/InfoClientes", infoClientes)`.

### Ejercicio D: Cliente del Servidor de Objetos (`ClienteLocal.java` y `PruebaCliente.java`)
El cliente **no** instancia la clase concreta `InfoClientes`; únicamente obtiene una referencia remota a través de `Naming.lookup(...)` y la convierte (*cast*) a la interfaz `InfoClientesRemota` para invocar sus métodos como si fueran locales.

---

## Compilación y Ejecución

### Comandos ejecutados en Ubuntu (WSL)

```bash
# 1. Compilar todas las clases e interfaces Java
javac *.java

# 2. Iniciar el demonio RMI Registry en el puerto 1099
rmiregistry 1099 &

# 3. Levantar el servidor de objetos remotos
java PruebaServer &

# 4. Ejecutar el cliente indicando la dirección del servidor
java PruebaCliente 127.0.0.1

# 5. Detener procesos en segundo plano al finalizar
killall java rmiregistry
```

### Salida Obtenida en Consola

```text
[ClienteLocal] Busqueda en Server Remoto Exitosa: rmi://127.0.0.1:1099/InfoClientes

--- 1. Consulta de cliente particular (ID 101) ---
[Servidor RMI] Consulta recibida para cliente ID: 101
ID: 101 | Nombre: Juan Pablo Graciani | Email: jpablo@utn.edu.ar | Ciudad: Concepcion del Uruguay

--- 2. Alta remota de un nuevo cliente (ID 104) ---
[Servidor RMI] Nuevo cliente registrado: ID: 104 | Nombre: Lucia Fernandez | Email: lucia@utn.edu.ar | Ciudad: Parana
Cliente Lucia Fernandez (ID 104) registrado correctamente.

--- 3. Listado completo actualizado desde el servidor ---
[Servidor RMI] Solicitud de listado completo de clientes.
ID: 101 | Nombre: Juan Pablo Graciani | Email: jpablo@utn.edu.ar | Ciudad: Concepcion del Uruguay
ID: 102 | Nombre: Joaquin Casagrande | Email: joaco@utn.edu.ar | Ciudad: Concepcion del Uruguay
ID: 103 | Nombre: Martin Barreto | Email: martin@utn.edu.ar | Ciudad: Colon
ID: 104 | Nombre: Lucia Fernandez | Email: lucia@utn.edu.ar | Ciudad: Parana
```

---

## Conclusiones

La implementación con **Java RMI** permitió verificar la transparencia de acceso y de ubicación en sistemas orientados a objetos distribuidos: el cliente opera exclusivamente contra la interfaz remota `InfoClientesRemota`, delegando en el *Stub* generado por `UnicastRemoteObject` y en `rmiregistry` la localización del servidor y la serialización transparente de parámetros y valores de retorno.