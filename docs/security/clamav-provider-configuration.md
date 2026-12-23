# ClamAV provider configuration

The API can select the ClamAV adapter only when `CLAMAV_HOST` is explicitly configured in the protected server environment.

Supported settings:

- `CLAMAV_HOST`: private DNS name or private address of clamd. Unset by default.
- `CLAMAV_PORT`: defaults to 3310.
- `CLAMAV_TIMEOUT_SECONDS`: defaults to 10 seconds.

If the host is absent or blank, the factory returns `UnconfiguredMalwareScanner`, which rejects promotion. This is intentional fail-closed behavior.

Do not commit hostnames for production infrastructure, credentials, or secret values. Restrict daemon access with private networking/firewall policy. This configuration does not enable upload routes, configure a live daemon, or authorize production use. Verify the actual daemon and signature database operationally before enabling any upload workflow.
