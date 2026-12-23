import pytest
from pydantic import ValidationError

from app.schemas import RoleAssignmentCreate, RoleAssignmentRevoke


def test_role_assignment_revoke_trims_reason():
    payload = RoleAssignmentRevoke(reason="  Хугацаа дууссан  ")
    assert payload.reason == "Хугацаа дууссан"


@pytest.mark.parametrize("reason", ["", "  ", "ab", "  x "])
def test_role_assignment_revoke_rejects_blank_or_short_reason(reason):
    with pytest.raises(ValidationError):
        RoleAssignmentRevoke(reason=reason)


def test_role_assignment_requires_timezone_on_validity_dates():
    from datetime import datetime
    import uuid

    with pytest.raises(ValidationError):
        RoleAssignmentCreate(
            user_id=uuid.uuid4(),
            role="circle:chair",
            authority_ref="resolution-2026-01",
            valid_from=datetime(2026, 1, 1),
        )
