import socket
import threading
import time

from classes.message_types import MAX_PACKET_SIZE, MessageTypes, decode_message, encode_message
from classes.miembro import Miembro


class Coordinador(Miembro):
    """Miembro coordinador central: serializa mensajes externos/internos con 2PC."""

    def __init__(
        self,
        name: str,
        multicast_group: str,
        port: int,
        coordinator_port: int = 6000,
        expected_members: int = 2,
        ack_timeout: float = 3.0,
        max_retries: int = 2,
    ):
        super().__init__(
            name=name,
            multicast_group=multicast_group,
            port=port,
            coordinator_host='127.0.0.1',
            coordinator_port=coordinator_port,
        )
        self.expected_members = expected_members
        self.ack_timeout = ack_timeout
        self.max_retries = max_retries

        self.coord_lock = threading.Lock()
        self.tx_lock = threading.Lock()
        self._next_msg_id = 1
        self.decisions: dict[int, tuple[str, str, str]] = {}
        self.ack_events: dict[int, tuple[set[str], threading.Event]] = {}

        # Socket unicast dedicado para EXTERNAL, PROPOSE, ACK y QUERY
        self.coord_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        self.coord_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.coord_sock.bind(('', self.coordinator_port))

    def _send_coord_reply(
        self,
        destiny_address: tuple[str, int],
        msg_type: str,
        content: str = '',
        msg_id: int | None = None,
        request_id: str | None = None,
        **extra: str,
    ) -> None:
        package = encode_message(
            msg_type=msg_type,
            sender=self.name,
            content=content,
            msg_id=msg_id,
            request_id=request_id,
            **extra,
        )
        self.coord_sock.sendto(package, destiny_address)

    def _handle_proposal(
        self,
        origin_sender: str,
        content: str,
        reply_address: tuple[str, int] | None,
        source_type: str,
        request_id: str | None = None,
    ) -> None:
        """Ejecuta Fase 1 (PREPARE) y Fase 2 (COMMIT/ABORT) en orden total."""
        with self.tx_lock:
            msg_id = self._next_msg_id
            self._next_msg_id += 1

            acks: set[str] = set()
            ack_event = threading.Event()
            with self.coord_lock:
                self.ack_events[msg_id] = (acks, ack_event)

            # El coordinador también es miembro del grupo: guarda el mensaje en pendiente
            with self.lock:
                self.pending[msg_id] = {
                    'sender': origin_sender,
                    'content': content,
                    'timestamp': time.monotonic(),
                }

            print(
                f'[{self.name}] Iniciando 2PC msg_id={msg_id} '
                f'de {origin_sender} ({source_type}): "{content}"'
            )

            # Fase 1: PREPARE con reintentos ante pérdida UDP
            decision = str(MessageTypes.ABORT)
            try:
                attempts = self.max_retries + 1
                step_timeout = self.ack_timeout / attempts
                for attempt in range(1, attempts + 1):
                    if not self.active:
                        return
                    if self.expected_members == 0:
                        ack_event.set()
                        break
                    self.send_multicast(
                        MessageTypes.PREPARE,
                        content=content,
                        msg_id=msg_id,
                        sender=origin_sender,
                    )
                    if ack_event.wait(timeout=step_timeout):
                        break
                    if attempt < attempts:
                        with self.coord_lock:
                            ack_count = len(acks)
                        print(
                            f'[{self.name}] Reintentando PREPARE #{msg_id} '
                            f'({ack_count}/{self.expected_members} ACKs)'
                        )

                # Fase 2: Decisión atómica (COMMIT si todos confirmaron, ABORT si no)
                if ack_event.is_set():
                    decision = str(MessageTypes.COMMIT)
                    with self.coord_lock:
                        self.decisions[msg_id] = (decision, content, origin_sender)
                    self.send_multicast(
                        MessageTypes.COMMIT,
                        content=content,
                        msg_id=msg_id,
                        origin_sender=origin_sender,
                    )
                    self._apply_commit(msg_id, content, origin_sender)
                else:
                    with self.coord_lock:
                        self.decisions[msg_id] = (decision, content, origin_sender)
                    self.send_multicast(MessageTypes.ABORT, msg_id=msg_id)
                    self._apply_abort(msg_id)
            except (ValueError, OSError) as error:
                if self.active:
                    print(f'[{self.name}] Error en 2PC msg_id={msg_id}: {error}')
                with self.coord_lock:
                    self.decisions.setdefault(msg_id, (decision, content, origin_sender))
                self._apply_abort(msg_id)
            finally:
                with self.coord_lock:
                    self.ack_events.pop(msg_id, None)

        if source_type == MessageTypes.EXTERNAL and reply_address is not None and self.active:
            try:
                self._send_coord_reply(
                    reply_address,
                    MessageTypes.STATUS,
                    content=decision,
                    msg_id=msg_id,
                    request_id=request_id,
                )
            except OSError as error:
                if self.active:
                    print(f'[{self.name}] Error respondiendo a externo: {error}')

    def propose(self, content: str) -> None:
        """El coordinador procesa directamente sus propios mensajes en 2PC."""
        threading.Thread(
            target=self._handle_proposal,
            args=(self.name, content, None, MessageTypes.PROPOSE, None),
            daemon=True,
        ).start()

    def _listen_coordinator(self) -> None:
        print(f'[{self.name}] Coordinador escuchando unicast en puerto {self.coordinator_port}')
        while self.active:
            try:
                data, origin_address = self.coord_sock.recvfrom(MAX_PACKET_SIZE)
                message = decode_message(data)
                msg_type = message.get('msg_type')
                msg_id = message.get('msg_id')
                sender = message.get('sender', '')
                content = message.get('content', '')
                request_id = message.get('request_id')

                if msg_type == MessageTypes.ACK and msg_id is not None:
                    if sender and sender != self.name:
                        with self.coord_lock:
                            entry = self.ack_events.get(msg_id)
                            if entry is not None:
                                acks, event = entry
                                acks.add(sender)
                                if len(acks) >= self.expected_members:
                                    event.set()
                    continue

                if msg_type == MessageTypes.QUERY and msg_id is not None:
                    with self.coord_lock:
                        record = self.decisions.get(msg_id)
                    if record is not None:
                        decision, orig_content, orig_sender = record
                        self._send_coord_reply(
                            origin_address,
                            MessageTypes.STATUS,
                            content=decision,
                            msg_id=msg_id,
                            payload=orig_content,
                            origin_sender=orig_sender,
                        )
                    continue

                if msg_type in (MessageTypes.EXTERNAL, MessageTypes.PROPOSE):
                    threading.Thread(
                        target=self._handle_proposal,
                        args=(sender, content, origin_address, msg_type, request_id),
                        daemon=True,
                    ).start()

            except OSError:
                if not self.active:
                    break
            except Exception as error:
                if self.active:
                    print(f'[{self.name}] Error coordinador: {error}')

    def start_background(self) -> None:
        super().start_background()
        threading.Thread(target=self._listen_coordinator, daemon=True).start()

    def stop(self) -> None:
        super().stop()
        try:
            self.coord_sock.close()
        except OSError:
            pass
