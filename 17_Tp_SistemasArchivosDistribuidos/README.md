# TP 17: Sistemas de Archivos Distribuidos (GlusterFS + Docker)
**Cátedra:** Sistemas Distribuidos — 4to año (Ingeniería en Sistemas de Información — UTN FRCU)  
**Docentes:** Ing. Mg. Ulises Rapallini / Ernesto Ledesma  
**Alumno:** Barreto martin, Casagrande Joaquin, Juan Pablo Graciani 
---

## 1. Arquitectura Implementada

El laboratorio emula un entorno de red distribuida mediante Docker (`glusternet` en modo bridge) compuesto por dos servidores de almacenamiento GlusterFS en configuración replicada (`replica 2`) y un nodo cliente Linux con montaje FUSE:

```text
+-----------------------------------+
|          Cliente DFS (client)     |
|        Montaje FUSE (/mnt/dfs)    |
+-----------------+-----------------+
                  |  Red Docker: glusternet (bridge)
        +---------+---------+
        |                   |
        v                   v
+---------------+   +---------------+
|     node1     |   |     node2     |
| (Storage A)   |   | (Storage B)   |
| Brick:        |   | Brick:        |
| /data/brick1/ |<->| /data/brick1/ |
| brick         |   | brick         |
+---------------+   +---------------+
      Replicación sincrónica (datavolume)

      