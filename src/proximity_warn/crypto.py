from __future__ import annotations

import os

from cryptography.hazmat.primitives.asymmetric.x25519 import (
    X25519PrivateKey,
    X25519PublicKey,
)
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes, serialization


def generate_identity() -> tuple[X25519PrivateKey, bytes]:
    private = X25519PrivateKey.generate()
    public = private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return private, public


def public_from_bytes(raw: bytes) -> X25519PublicKey:
    return X25519PublicKey.from_public_bytes(raw)


def new_content_key() -> bytes:
    return os.urandom(32)


def encrypt_payload(content_key: bytes, plaintext: bytes) -> bytes:
    nonce = os.urandom(12)
    return nonce + AESGCM(content_key).encrypt(nonce, plaintext, None)


def decrypt_payload(content_key: bytes, blob: bytes) -> bytes:
    nonce, body = blob[:12], blob[12:]
    return AESGCM(content_key).decrypt(nonce, body, None)


def wrap_key(recipient_public: bytes, content_key: bytes) -> bytes:
    ephemeral = X25519PrivateKey.generate()
    shared = ephemeral.exchange(public_from_bytes(recipient_public))
    wrap_key_bytes = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"proximity-warn-wrap",
    ).derive(shared)
    eph_pub = ephemeral.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return eph_pub + encrypt_payload(wrap_key_bytes, content_key)


def unwrap_key(recipient_private: X25519PrivateKey, blob: bytes) -> bytes:
    eph_pub, wrapped = blob[:32], blob[32:]
    shared = recipient_private.exchange(public_from_bytes(eph_pub))
    wrap_key_bytes = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"proximity-warn-wrap",
    ).derive(shared)
    return decrypt_payload(wrap_key_bytes, wrapped)
