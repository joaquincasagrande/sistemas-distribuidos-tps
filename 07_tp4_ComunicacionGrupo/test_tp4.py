import socket
import threading
import time
import unittest

from classes.coordinador import Coordinador
from classes.externo import Externo
from classes.message_types import MAX_PACKET_SIZE, MessageTypes, encode_message
from classes.miembro import Miembro


class TestTP4MulticastAtomico(unittest.TestCase):
    def _wait_until(self, condition, timeout: float = 4.0) -> bool:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if condition():
                return True
            time.sleep(0.05)
        return False

    def test_01_camino_feliz_interno_y_externo(self) -> None:
        mcast_group = '224.1.1.10'
        mcast_port = 5601
        coord_port = 6101

        nodo1 = Coordinador(
            'nodo1',
            mcast_group,
            mcast_port,
            coordinator_port=coord_port,
            expected_members=2,
            ack_timeout=1.5,
        )
        nodo2 = Miembro('nodo2', mcast_group, mcast_port, coordinator_port=coord_port)
        nodo3 = Miembro('nodo3', mcast_group, mcast_port, coordinator_port=coord_port)
        externo = Externo('externo', coordinator_port=coord_port, timeout=3.0)

        try:
            nodo1.start_background()
            nodo2.start_background()
            nodo3.start_background()
            time.sleep(0.2)

            # 1. Mensaje interno desde nodo2
            nodo2.propose('hola desde nodo2')
            ok_interno = self._wait_until(
                lambda: (
                    len(nodo1.delivered_messages) == 1
                    and len(nodo2.delivered_messages) == 1
                    and len(nodo3.delivered_messages) == 1
                )
            )
            self.assertTrue(ok_interno, 'No se entregó el mensaje interno en los 3 nodos')

            # 2. Mensaje externo desde la 4ta computadora
            resp = externo.send_message('42')
            self.assertIsNotNone(resp)
            self.assertEqual(resp['content'], MessageTypes.COMMIT)

            ok_externo = self._wait_until(
                lambda: (
                    len(nodo1.delivered_messages) == 2
                    and len(nodo2.delivered_messages) == 2
                    and len(nodo3.delivered_messages) == 2
                )
            )
            self.assertTrue(ok_externo, 'No se entregó el mensaje externo en los 3 nodos')

            esperado = [(1, 'hola desde nodo2'), (2, '42')]
            self.assertEqual(nodo1.delivered_messages, esperado)
            self.assertEqual(nodo2.delivered_messages, esperado)
            self.assertEqual(nodo3.delivered_messages, esperado)
        finally:
            externo.close()
            nodo3.stop()
            nodo2.stop()
            nodo1.stop()

    def test_02_atomicidad_aborta_si_falta_un_nodo(self) -> None:
        mcast_group = '224.1.1.11'
        mcast_port = 5602
        coord_port = 6102

        nodo1 = Coordinador(
            'nodo1',
            mcast_group,
            mcast_port,
            coordinator_port=coord_port,
            expected_members=2,
            ack_timeout=0.6,
            max_retries=1,
        )
        nodo2 = Miembro('nodo2', mcast_group, mcast_port, coordinator_port=coord_port)
        # nodo3 está caído intencionalmente
        externo = Externo('externo', coordinator_port=coord_port, timeout=3.0)

        try:
            nodo1.start_background()
            nodo2.start_background()
            time.sleep(0.2)

            resp = externo.send_message('mensaje sin quorum')
            self.assertIsNotNone(resp)
            self.assertEqual(resp['content'], MessageTypes.ABORT)

            ok_abort = self._wait_until(lambda: 1 in nodo1.aborted and 1 in nodo2.aborted)
            self.assertTrue(ok_abort, 'Los nodos vivos no registraron el ABORT')
            self.assertEqual(nodo1.delivered_messages, [])
            self.assertEqual(nodo2.delivered_messages, [])
        finally:
            externo.close()
            nodo2.stop()
            nodo1.stop()

    def test_03_entrega_ordenada_si_commit_llega_desordenado(self) -> None:
        nodo = Miembro('nodo_test', '224.1.1.12', 5603, coordinator_port=6103)
        try:
            nodo._apply_commit(2, content='segundo', sender='nodo1')
            # Todavía falta el 1: el 2 queda en buffer y no se entrega
            self.assertEqual(nodo.delivered_messages, [])

            nodo._apply_commit(1, content='primero', sender='nodo1')
            self.assertEqual(nodo.delivered_messages, [(1, 'primero'), (2, 'segundo')])
        finally:
            nodo.stop()

    def test_04_externo_correlaciona_request_id(self) -> None:
        fake_coord = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        fake_coord.bind(('127.0.0.1', 0))
        coord_port = fake_coord.getsockname()[1]

        externo = Externo('externo', coordinator_host='127.0.0.1', coordinator_port=coord_port, timeout=2.0)

        def server_behavior() -> None:
            data, client_addr = fake_coord.recvfrom(MAX_PACKET_SIZE)
            import json

            req = json.loads(data.decode('utf-8'))
            # Envía primero una respuesta vieja con otro request_id, luego la correcta
            stale = encode_message(
                MessageTypes.STATUS,
                'nodo1',
                content=MessageTypes.ABORT,
                msg_id=1,
                request_id='viejo123',
            )
            valid = encode_message(
                MessageTypes.STATUS,
                'nodo1',
                content=MessageTypes.COMMIT,
                msg_id=2,
                request_id=req['request_id'],
            )
            fake_coord.sendto(stale, client_addr)
            fake_coord.sendto(valid, client_addr)

        t = threading.Thread(target=server_behavior, daemon=True)
        t.start()
        try:
            resp = externo.send_message('ping')
            self.assertIsNotNone(resp)
            self.assertEqual(resp['msg_id'], 2)
            self.assertEqual(resp['content'], MessageTypes.COMMIT)
        finally:
            externo.close()
            fake_coord.close()

    def test_05_valida_limite_de_paquete(self) -> None:
        texto_largo = 'a' * (MAX_PACKET_SIZE + 500)
        with self.assertRaises(ValueError):
            encode_message(MessageTypes.EXTERNAL, 'externo', content=texto_largo)


if __name__ == '__main__':
    unittest.main()
