import os

from classes.miembro import Miembro

name = os.getenv('NODE_ID', 'nodo2')
multicast_group = os.getenv('MULTICAST_GROUP', '224.1.1.1')
port = int(os.getenv('MULTICAST_PORT', '5007'))
coordinator_host = os.getenv('COORDINATOR_HOST', '127.0.0.1')
coordinator_port = int(os.getenv('COORDINATOR_PORT', '6000'))

nodo2 = Miembro(
    name=name,
    multicast_group=multicast_group,
    port=port,
    coordinator_host=coordinator_host,
    coordinator_port=coordinator_port,
)
nodo2.iniciate()
