"""Read-only operational status for the OT Union Hub integration."""

from fastapi import APIRouter, Depends

from app.integrations.ot_union_hub import build_ot_union_hub_config
from app.security import Principal, require_scope
from app.settings import settings

router = APIRouter(prefix="/integrations", tags=["integrations"])


@router.get("/ot-union-hub/status")
def ot_union_hub_status(
    _principal: Principal = Depends(require_scope("integrations:read")),
) -> dict[str, bool | str]:
    """Expose readiness only; never return the API URL or service credential."""
    return build_ot_union_hub_config(settings).readiness()
