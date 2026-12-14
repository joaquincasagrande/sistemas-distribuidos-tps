import os

from classes.coordinador import Coordinador

name = os.getenv('NODE_ID', 'nodo1')
multicast_group = os.getenv('MULTICAST_GROUP', '224.1.1.1')
port = int(os.getenv('MULTICAST_PORT', '5007'))
coordinator_port = int(os.getenv('COORDINATOR_PORT', '6000'))
expected_members = int(os.getenv('EXPECTED_MEMBERS', '2'))

nodo1 = Coordinador(
    name=name,
    multicast_group=multicast_group,
    port=port,
    coordinator_port=coordinator_port,
    expected_members=expected_members,
)
nodo1.iniciate()
