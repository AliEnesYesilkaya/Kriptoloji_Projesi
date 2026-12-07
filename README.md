# Secure Communication Project (Server - Client - Client)

A modular TCP client-server communication and PDF transfer system comparing `UNSAFE` (plaintext) and `SAFE` (AES-128-CBC) modes across four key distribution methods (`RSA-2048`, `DH-2048`, `ECDH`, and post-quantum `ML-KEM-768` / Kyber), including a from-scratch manual AES-128-CBC implementation and Wireshark packet analysis.

## Architecture Overview

- **Star Topology (`Client 1 <-> Server <-> Client 2`)**: Clients never connect directly to each other.
- **UNSAFE Mode**: Text and PDF file chunks travel unencrypted in the payload section.
- **SAFE Mode**: Each client establishes its own AES-128 session key with the Server (`HANDSHAKE_INIT` -> `HANDSHAKE_RESPONSE` -> `HANDSHAKE_COMPLETE` -> `ACK`). The Server decrypts incoming payloads, displays/saves them locally, re-encrypts them with the target client's AES-128 key, and forwards them.

## Project Structure

- `protocol.py`: Shared length-prefixed TCP framing and plaintext JSON header contract.
- `Crypto/interfaces.py`: Shared ABCs (`KeyExchangeProvider`, `SymmetricCipher`) and `KeyExchangeMetrics`.
- `Server/`, `Crypto/RSA/`, `Crypto/DiffieHellman/`: TCP hub server, RSA-2048, and DH-2048 (Member 1).
- `Client/`, `Crypto/ECDH/`, `Crypto/Kyber/`: Desktop UI (`customtkinter`), client networking, ECDH, and ML-KEM-768 (Member 2).
- `Crypto/AES/`, `Benchmark/`, `Tests/`: Manual & library AES-128-CBC, 10-run benchmark suite, and automated tests (Member 3).
- `Captures/`: Wireshark `.pcapng` captures (`UNSAFE` and `SAFE` modes).
- `Documentation/`: Assignment specification and technical report assets.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Multi-Computer Deployment Guide

| Machine | Role | Program to Run | Notes |
| --- | --- | --- | --- |
| Computer 1 (Host) | Central Hub & Decrypt/Re-encrypt Server | `python -m Server.server` | Listens on `0.0.0.0:5050`; capture traffic here for server-side `.pcapng` |
| Computer 2 (or 2 & 3) | Client 1 & Client 2 | `python -m Client.app` | Connects to `<SERVER_LAN_IP>:5050`; capture traffic here for client-side `.pcapng` |

*(Update the exact startup module names once `Server/` and `Client/` entrypoints are finalized.)*

## Running Tests

```powershell
python -m unittest discover -s Tests -v
```
