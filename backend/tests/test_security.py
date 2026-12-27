import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app import security


def test_protected_access_fails_closed_when_oidc_is_unconfigured(monkeypatch):
    monkeypatch.setattr(security.settings, "oidc_issuer", None)
    monkeypatch.setattr(security.settings, "oidc_audience", None)
    monkeypatch.setattr(security.settings, "oidc_jwks_url", None)

    with pytest.raises(HTTPException) as error:
        security.get_current_principal(credentials=None)

    assert error.value.status_code == 503
    assert error.value.detail == "Identity provider is not configured"


@pytest.mark.parametrize(
    ("issuer", "audience", "jwks_url"),
    [
        (None, "ot-union-api", "https://issuer.example/.well-known/jwks.json"),
        ("https://issuer.example", None, "https://issuer.example/.well-known/jwks.json"),
        ("https://issuer.example", "ot-union-api", None),
    ],
)
def test_partial_oidc_configuration_fails_closed_before_token_validation(
    monkeypatch, issuer, audience, jwks_url
):
    monkeypatch.setattr(security.settings, "oidc_issuer", issuer)
    monkeypatch.setattr(security.settings, "oidc_audience", audience)
    monkeypatch.setattr(security.settings, "oidc_jwks_url", jwks_url)

    with pytest.raises(HTTPException) as error:
        security.get_current_principal(credentials=None)

    assert error.value.status_code == 503
    assert error.value.detail == "Identity provider is not configured"


def test_configured_oidc_requires_bearer_token(monkeypatch):
    monkeypatch.setattr(security.settings, "oidc_issuer", "https://issuer.example")
    monkeypatch.setattr(security.settings, "oidc_audience", "ot-union-api")
    monkeypatch.setattr(security.settings, "oidc_jwks_url", "https://issuer.example/.well-known/jwks.json")

    with pytest.raises(HTTPException) as error:
        security.get_current_principal(credentials=None)

    assert error.value.status_code == 401
    assert error.value.detail == "Bearer token required"


def test_scope_dependency_rejects_missing_scope():
    principal = security.Principal(
        subject="unit-test-user",
        tenant_id="00000000-0000-0000-0000-000000000001",
        scopes=frozenset({"documents:read"}),
    )

    with pytest.raises(HTTPException) as error:
        security.require_scope("documents:write")(principal=principal)

    assert error.value.status_code == 403
    assert error.value.detail == "Insufficient scope"


def test_scope_dependency_allows_required_scope():
    principal = security.Principal(
        subject="unit-test-user",
        tenant_id="00000000-0000-0000-0000-000000000001",
        scopes=frozenset({"documents:read", "documents:write"}),
    )

    assert security.require_scope("documents:write")(principal=principal) is principal


def test_union_chair_role_can_access_legal_workspace():
    principal = security.Principal(
        subject="union-chair",
        tenant_id="00000000-0000-0000-0000-000000000001",
        scopes=frozenset(),
        roles=frozenset({"union_chair"}),
    )

    assert security.require_scope("legal:read")(principal=principal) is principal
    assert security.require_scope("legal:write")(principal=principal) is principal


def test_legal_officer_role_can_access_legal_workspace():
    principal = security.Principal(
        subject="legal-officer",
        tenant_id="00000000-0000-0000-0000-000000000001",
        scopes=frozenset(),
        roles=frozenset({"legal_officer"}),
    )

    assert security.require_scope("legal:read")(principal=principal) is principal
    assert security.require_scope("legal:write")(principal=principal) is principal


def test_secretary_role_does_not_implicitly_gain_legal_write_access():
    principal = security.Principal(
        subject="secretary",
        tenant_id="00000000-0000-0000-0000-000000000001",
        scopes=frozenset(),
        roles=frozenset({"secretary"}),
    )

    with pytest.raises(HTTPException) as error:
        security.require_scope("legal:write")(principal=principal)

    assert error.value.status_code == 403


def test_union_chair_role_can_access_collective_agreement_workspace():
    principal = security.Principal(subject="chair", tenant_id="00000000-0000-0000-0000-000000000001", scopes=frozenset(), roles=frozenset({"union_chair"}))
    for scope in ("agreement:read", "agreement:write", "agreement:review", "agreement:evidence:write"):
        assert security.require_scope(scope)(principal=principal) is principal


def test_legal_officer_can_review_agreement_but_secretary_cannot():
    legal = security.Principal(subject="legal", tenant_id="00000000-0000-0000-0000-000000000001", scopes=frozenset(), roles=frozenset({"legal_officer"}))
    secretary = security.Principal(subject="secretary", tenant_id="00000000-0000-0000-0000-000000000001", scopes=frozenset(), roles=frozenset({"secretary"}))
    assert security.require_scope("agreement:review")(principal=legal) is legal
    with pytest.raises(HTTPException) as error:
        security.require_scope("agreement:review")(principal=secretary)
    assert error.value.status_code == 403



def test_circle_leader_scope_is_forced_to_assigned_circle():
    import uuid

    assigned = uuid.UUID("00000000-0000-0000-0000-000000000015")
    other = uuid.UUID("00000000-0000-0000-0000-000000000014")
    principal = security.Principal(
        subject="circle-leader",
        tenant_id="00000000-0000-0000-0000-000000000001",
        scopes=frozenset({"members:read"}),
        roles=frozenset({"circle_leader"}),
        circle_id=str(assigned),
    )

    assert security.enforce_circle_scope(principal) == assigned
    assert security.enforce_circle_scope(principal, assigned) == assigned
    with pytest.raises(HTTPException) as error:
        security.enforce_circle_scope(principal, other)
    assert error.value.status_code == 403


def test_circle_leader_without_assignment_is_denied():
    principal = security.Principal(
        subject="unassigned-circle-leader",
        tenant_id="00000000-0000-0000-0000-000000000001",
        scopes=frozenset({"members:read"}),
        roles=frozenset({"circle_leader"}),
    )

    with pytest.raises(HTTPException) as error:
        security.enforce_circle_scope(principal)
    assert error.value.status_code == 403


def test_circle_leader_cannot_read_member_from_another_circle():
    import uuid

    principal = security.Principal(
        subject="circle-leader",
        tenant_id="00000000-0000-0000-0000-000000000001",
        scopes=frozenset({"members:read"}),
        roles=frozenset({"circle_leader"}),
        circle_id="00000000-0000-0000-0000-000000000015",
    )

    security.enforce_circle_access(
        principal, uuid.UUID("00000000-0000-0000-0000-000000000015")
    )
    with pytest.raises(HTTPException) as error:
        security.enforce_circle_access(
            principal, uuid.UUID("00000000-0000-0000-0000-000000000014")
        )
    assert error.value.status_code == 404


def test_non_circle_leader_is_not_restricted_by_circle_assignment():
    import uuid

    principal = security.Principal(
        subject="union-chair",
        tenant_id="00000000-0000-0000-0000-000000000001",
        scopes=frozenset({"members:read"}),
        roles=frozenset({"union_chair"}),
    )

    assert security.enforce_circle_scope(
        principal, uuid.UUID("00000000-0000-0000-0000-000000000014")
    ) == uuid.UUID("00000000-0000-0000-0000-000000000014")
    security.enforce_circle_access(
        principal, uuid.UUID("00000000-0000-0000-0000-000000000014")
    )
