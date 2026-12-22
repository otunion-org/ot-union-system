from fastapi import APIRouter, Depends

from app.security import Principal, get_current_principal

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.get("/me")
def current_identity(principal: Principal = Depends(get_current_principal)) -> dict[str, object]:
    """Return the authenticated identity context, never the raw access token."""
    return {
        "subject": principal.subject,
        "tenant_id": principal.tenant_id,
        "scopes": sorted(principal.scopes),
    }
