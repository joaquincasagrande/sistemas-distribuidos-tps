import socket
import struct
import threading
import time

from classes.message_types import MAX_PACKET_SIZE, MessageTypes, decode_message, encode_message


class Miembro:
    """Nodo miembro de un grupo multicast UDP con entrega atómica ordenada (2PC)."""

    def __init__(
        self,
        name: str,
        multicast_group: str,
        port: int,
        coordinator_host: str = '127.0.0.1',
        coordinator_port: int = 6000,
        pending_timeout: float = 4.0,
    ):
        self.name = name
        self.multicast_group = multicast_group
        self.port = port
        self.coordinator_host = coordinator_host
        self.coordinator_port = coordinator_port
        self.pending_timeout = pending_timeout
        self.active = True

        self.lock = threading.Lock()
        self.pending: dict[int, dict] = {}
        self.delivered: set[int] = set()
        self.aborted: set[int] = set()
        self._committed_buffer: dict[int, tuple[str, str]] = {}
        self._next_deliver_id = 1
        self._gap_last_query = 0.0
        self.delivered_messages: list[tuple[int, str]] = []

        # Socket multicast del grupo (recibe PREPARE, COMMIT, ABORT)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(('', self.port))

        join_request = struct.pack(
            '4s4s',
            socket.inet_aton(self.multicast_group),
            socket.inet_aton('0.0.0.0'),
        )
        self.sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, join_request)
        self.sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 1)

        # Socket unicast efímero (envía ACK/QUERY/PROPOSE y recibe STATUS)
        self.unicast_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        self.unicast_sock.bind(('', 0))

    def send_multicast(
        self,
        msg_type: str,
        content: str = '',
        msg_id: int | None = None,
        sender: str | None = None,
        **extra: str,
    ) -> None:
        package = encode_message(
            msg_type=msg_type,
            sender=sender or self.name,
            content=content,
            msg_id=msg_id,
            **extra,
        )
        self.sock.sendto(package, (self.multicast_group, self.port))

    def send_unicast(
        self,
        destiny_address: tuple[str, int],
        msg_type: str,
        content: str = '',
        msg_id: int | None = None,
    ) -> None:
        package = encode_message(
            msg_type=msg_type,
            sender=self.name,
            content=content,
            msg_id=msg_id,
        )
        self.unicast_sock.sendto(package, destiny_address)

    def propose(self, content: str) -> None:
        """Envía una propuesta al coordinador para difundirla atómicamente al grupo."""
        self.send_unicast(
            (self.coordinator_host, self.coordinator_port),
            MessageTypes.PROPOSE,
            content=content,
        )

    def _flush_ready_deliveries(self) -> list[tuple[int, str, str]]:
        """Avanza el cursor de entrega en orden estricto por msg_id (requiere self.lock)."""
        ready: list[tuple[int, str, str]] = []
        while True:
            if self._next_deliver_id in self._committed_buffer:
                origin_sender, final_content = self._committed_buffer.pop(self._next_deliver_id)
                self.delivered.add(self._next_deliver_id)
                self.delivered_messages.append((self._next_deliver_id, final_content))
                ready.append((self._next_deliver_id, origin_sender, final_content))
                self._next_deliver_id += 1
            elif self._next_deliver_id in self.aborted:
                self._next_deliver_id += 1
            else:
                break
        return ready

    def _apply_commit(self, msg_id: int, content: str = '', sender: str = '') -> None:
        with self.lock:
            if (
                msg_id in self.delivered
                or msg_id in self.aborted
                or msg_id in self._committed_buffer
                or msg_id < self._next_deliver_id
            ):
                return
            entry = self.pending.pop(msg_id, None)
            final_content = entry['content'] if entry else content
            origin_sender = entry['sender'] if entry else (sender or 'desconocido')
            self._committed_buffer[msg_id] = (origin_sender, final_content)
            ready = self._flush_ready_deliveries()

        for delivered_id, delivered_sender, delivered_content in ready:
            print(f'[{self.name}] [COMMIT #{delivered_id}] ({delivered_sender}): {delivered_content}')

    def _apply_abort(self, msg_id: int) -> None:
        with self.lock:
            if msg_id in self.aborted or msg_id in self.delivered:
                return
            self.pending.pop(msg_id, None)
            self._committed_buffer.pop(msg_id, None)
            self.aborted.add(msg_id)
            ready = self._flush_ready_deliveries()

        print(f'[{self.name}] [ABORT #{msg_id}] Mensaje descartado por falta de consenso.')
        for delivered_id, delivered_sender, delivered_content in ready:
            print(f'[{self.name}] [COMMIT #{delivered_id}] ({delivered_sender}): {delivered_content}')

    def _handle_message(self, message: dict, origin_address: tuple[str, int]) -> None:
        msg_type = message.get('msg_type')
        msg_id = message.get('msg_id')
        sender = message.get('sender', '')
        content = message.get('content', '')

        if msg_type == MessageTypes.PREPARE and msg_id is not None:
            with self.lock:
                if (
                    msg_id not in self.delivered
                    and msg_id not in self.aborted
                    and msg_id not in self._committed_buffer
                    and msg_id >= self._next_deliver_id
                    and msg_id not in self.pending
                ):
                    self.pending[msg_id] = {
                        'sender': sender,
                        'content': content,
                        'timestamp': time.monotonic(),
                    }
                    print(f'[{self.name}] [PENDIENTE #{msg_id}] Esperando confirmación...')
            # Siempre confirmamos al coordinador (incluso si es reintento de PREPARE)
            self.send_unicast(
                (self.coordinator_host, self.coordinator_port),
                MessageTypes.ACK,
                msg_id=msg_id,
            )
            return

        if msg_type == MessageTypes.COMMIT and msg_id is not None:
            self._apply_commit(msg_id, content, message.get('origin_sender', sender))
            return

        if msg_type == MessageTypes.ABORT and msg_id is not None:
            self._apply_abort(msg_id)
            return

        if msg_type == MessageTypes.STATUS and msg_id is not None:
            if content == MessageTypes.COMMIT:
                self._apply_commit(
                    msg_id,
                    content=message.get('payload', ''),
                    sender=message.get('origin_sender', ''),
                )
            elif content == MessageTypes.ABORT:
                self._apply_abort(msg_id)
            return

        if sender != self.name and msg_type == MessageTypes.PING:
            self.send_unicast(origin_address, MessageTypes.RECEIVED, MessageTypes.RECEIVED)

    def _listen_socket(self, sock: socket.socket, label: str) -> None:
        while self.active:
            try:
                data, origin_address = sock.recvfrom(MAX_PACKET_SIZE)
                message = decode_message(data)
                self._handle_message(message, origin_address)
            except OSError:
                if not self.active:
                    break
            except Exception as error:
                if self.active:
                    print(f'[{self.name}] Error ({label}): {error}')

    def _monitor_pending(self) -> None:
        """Consulta al coordinador por mensajes pendientes vencidos o huecos en el orden."""
        while self.active:
            time.sleep(1.0)
            if not self.active:
                break

            to_query: list[int] = []
            now = time.monotonic()
            with self.lock:
                for msg_id, entry in self.pending.items():
                    if now - entry['timestamp'] >= self.pending_timeout:
                        entry['timestamp'] = now
                        to_query.append(msg_id)

                if (
                    self._committed_buffer
                    and self._next_deliver_id not in self.pending
                    and self._next_deliver_id not in self.delivered
                    and self._next_deliver_id not in self.aborted
                    and now - self._gap_last_query >= self.pending_timeout
                ):
                    self._gap_last_query = now
                    to_query.append(self._next_deliver_id)

            for msg_id in to_query:
                if not self.active:
                    break
                try:
                    self.send_unicast(
                        (self.coordinator_host, self.coordinator_port),
                        MessageTypes.QUERY,
                        msg_id=msg_id,
                    )
                except OSError as error:
                    if self.active:
                        print(f'[{self.name}] Error enviando QUERY #{msg_id}: {error}')

    def start_background(self) -> None:
        """Inicia los hilos de escucha (multicast, unicast) y monitoreo de pendientes."""
        print(f'[{self.name}] Escuchando grupo {self.multicast_group}:{self.port}')
        threading.Thread(
            target=self._listen_socket,
            args=(self.sock, 'multicast'),
            daemon=True,
        ).start()
        threading.Thread(
            target=self._listen_socket,
            args=(self.unicast_sock, 'unicast'),
            daemon=True,
        ).start()
        threading.Thread(target=self._monitor_pending, daemon=True).start()

    def iniciate(self) -> None:
        self.start_background()
        while self.active:
            try:
                content = input()
                if content.strip():
                    self.propose(content)
            except (ValueError, OSError) as error:
                if self.active:
                    print(f'[{self.name}] No se pudo enviar el mensaje: {error}')
            except (EOFError, KeyboardInterrupt):
                self.stop()
                break

    def stop(self) -> None:
        self.active = False
        for sock in (self.sock, self.unicast_sock):
            try:
                sock.close()
            except OSError:
                pass
