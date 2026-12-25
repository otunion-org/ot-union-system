from fastapi import APIRouter, Depends

from app.security import Principal, get_current_principal

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.get("/me")
def current_user(principal: Principal = Depends(get_current_principal)) -> dict[str, object]:
    """Return validated identity and authorization context without exposing secrets."""
    return {
        "subject": principal.subject,
        "tenant_id": principal.tenant_id,
        "scopes": sorted(principal.scopes),
        "roles": sorted(principal.roles),
        "circle_id": principal.circle_id,
    }
