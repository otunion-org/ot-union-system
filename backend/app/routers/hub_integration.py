"""Read-only OT Union Hub integration readiness endpoint."""
from urllib.parse import urlparse

from fastapi import APIRouter, Depends

from app.security import Principal, require_scope
from app.settings import settings

router = APIRouter(prefix="/integrations/hub", tags=["integrations"])


@router.get("/status")
def hub_integration_status(
    principal: Principal = Depends(require_scope("integrations:read")),
) -> dict:
    """Report local configuration only; does not probe or call the Hub API."""
    configured_url = bool(settings.hub_api_base_url)
    parsed = urlparse(settings.hub_api_base_url or "")
    secure_url = parsed.scheme == "https" and bool(parsed.hostname)
    credentials_present = bool(settings.hub_api_token)
    ready_for_contract_testing = configured_url and secure_url and credentials_present
    return {
        "system": "OT Union Hub",
        "mode": "read_only",
        "configured": ready_for_contract_testing,
        "api_url_configured": configured_url,
        "https_configured": secure_url,
        "service_credentials_configured": credentials_present,
        "live_connection_verified": False,
        "note": "Live connection remains disabled until the Hub owner-approved API contract and test environment are supplied.",
    }
