"""Shared network framing and message protocol contract.

This module defines the wire format, packet headers, operation modes, and
socket framing helpers shared across the Server, Client, and Benchmark modules.

Topology & Security Architecture:
    - Star topology: Client 1 <-> Server <-> Client 2 (clients never connect directly).
    - UNSAFE mode: Text and PDF chunks are transmitted as plaintext payloads.
    - SAFE mode: Each client establishes an independent AES-128 session key with
      the Server (`HANDSHAKE_INIT` -> `HANDSHAKE_RESPONSE` -> `HANDSHAKE_COMPLETE` -> `ACK`).
      The Server decrypts incoming messages/PDFs with the sender's key, logs/saves
      them locally, re-encrypts them with the recipient's key, and forwards them.

Wire format for every TCP message:
    [4 bytes: header_len (!I)]
    [4 bytes: payload_len (!I)]
    [header_len bytes: UTF-8 JSON header]
    [payload_len bytes: raw payload (plaintext or AES ciphertext)]

Keeping the JSON header unencrypted and separated from the binary payload
allows Wireshark inspection of handshake metadata and packet sizes while
demonstrating plaintext vs. encrypted payloads in Follow TCP Stream.
"""

from __future__ import annotations

import json
import socket
import struct
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any

FRAME_PREFIX_FORMAT = "!II"
FRAME_PREFIX_SIZE = struct.calcsize(FRAME_PREFIX_FORMAT)  # 8 bytes

DEFAULT_HOST = "0.0.0.0"
DEFAULT_PORT = 5050

AES_KEY_SIZE = 16  # 128-bit AES key
AES_BLOCK_SIZE = 16  # 128-bit AES block
AES_IV_SIZE = 16  # 128-bit CBC IV
PDF_CHUNK_SIZE = 4096  # 4 KiB per PDF chunk
MAX_HEADER_SIZE = 64 * 1024  # 64 KiB header safety cap
MAX_FRAME_PAYLOAD_SIZE = 64 * 1024 * 1024  # 64 MiB safety cap


class ProtocolError(ValueError):
    """Raised when a TCP frame or JSON header violates the protocol contract."""


class SecurityMode(str, Enum):
    """Supported transmission security modes."""

    UNSAFE = "UNSAFE"
    SAFE = "SAFE"


class KeyExchangeAlgorithm(str, Enum):
    """Supported key distribution methods for SAFE mode."""

    NONE = "NONE"
    RSA_2048 = "RSA-2048"
    DH_2048 = "DH-2048"
    ECDH = "ECDH"
    KYBER_768 = "ML-KEM-768"


class PacketType(str, Enum):
    """All valid message types in the communication protocol."""

    REGISTER = "REGISTER"
    REGISTER_ACK = "REGISTER_ACK"
    HANDSHAKE_INIT = "HANDSHAKE_INIT"
    HANDSHAKE_RESPONSE = "HANDSHAKE_RESPONSE"
    HANDSHAKE_COMPLETE = "HANDSHAKE_COMPLETE"
    TEXT = "TEXT"
    PDF_START = "PDF_START"
    PDF_CHUNK = "PDF_CHUNK"
    PDF_END = "PDF_END"
    ACK = "ACK"
    ERROR = "ERROR"


@dataclass
class PacketHeader:
    """Plaintext JSON metadata header accompanying every frame."""

    packet_type: str
    mode: str = SecurityMode.UNSAFE.value
    algorithm: str = KeyExchangeAlgorithm.NONE.value
    sender_id: str = ""
    target_id: str = ""
    iv_hex: str = ""
    chunk_index: int = 0
    total_chunks: int = 0
    filename: str = ""
    extra: dict[str, Any] = field(default_factory=dict)

    def to_bytes(self) -> bytes:
        """Serialize header to compact UTF-8 JSON bytes."""
        return json.dumps(asdict(self), separators=(",", ":"), ensure_ascii=False).encode("utf-8")

    @classmethod
    def from_bytes(cls, data: bytes) -> "PacketHeader":
        """Deserialize UTF-8 JSON bytes into a validated PacketHeader instance."""
        try:
            raw = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProtocolError(f"Invalid header encoding: {exc}") from exc
        if not isinstance(raw, dict) or "packet_type" not in raw:
            raise ProtocolError("Header JSON must be an object containing 'packet_type'")
        try:
            header = cls(**raw)
        except TypeError as exc:
            raise ProtocolError(f"Unexpected header schema: {exc}") from exc
        header.validate()
        return header

    def validate(self) -> None:
        """Validate enum-backed header fields against protocol constants."""
        if self.packet_type not in {item.value for item in PacketType}:
            raise ProtocolError(f"Unsupported packet_type: {self.packet_type!r}")
        if self.mode not in {item.value for item in SecurityMode}:
            raise ProtocolError(f"Unsupported security mode: {self.mode!r}")
        if self.algorithm not in {item.value for item in KeyExchangeAlgorithm}:
            raise ProtocolError(f"Unsupported algorithm: {self.algorithm!r}")


def encode_packet(header: PacketHeader, payload: bytes = b"") -> bytes:
    """Encode a PacketHeader and raw payload into a length-prefixed TCP frame."""
    if not isinstance(payload, (bytes, bytearray)):
        raise TypeError("payload must be bytes or bytearray")
    header.validate()
    header_bytes = header.to_bytes()
    if len(header_bytes) > MAX_HEADER_SIZE:
        raise ProtocolError(f"Header length {len(header_bytes)} exceeds safety limit")
    payload_bytes = bytes(payload)
    if len(payload_bytes) > MAX_FRAME_PAYLOAD_SIZE:
        raise ProtocolError(f"Payload length {len(payload_bytes)} exceeds safety limit")
    prefix = struct.pack(FRAME_PREFIX_FORMAT, len(header_bytes), len(payload_bytes))
    return prefix + header_bytes + payload_bytes


def decode_packet_parts(header_bytes: bytes, payload_bytes: bytes) -> tuple[PacketHeader, bytes]:
    """Decode raw header and payload segments into (PacketHeader, bytes)."""
    return PacketHeader.from_bytes(header_bytes), payload_bytes


def recv_exact(sock: socket.socket, num_bytes: int) -> bytes:
    """Read exactly `num_bytes` from a blocking TCP socket or raise ConnectionError."""
    chunks: list[bytes] = []
    remaining = num_bytes
    while remaining > 0:
        chunk = sock.recv(remaining)
        if not chunk:
            raise ConnectionError("Socket connection closed while reading frame")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def send_packet(sock: socket.socket, header: PacketHeader, payload: bytes = b"") -> int:
    """Encode and send a complete packet over TCP; return total wire byte count."""
    frame = encode_packet(header, payload)
    sock.sendall(frame)
    return len(frame)


def recv_packet(sock: socket.socket) -> tuple[PacketHeader, bytes, int]:
    """Receive one complete packet from TCP; return (header, payload, total_wire_bytes)."""
    prefix = recv_exact(sock, FRAME_PREFIX_SIZE)
    header_len, payload_len = struct.unpack(FRAME_PREFIX_FORMAT, prefix)
    if header_len == 0 or header_len > MAX_HEADER_SIZE:
        raise ProtocolError(f"Header length {header_len} is out of allowed bounds")
    if payload_len > MAX_FRAME_PAYLOAD_SIZE:
        raise ProtocolError(f"Payload length {payload_len} exceeds safety limit")
    header_bytes = recv_exact(sock, header_len)
    payload_bytes = recv_exact(sock, payload_len) if payload_len > 0 else b""
    header = PacketHeader.from_bytes(header_bytes)
    total_wire_bytes = FRAME_PREFIX_SIZE + header_len + payload_len
    return header, payload_bytes, total_wire_bytes
