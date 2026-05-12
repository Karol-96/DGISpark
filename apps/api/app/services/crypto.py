"""AES-GCM at-rest encryption for platform tokens etc."""
import base64
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from ..config import get_settings


def _key() -> bytes:
    raw = get_settings().encryption_key.encode()
    # accept either 32 raw bytes or base64
    if len(raw) == 32:
        return raw
    try:
        decoded = base64.b64decode(raw)
        if len(decoded) == 32:
            return decoded
    except Exception:
        pass
    # dev fallback: hash-pad to 32 bytes
    return (raw + b"\x00" * 32)[:32]


def encrypt(plaintext: str) -> str:
    aes = AESGCM(_key())
    nonce = os.urandom(12)
    ct = aes.encrypt(nonce, plaintext.encode(), associated_data=None)
    return base64.b64encode(nonce + ct).decode()


def decrypt(token: str) -> str:
    aes = AESGCM(_key())
    blob = base64.b64decode(token)
    nonce, ct = blob[:12], blob[12:]
    return aes.decrypt(nonce, ct, associated_data=None).decode()
