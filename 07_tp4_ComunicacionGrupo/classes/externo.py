import socket
import time
import uuid

from classes.message_types import MAX_PACKET_SIZE, MessageTypes, decode_message, encode_message


class Externo:
    """Cuarta computadora externa al grupo: envía mensajes al coordinador por unicast."""

    def __init__(
        self,
        name: str,
        coordinator_host: str = '127.0.0.1',
        coordinator_port: int = 6000,
        timeout: float = 6.0,
    ):
        self.name = name
        self.coordinator_host = coordinator_host
        self.coordinator_port = coordinator_port
        self.timeout = timeout
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        self.sock.bind(('', 0))

    def send_message(self, content: str) -> dict | None:
        """Envía un mensaje al coordinador y espera la confirmación correlacionada por request_id."""
        request_id = uuid.uuid4().hex[:8]
        package = encode_message(
            msg_type=MessageTypes.EXTERNAL,
            sender=self.name,
            content=content,
            request_id=request_id,
        )
        try:
            expected_ip = socket.gethostbyname(self.coordinator_host)
            self.sock.sendto(package, (expected_ip, self.coordinator_port))
        except OSError as error:
            print(f'[{self.name}] No se pudo contactar al coordinador: {error}')
            return None

        deadline = time.monotonic() + self.timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                print(f'[{self.name}] Timeout esperando respuesta del coordinador.')
                return None

            self.sock.settimeout(remaining)
            try:
                data, origin_address = self.sock.recvfrom(MAX_PACKET_SIZE)
            except TimeoutError:
                print(f'[{self.name}] Timeout esperando respuesta del coordinador.')
                return None
            except OSError as error:
                print(f'[{self.name}] Coordinador inalcanzable: {error}')
                return None

            if origin_address != (expected_ip, self.coordinator_port):
                continue

            try:
                response = decode_message(data)
            except Exception:
                continue

            if (
                response.get('msg_type') == MessageTypes.STATUS
                and response.get('request_id') == request_id
            ):
                print(
                    f'[{self.name}] Respuesta del coordinador para msg_id={response.get("msg_id")}: '
                    f'{response.get("content")}'
                )
                return response

    def iniciate(self) -> None:
        print(
            f'[{self.name}] Listo para enviar al coordinador '
            f'{self.coordinator_host}:{self.coordinator_port}'
        )
        while True:
            try:
                content = input('Mensaje externo > ')
                if content.strip():
                    self.send_message(content)
            except ValueError as error:
                print(f'[{self.name}] Mensaje inválido: {error}')
            except (EOFError, KeyboardInterrupt):
                self.close()
                break

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass
