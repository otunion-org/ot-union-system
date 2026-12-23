from app.clamav_scanner import ClamAVDaemonScanner
from app.malware_scanning import UnconfiguredMalwareScanner
from app.scanner_factory import build_malware_scanner
from app.settings import Settings


def test_missing_clamav_host_keeps_fail_closed_default():
    config = Settings(clamav_host=None)
    assert isinstance(build_malware_scanner(config), UnconfiguredMalwareScanner)


def test_configured_private_host_selects_clamav_adapter():
    config = Settings(
        clamav_host="clamav.internal",
        clamav_port=3310,
        clamav_timeout_seconds=4.5,
    )
    scanner = build_malware_scanner(config)
    assert isinstance(scanner, ClamAVDaemonScanner)
    assert scanner.host == "clamav.internal"
    assert scanner.port == 3310
    assert scanner.timeout_seconds == 4.5


def test_blank_host_keeps_fail_closed_default():
    config = Settings(clamav_host="   ")
    assert isinstance(build_malware_scanner(config), UnconfiguredMalwareScanner)
