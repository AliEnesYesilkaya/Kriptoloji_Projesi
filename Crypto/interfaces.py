"""Shared abstract contracts for key exchange and symmetric encryption modules.

Aligned with the project specification:
    - All four key exchange methods (`RSA-2048`, `DH-2048`, `ECDH`, `ML-KEM-768`)
      establish an independent AES-128 key between each Client and the Server.
    - The Server always initiates key material distribution by sending its public
      key/parameters first (`server_initiate`), the Client responds
      (`client_respond`), and the Server completes derivation (`server_finalize`).
"""

from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass

from protocol import AES_IV_SIZE, AES_KEY_SIZE


def derive_aes_key(shared_secret: bytes) -> bytes:
    """Derive a deterministic 128-bit AES key from an arbitrary shared secret."""
    if not isinstance(shared_secret, (bytes, bytearray)) or len(shared_secret) == 0:
        raise ValueError("shared_secret must be non-empty bytes")
    return hashlib.sha256(bytes(shared_secret)).digest()[:AES_KEY_SIZE]


def validate_aes_inputs(key: bytes, iv: bytes | None = None) -> None:
    """Validate AES-128 key length and optional 16-byte IV length."""
    if not isinstance(key, (bytes, bytearray)) or len(key) != AES_KEY_SIZE:
        raise ValueError(f"AES-128 key must be exactly {AES_KEY_SIZE} bytes")
    if iv is not None and (not isinstance(iv, (bytes, bytearray)) or len(iv) != AES_IV_SIZE):
        raise ValueError(f"AES CBC IV must be exactly {AES_IV_SIZE} bytes")


@dataclass(frozen=True)
class KeyExchangeMetrics:
    """Single-run measurement record matching the required report benchmark table."""

    algorithm: str
    keygen_ms: float
    exchange_ms: float
    wire_bytes: int


class KeyExchangeProvider(ABC):
    """Unified Server-first key exchange / KEM contract for RSA, DH, ECDH, and Kyber.

    Wire flow per client-server session:
        1. Client sends `HANDSHAKE_INIT` (selected algorithm, empty payload).
        2. Server calls `server_initiate()` -> sends `server_public_bytes` in
           `HANDSHAKE_RESPONSE`.
        3. Client calls `client_respond(server_public_bytes)` -> obtains
           `(client_response_bytes, aes_key_16_bytes)` and sends
           `client_response_bytes` in `HANDSHAKE_COMPLETE`.
        4. Server calls `server_finalize(client_response_bytes)` -> obtains the
           matching `aes_key_16_bytes` and confirms with `ACK`.
    """

    algorithm_name: str = ""

    @abstractmethod
    def server_initiate(self) -> bytes:
        """Generate Server keypair/parameters and return public bytes for Client."""

    @abstractmethod
    def client_respond(self, server_public_bytes: bytes) -> tuple[bytes, bytes]:
        """Process Server public bytes and return (client_response_bytes, aes_key_16_bytes)."""

    @abstractmethod
    def server_finalize(self, client_response_bytes: bytes) -> bytes:
        """Process Client response bytes on Server and return matching aes_key_16_bytes."""


class SymmetricCipher(ABC):
    """Unified interface for manual and library-backed AES-128-CBC implementations."""

    cipher_name: str = ""

    @abstractmethod
    def encrypt(self, plaintext: bytes, key: bytes, iv: bytes | None = None) -> tuple[bytes, bytes]:
        """Encrypt plaintext with AES-128-CBC; return (iv_16_bytes, ciphertext)."""

    @abstractmethod
    def decrypt(self, ciphertext: bytes, key: bytes, iv: bytes) -> bytes:
        """Decrypt AES-128-CBC ciphertext using the given 16-byte key and IV."""
