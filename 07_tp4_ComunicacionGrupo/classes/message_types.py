import enum
import json

MAX_PACKET_SIZE = 4096


class MessageTypes(enum.StrEnum):
    PROPOSE = 'PROPOSE'
    EXTERNAL = 'EXTERNAL'
    PREPARE = 'PREPARE'
    ACK = 'ACK'
    COMMIT = 'COMMIT'
    ABORT = 'ABORT'
    QUERY = 'QUERY'
    STATUS = 'STATUS'
    PING = 'PING'
    RECEIVED = 'RECEIVED'
    INFO = 'INFO'


def encode_message(
    msg_type: str,
    sender: str,
    content: str = '',
    msg_id: int | None = None,
    request_id: str | None = None,
    **extra: str,
) -> bytes:
    """Serializa un paquete del protocolo a JSON en bytes UTF-8 validando el tamaño máximo."""
    payload: dict = {
        'msg_id': msg_id,
        'sender': sender,
        'msg_type': str(msg_type),
        'content': content,
    }
    if request_id is not None:
        payload['request_id'] = request_id
    if extra:
        payload.update(extra)

    encoded = json.dumps(payload).encode('utf-8')
    if len(encoded) > MAX_PACKET_SIZE:
        raise ValueError(
            f'El paquete serializado ({len(encoded)} bytes) excede el límite de {MAX_PACKET_SIZE} bytes.'
        )
    return encoded


def decode_message(data: bytes) -> dict:
    """Deserializa bytes UTF-8 JSON a un diccionario."""
    return json.loads(data.decode('utf-8'))
