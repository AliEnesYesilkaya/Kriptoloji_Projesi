"""Runtime configuration model and validation for the TCP relay/crypto server."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from protocol import DEFAULT_HOST, DEFAULT_PORT

VALID_AES_MODES = frozenset({"library", "manual"})


@dataclass
class ServerConfig:
    """Validated runtime settings for the multi-client TCP server."""

    host: str = DEFAULT_HOST
    port: int = DEFAULT_PORT
    received_files_dir: Path = field(default_factory=lambda: Path("Server") / "received_files")
    max_clients: int = 16
    socket_timeout: float | None = None
    aes_mode: str = "library"

    def __post_init__(self) -> None:
        if not isinstance(self.host, str) or not self.host.strip():
            raise ValueError("host must be a non-empty string")
        self.host = self.host.strip()

        if not isinstance(self.port, int) or isinstance(self.port, bool) or not (0 <= self.port <= 65535):
            raise ValueError("port must be an integer between 0 and 65535")

        if not isinstance(self.max_clients, int) or isinstance(self.max_clients, bool) or self.max_clients < 1:
            raise ValueError("max_clients must be at least 1")

        if self.socket_timeout is not None and self.socket_timeout <= 0:
            raise ValueError("socket_timeout must be greater than 0 when set")

        if self.aes_mode not in VALID_AES_MODES:
            raise ValueError(f"aes_mode must be one of {sorted(VALID_AES_MODES)}")

        self.received_files_dir = Path(self.received_files_dir)
