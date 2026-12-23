"""ClamAV clamd adapter using the TCP INSTREAM protocol.

Connect only to a trusted private daemon. This module is a provider adapter;
it does not expose a public endpoint or enable document uploads.
"""
from __future__ import annotations

import socket
import struct
from typing import BinaryIO

from app.malware_scanning import (
    MalwareScannerUnavailable,
    ScanResult,
    ScanStatus,
)


class ClamAVDaemonScanner:
    """Scan a seekable binary stream through a private clamd TCP endpoint."""

    def __init__(
        self,
        host: str,
        port: int = 3310,
        timeout_seconds: float = 10.0,
        chunk_size: int = 64 * 1024,
    ) -> None:
        if not host.strip():
            raise ValueError("ClamAV host is required")
        if not 1 <= port <= 65535:
            raise ValueError("ClamAV port is invalid")
        if timeout_seconds <= 0:
            raise ValueError("ClamAV timeout must be positive")
        if not 1 <= chunk_size <= 1024 * 1024:
            raise ValueError("ClamAV chunk size is invalid")
        self.host = host
        self.port = port
        self.timeout_seconds = timeout_seconds
        self.chunk_size = chunk_size

    def _request(self, payload: bytes) -> str:
        try:
            with socket.create_connection(
                (self.host, self.port), timeout=self.timeout_seconds
            ) as connection:
                connection.settimeout(self.timeout_seconds)
                connection.sendall(payload)
                response = bytearray()
                while len(response) <= 4096:
                    part = connection.recv(512)
                    if not part:
                        break
                    response.extend(part)
                    if b"\0" in response or b"\n" in response:
                        break
            if not response or len(response) > 4096:
                raise MalwareScannerUnavailable("ClamAV returned an invalid response")
            return bytes(response).rstrip(b"\0\r\n").decode("utf-8", "strict")
        except MalwareScannerUnavailable:
            raise
        except (OSError, TimeoutError, UnicodeError) as exc:
            raise MalwareScannerUnavailable(
                "ClamAV daemon is unavailable or timed out"
            ) from exc

    def _version(self) -> str:
        version = self._request(b"zVERSION\0")
        if not version.startswith("ClamAV "):
            raise MalwareScannerUnavailable("ClamAV version response is invalid")
        return version

    def scan(self, source: BinaryIO) -> ScanResult:
        version = self._version()
        try:
            source.seek(0)
            with socket.create_connection(
                (self.host, self.port), timeout=self.timeout_seconds
            ) as connection:
                connection.settimeout(self.timeout_seconds)
                connection.sendall(b"zINSTREAM\0")
                while True:
                    chunk = source.read(self.chunk_size)
                    if not chunk:
                        break
                    if not isinstance(chunk, bytes):
                        raise MalwareScannerUnavailable(
                            "ClamAV input must be a binary stream"
                        )
                    connection.sendall(struct.pack("!I", len(chunk)))
                    connection.sendall(chunk)
                connection.sendall(struct.pack("!I", 0))
                response = bytearray()
                while len(response) <= 4096:
                    part = connection.recv(512)
                    if not part:
                        break
                    response.extend(part)
                    if b"\0" in response or b"\n" in response:
                        break
            if not response or len(response) > 4096:
                raise MalwareScannerUnavailable("ClamAV scan response is invalid")
            message = bytes(response).rstrip(b"\0\r\n").decode("utf-8", "strict")
        except MalwareScannerUnavailable:
            raise
        except (OSError, TimeoutError, UnicodeError) as exc:
            raise MalwareScannerUnavailable("ClamAV scan failed or timed out") from exc
        finally:
            try:
                source.seek(0)
            except (AttributeError, OSError):
                pass

        if message.endswith(": OK"):
            status = ScanStatus.CLEAN
        elif message.endswith(" FOUND"):
            status = ScanStatus.INFECTED
        elif message.endswith(" ERROR"):
            status = ScanStatus.ERROR
        else:
            raise MalwareScannerUnavailable("ClamAV returned an unrecognized result")

        return ScanResult(
            status=status,
            engine="ClamAV",
            signature_version=version,
            detail_code=message.rsplit(": ", 1)[-1],
        )
