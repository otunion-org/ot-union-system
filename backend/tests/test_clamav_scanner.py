from io import BytesIO

import pytest

from app.clamav_scanner import ClamAVDaemonScanner
from app.malware_scanning import MalwareScannerUnavailable, ScanStatus


class FakeSocket:
    def __init__(self, response):
        self.response = response
        self.sent = bytearray()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def settimeout(self, value):
        self.timeout = value

    def sendall(self, payload):
        self.sent.extend(payload)

    def recv(self, size):
        if not self.response:
            return b""
        chunk, self.response = self.response[:size], self.response[size:]
        return chunk


def install_fake_sockets(monkeypatch, responses):
    sockets = []

    def connect(address, timeout):
        sock = FakeSocket(responses.pop(0))
        sockets.append(sock)
        return sock

    monkeypatch.setattr(
        "app.clamav_scanner.socket.create_connection", connect
    )
    return sockets


def test_clean_scan_records_engine_and_version(monkeypatch):
    sockets = install_fake_sockets(
        monkeypatch,
        [
            b"ClamAV 1.4.2/27930\0",
            b"stream: OK\0",
        ],
    )
    source = BytesIO(b"sample document")
    scanner = ClamAVDaemonScanner("clamav.internal", timeout_seconds=2)

    result = scanner.scan(source)

    assert result.status is ScanStatus.CLEAN
    assert result.engine == "ClamAV"
    assert result.signature_version.startswith("ClamAV 1.4.2")
    assert sockets[1].sent.startswith(b"zINSTREAM\0")
    assert source.tell() == 0


def test_infected_scan_is_not_clean(monkeypatch):
    install_fake_sockets(
        monkeypatch,
        [
            b"ClamAV 1.4.2/db\0",
            b"stream: Eicar-Test-Signature FOUND\0",
        ],
    )
    result = ClamAVDaemonScanner("clamav.internal").scan(BytesIO(b"sample"))
    assert result.status is ScanStatus.INFECTED


def test_daemon_timeout_fails_closed(monkeypatch):
    def timeout(*args, **kwargs):
        raise TimeoutError("timeout")

    monkeypatch.setattr("app.clamav_scanner.socket.create_connection", timeout)
    scanner = ClamAVDaemonScanner("clamav.internal", timeout_seconds=0.1)

    with pytest.raises(MalwareScannerUnavailable):
        scanner.scan(BytesIO(b"sample"))


def test_invalid_version_fails_closed(monkeypatch):
    install_fake_sockets(monkeypatch, [b"not-clamav\0"])
    scanner = ClamAVDaemonScanner("clamav.internal")

    with pytest.raises(MalwareScannerUnavailable, match="version"):
        scanner.scan(BytesIO(b"sample"))


def test_configuration_is_validated():
    with pytest.raises(ValueError):
        ClamAVDaemonScanner("")
    with pytest.raises(ValueError):
        ClamAVDaemonScanner("clamav.internal", port=0)
    with pytest.raises(ValueError):
        ClamAVDaemonScanner("clamav.internal", timeout_seconds=0)
