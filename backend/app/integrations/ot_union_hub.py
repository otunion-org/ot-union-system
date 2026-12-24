"""Configuration boundary for the external OT Union Hub membership source.

This module deliberately does not guess API routes or payload fields. Live
requests must only be implemented after Alpha Fox provides its API contract
and a dedicated read-only service credential.
"""

from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass(frozen=True)
class OTUnionHubConfig:
    api_base_url: str | None
    read_token: str | None
    timeout_seconds: float = 10.0

    @property
    def is_configured(self) -> bool:
        if not self.api_base_url or not self.read_token:
            return False
        parsed = urlparse(self.api_base_url)
        return parsed.scheme == "https" and bool(parsed.netloc)

    def readiness(self) -> dict[str, bool | str]:
        """Return safe operational metadata; never return credentials."""
        return {
            "provider": "ot_union_hub",
            "configured": self.is_configured,
            "mode": "read_only",
            "live_sync_enabled": False,
        }


def build_ot_union_hub_config(settings: object) -> OTUnionHubConfig:
    """Build config from backend settings without exposing secrets to clients."""
    return OTUnionHubConfig(
        api_base_url=getattr(settings, "ot_union_hub_api_base_url", None),
        read_token=getattr(settings, "ot_union_hub_read_token", None),
        timeout_seconds=float(getattr(settings, "ot_union_hub_timeout_seconds", 10.0)),
    )
