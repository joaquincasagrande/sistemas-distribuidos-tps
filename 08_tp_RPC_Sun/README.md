# TP 8: Comunicación en Sistemas Distribuidos – SUN RPC

**Cátedra:** Sistemas Distribuidos — 4to año (Ingeniería en Sistemas de Información — UTN FRCU)  
**Docentes:** Ing. Mg. Ulises Rapallini / Ernesto Ledesma  
**Alumno:** Barreto martin, Casagrande Joaquin, Juan Pablo Graciani  

---

## Estructura del Proyecto

```text
08_tp_RPC_Sun/
├── EJERCICIO_UNO/
│   ├── calcular.x          # Definición de interfaz IDL/XDR (sumar y restar)
│   ├── calcular.h          # Cabecera generada por rpcgen -N
│   ├── calcular_clnt.c     # Stub del cliente generado por rpcgen
│   ├── calcular_svc.c      # Skeleton del servidor generado por rpcgen
│   ├── calcular_xdr.c      # Rutinas de serialización XDR (si aplica)
│   ├── cliente.c           # Código fuente del cliente RPC
│   ├── servidor.c          # Implementación remota de sumar_1_svc y restar_1_svc
│   ├── Comandos            # Script de generación con rpcgen y compilación con gcc
│   ├── cliente             # Ejecutable binario del cliente
│   └── servidor            # Ejecutable binario del servidor
├── EJERCICIO_DOS/
│   ├── calcular.x          # Definición de interfaz ampliada (sumar, restar y multiplicar)
│   ├── calcular.h
│   ├── calcular_clnt.c
│   ├── calcular_svc.c
│   ├── cliente.c           # Cliente RPC con soporte de argumentos por línea de comandos
│   ├── servidor.c          # Implementación remota con multiplicar_1_svc
│   ├── Comandos            # Script de generación y compilación
│   ├── cliente
│   └── servidor
└── README.md               # Documentación técnica, diseño y evidencias de ejecución
```

---

## Arquitectura y Flujo de Ejecución en SUN RPC

En **SUN RPC (ONC RPC)**, la comunicación entre cliente y servidor se desacopla mediante una especificación de interfaz (`.x`) compilada con `rpcgen -N` (modo de paso de múltiples parámetros) y enlazada contra `libtirpc` sobre Linux:

```text
+-------------------+         1. Consulta puerto (prog 99999999, vers 1)        +-------------------+
|     cliente       | --------------------------------------------------------> |  rpcbind (111)    |
|  (calcular_clnt)  | <-------------------------------------------------------- |   (Portmapper)    |
+-------------------+                    Puerto TCP dinámico                    +-------------------+
         |                                                                                ^
         | 2. Invocación remota (sumar_1 / restar_1 / multiplicar_1)                      |
         |    Serialización de parámetros en formato estándar XDR                         | 0. Registro al
         v                                                                                |    iniciar
+-------------------+                                                           +-------------------+
|     servidor      | --------------------------------------------------------------------+
|  (calcular_svc)   |   Ejecuta *_1_svc() y retorna puntero a resultado static
+-------------------+
```

### Aspectos clave de implementación

1. **Identificación del servicio:** El programa `CALCULAR` se registra bajo la terna `<programa = 99999999, versión = 1, procedimiento = 1..3>` en el demonio `rpcbind` (puerto `111`).
2. **Representación externa de datos (XDR):** `rpcgen` genera automáticamente las rutinas de serialización para garantizar independencia de arquitectura (*big-endian* estándar de red) entre cliente y servidor.
3. **Retorno por puntero estático:** Las funciones del servidor (`sumar_1_svc`, `restar_1_svc`, `multiplicar_1_svc`) devuelven la dirección de memoria de una variable `static int r;` para que el valor siga siendo válido cuando el *Skeleton* (`calcular_svc.c`) lo serialice y envíe de vuelta tras finalizar la función.

---

## Ejercicio 1: Calculadora Remota Básica (`sumar` y `restar`)

### Definición de la interfaz (`EJERCICIO_UNO/calcular.x`)

```c
program CALCULAR {
    version UNO {
        int sumar(int a, int b) = 1;
        int restar(int a, int b) = 2;
    } = 1;
} = 99999999;
```

### Generación de Stubs y Compilación (`EJERCICIO_UNO/Comandos`)

```bash
rpcgen -N calcular.x
gcc -I/usr/include/tirpc -c calcular_clnt.c
gcc -I/usr/include/tirpc -c calcular_svc.c
gcc -I/usr/include/tirpc -c calcular_xdr.c
gcc -I/usr/include/tirpc -c cliente.c
gcc -I/usr/include/tirpc -c servidor.c
gcc -o cliente calcular_clnt.o calcular_xdr.o cliente.o -ltirpc
gcc -o servidor calcular_svc.o calcular_xdr.o servidor.o -ltirpc
```

### Ejecución y Resultados Obtenidos

```bash
./servidor &
./cliente localhost
```

**Salida en consola:**
```text
[Servidor] sumar(5, 2) = 7
5 + 2 = 7
[Servidor] restar(5, 2) = 3
5 - 2 = 3
```

---

## Ejercicio 2: Calculadora Remota Ampliada (`sumar`, `restar` y `multiplicar`)

### Definición de la interfaz (`EJERCICIO_DOS/calcular.x`)

Se incorpora el procedimiento `multiplicar` con identificador de procedimiento `= 3` dentro de la versión `UNO`:

```c
program CALCULAR {
    version UNO {
        int sumar(int a, int b) = 1;
        int restar(int a, int b) = 2;
        int multiplicar(int a, int b) = 3;
    } = 1;
} = 99999999;
```

### Ejecución y Resultados Obtenidos

```bash
./servidor &
./cliente localhost 8 4
```

**Salida en consola:**
```text
[Servidor] sumar(8, 4) = 12
8 + 4 = 12
[Servidor] restar(8, 4) = 4
8 - 4 = 4
[Servidor] multiplicar(8, 4) = 32
8 * 4 = 32
```

---

## Conclusiones

La implementación con **SUN RPC** permitió experimentar de forma práctica cómo una interfaz formal (`.x`) y el compilador de protocolos `rpcgen` abstraen toda la complejidad de sockets TCP/UDP, serialización de tipos entre arquitecturas (XDR) y localización dinámica de puertos mediante `rpcbind`, logrando que el cliente invoque funciones remotas con una sintaxis casi idéntica a una llamada local en C.