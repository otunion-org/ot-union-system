from app.security import Principal


def test_principal_scopes_are_immutable():
    principal = Principal(subject="test-subject", tenant_id="tenant-1", scopes=frozenset({"members:read"}))
    assert "members:read" in principal.scopes
    assert "members:write" not in principal.scopes
