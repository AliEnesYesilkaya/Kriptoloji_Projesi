"""Baseline unit tests for shared protocol framing and crypto interface helpers."""

from __future__ import annotations

import struct
import unittest

from Crypto.interfaces import KeyExchangeMetrics, KeyExchangeProvider, derive_aes_key, validate_aes_inputs
from protocol import (
    AES_KEY_SIZE,
    FRAME_PREFIX_FORMAT,
    KeyExchangeAlgorithm,
    MAX_HEADER_SIZE,
    PacketHeader,
    PacketType,
    ProtocolError,
    SecurityMode,
    encode_packet,
    recv_packet,
    send_packet,
)


class _ChunkedMemorySocket:
    """In-memory socket stub simulating fragmented TCP reads without OS loopback."""

    def __init__(self, read_chunk_limit: int = 7) -> None:
        self._buffer = bytearray()
        self._read_chunk_limit = read_chunk_limit

    def sendall(self, data: bytes) -> None:
        self._buffer.extend(data)

    def recv(self, num_bytes: int) -> bytes:
        if not self._buffer:
            return b""
        take = min(num_bytes, self._read_chunk_limit, len(self._buffer))
        chunk = bytes(self._buffer[:take])
        del self._buffer[:take]
        return chunk


class _DummyKexProvider(KeyExchangeProvider):
    """Minimal deterministic provider verifying the Server-first handshake contract."""

    algorithm_name = KeyExchangeAlgorithm.ECDH.value

    def __init__(self) -> None:
        self._server_secret = b"server-secret-part"

    def server_initiate(self) -> bytes:
        return self._server_secret

    def client_respond(self, server_public_bytes: bytes) -> tuple[bytes, bytes]:
        client_part = b"client-secret-part"
        aes_key = derive_aes_key(server_public_bytes + client_part)
        return client_part, aes_key

    def server_finalize(self, client_response_bytes: bytes) -> bytes:
        return derive_aes_key(self._server_secret + client_response_bytes)


class TestProtocolFraming(unittest.TestCase):
    """Verify length-prefixed TCP framing and JSON header validation."""

    def test_encode_and_fragmented_socket_roundtrip(self) -> None:
        header = PacketHeader(
            packet_type=PacketType.TEXT.value,
            mode=SecurityMode.SAFE.value,
            algorithm=KeyExchangeAlgorithm.KYBER_768.value,
            sender_id="client_1",
            target_id="client_2",
            iv_hex="00" * 16,
        )
        payload = b"encrypted-payload-bytes"
        mem_sock = _ChunkedMemorySocket(read_chunk_limit=5)

        sent_bytes = send_packet(mem_sock, header, payload)  # type: ignore[arg-type]
        received_header, received_payload, wire_bytes = recv_packet(mem_sock)  # type: ignore[arg-type]

        self.assertEqual(sent_bytes, wire_bytes)
        self.assertEqual(received_header, header)
        self.assertEqual(received_payload, payload)

    def test_server_first_handshake_wire_sequence(self) -> None:
        server_kex = _DummyKexProvider()
        client_kex = _DummyKexProvider()
        wire = _ChunkedMemorySocket(read_chunk_limit=11)

        # 1. Client -> Server: HANDSHAKE_INIT
        send_packet(
            wire,  # type: ignore[arg-type]
            PacketHeader(
                packet_type=PacketType.HANDSHAKE_INIT.value,
                mode=SecurityMode.SAFE.value,
                algorithm=KeyExchangeAlgorithm.ECDH.value,
                sender_id="client_1",
            ),
        )
        init_hdr, _, _ = recv_packet(wire)  # type: ignore[arg-type]
        self.assertEqual(init_hdr.packet_type, PacketType.HANDSHAKE_INIT.value)

        # 2. Server -> Client: HANDSHAKE_RESPONSE (server public bytes)
        server_pub = server_kex.server_initiate()
        send_packet(
            wire,  # type: ignore[arg-type]
            PacketHeader(
                packet_type=PacketType.HANDSHAKE_RESPONSE.value,
                mode=SecurityMode.SAFE.value,
                algorithm=KeyExchangeAlgorithm.ECDH.value,
                sender_id="SERVER",
                target_id="client_1",
            ),
            server_pub,
        )
        resp_hdr, resp_payload, _ = recv_packet(wire)  # type: ignore[arg-type]
        self.assertEqual(resp_hdr.packet_type, PacketType.HANDSHAKE_RESPONSE.value)

        # 3. Client -> Server: HANDSHAKE_COMPLETE (client response bytes)
        client_msg, client_aes_key = client_kex.client_respond(resp_payload)
        send_packet(
            wire,  # type: ignore[arg-type]
            PacketHeader(
                packet_type=PacketType.HANDSHAKE_COMPLETE.value,
                mode=SecurityMode.SAFE.value,
                algorithm=KeyExchangeAlgorithm.ECDH.value,
                sender_id="client_1",
                target_id="SERVER",
            ),
            client_msg,
        )
        comp_hdr, comp_payload, _ = recv_packet(wire)  # type: ignore[arg-type]
        self.assertEqual(comp_hdr.packet_type, PacketType.HANDSHAKE_COMPLETE.value)

        # 4. Server derives matching AES key and sends ACK
        server_aes_key = server_kex.server_finalize(comp_payload)
        self.assertEqual(client_aes_key, server_aes_key)
        self.assertEqual(len(server_aes_key), AES_KEY_SIZE)

        send_packet(
            wire,  # type: ignore[arg-type]
            PacketHeader(
                packet_type=PacketType.ACK.value,
                mode=SecurityMode.SAFE.value,
                algorithm=KeyExchangeAlgorithm.ECDH.value,
                sender_id="SERVER",
                target_id="client_1",
            ),
        )
        ack_hdr, _, _ = recv_packet(wire)  # type: ignore[arg-type]
        self.assertEqual(ack_hdr.packet_type, PacketType.ACK.value)

    def test_rejects_oversized_header_frame(self) -> None:
        mem_sock = _ChunkedMemorySocket()
        mem_sock.sendall(struct.pack(FRAME_PREFIX_FORMAT, MAX_HEADER_SIZE + 1, 0))
        with self.assertRaises(ProtocolError):
            recv_packet(mem_sock)  # type: ignore[arg-type]

    def test_rejects_unknown_packet_type(self) -> None:
        bad_header = PacketHeader(packet_type="UNKNOWN_PACKET")
        with self.assertRaises(ProtocolError):
            encode_packet(bad_header, b"data")

    def test_rejects_malformed_json_header(self) -> None:
        mem_sock = _ChunkedMemorySocket()
        bad_json = b"{not-valid-json"
        mem_sock.sendall(struct.pack(FRAME_PREFIX_FORMAT, len(bad_json), 0) + bad_json)
        with self.assertRaises(ProtocolError):
            recv_packet(mem_sock)  # type: ignore[arg-type]


class TestCryptoInterfaceHelpers(unittest.TestCase):
    """Verify shared key derivation, metrics record, and AES validation helpers."""

    def test_derive_aes_key_produces_16_bytes(self) -> None:
        key_a = derive_aes_key(b"shared-secret-material")
        key_b = derive_aes_key(b"shared-secret-material")
        self.assertEqual(len(key_a), AES_KEY_SIZE)
        self.assertEqual(key_a, key_b)

    def test_validate_aes_inputs_rejects_invalid_lengths(self) -> None:
        with self.assertRaises(ValueError):
            validate_aes_inputs(b"short-key")
        with self.assertRaises(ValueError):
            validate_aes_inputs(b"0" * 16, b"short-iv")
        validate_aes_inputs(b"0" * 16, b"1" * 16)

    def test_metrics_dataclass_stores_fields(self) -> None:
        sample = KeyExchangeMetrics(
            algorithm=KeyExchangeAlgorithm.KYBER_768.value,
            keygen_ms=0.42,
            exchange_ms=0.65,
            wire_bytes=2272,
        )
        self.assertEqual(sample.algorithm, "ML-KEM-768")
        self.assertEqual(sample.wire_bytes, 2272)


if __name__ == "__main__":
    unittest.main()
