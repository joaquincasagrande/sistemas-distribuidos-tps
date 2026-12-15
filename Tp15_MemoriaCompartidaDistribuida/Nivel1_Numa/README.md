# Nivel 1: Arquitectura NUMA (Memoria Compartida Local)

## Topología del sistema (`numactl --hardware`)

```text
numactl --hardware
available: 1 nodes (0)
node 0 cpus: 0 1 2 3 4 5 6 7 8 9 10 11
node 0 size: 11924 MB
node 0 free: 11111 MB
node distances:
node     0 
   0:   10 

 time numactl --membind=0 --cpunodebind=0 ./test_mem
Tiempo: 0.53 segundos

real    0m0.580s
user    0m0.037s
sys     0m0.539s

En un entorno de un único socket físico (como esta máquina / instancia WSL), numactl --hardware detecta únicamente el nodo 0 (node 0). Al vincular tanto la CPU como la asignación de memoria al nodo 0 (--membind=0 --cpunodebind=0), todos los accesos a memoria RAM son 100% locales a través del controlador de memoria integrado del procesador, minimizando la latencia y maximizando el ancho de banda.

En servidores multi-socket reales con múltiples nodos NUMA (por ejemplo, node 0 y node 1), si un proceso ejecuta en el CPU del nodo 0 pero accede a memoria asignada en el nodo 1 (--membind=1 --cpunodebind=0), las peticiones deben atravesar el bus de interconexión entre sockets (como Intel UPI o AMD Infinity Fabric), lo que incrementa la latencia de acceso a memoria entre un 30% y un 60% dependiendo de la carga del sistema.