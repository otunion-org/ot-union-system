"""Select a malware scanner from explicit server-side configuration."""
from __future__ import annotations

from app.clamav_scanner import ClamAVDaemonScanner
from app.malware_scanning import MalwareScanner, UnconfiguredMalwareScanner
from app.settings import Settings, settings


def build_malware_scanner(config: Settings = settings) -> MalwareScanner:
    """Return ClamAV only when a private daemon host is explicitly configured.

    Missing configuration intentionally returns the fail-closed default.
    This factory does not open upload routes or grant any document permissions.
    """
    if config.clamav_host is None or not config.clamav_host.strip():
        return UnconfiguredMalwareScanner()
    return ClamAVDaemonScanner(
        host=config.clamav_host.strip(),
        port=config.clamav_port,
        timeout_seconds=config.clamav_timeout_seconds,
    )
