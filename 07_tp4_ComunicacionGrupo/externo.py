import os
import sys

from classes.externo import Externo

name = os.getenv('NODE_ID', 'externo')
coordinator_host = os.getenv('COORDINATOR_HOST', '127.0.0.1')
coordinator_port = int(os.getenv('COORDINATOR_PORT', '6000'))

externo = Externo(
    name=name,
    coordinator_host=coordinator_host,
    coordinator_port=coordinator_port,
)

# Permite envío directo por argumento (ej: python externo.py "Hola grupo") o modo interactivo
if len(sys.argv) > 1:
    externo.send_message(' '.join(sys.argv[1:]))
    externo.close()
else:
    externo.iniciate()
