from app.database import Base
from app import models  # noqa: F401


def test_oauth_state_table_is_registered():
    table = Base.metadata.tables["mailbox_oauth_states"]
    assert "state_hash" in table.c
    assert "nonce_hash" in table.c
    assert "pkce_verifier_secret_ref" in table.c
    assert "consumed_at" in table.c
    assert "expires_at" in table.c


def test_oauth_state_is_unique_and_bound_to_mailbox_tenant():
    table = Base.metadata.tables["mailbox_oauth_states"]
    assert any(c.name == "uq_mailbox_oauth_state_hash" for c in table.constraints)
    assert any(c.name == "fk_mailbox_oauth_state_mailbox_tenant" for c in table.constraints)
    assert "pkce_verifier" not in table.c
