import pytest
from pydantic import ValidationError

from app.schemas import CircleCreate, CircleUpdate, MemberCircleUpdate, MemberStatusUpdate


def test_member_status_accepts_only_defined_lifecycle_values():
    for value in ("pending", "active", "suspended", "resigned"):
        assert MemberStatusUpdate(status=value).status == value


def test_member_status_rejects_unknown_value():
    with pytest.raises(ValidationError):
        MemberStatusUpdate(status="approved")


def test_member_circle_can_be_assigned_or_cleared():
    import uuid
    circle_id = uuid.uuid4()
    assert MemberCircleUpdate(circle_id=circle_id).circle_id == circle_id
    assert MemberCircleUpdate(circle_id=None).circle_id is None


def test_circle_code_is_required_and_constrained():
    with pytest.raises(ValidationError):
        CircleCreate(code="bad code", name="Test")
    assert CircleCreate(code="C-01", name="Test").code == "C-01"


def test_circle_patch_allows_deactivation():
    assert CircleUpdate(is_active=False).is_active is False


def test_empty_circle_patch_is_representable_for_api_rejection():
    assert CircleUpdate().model_dump(exclude_unset=True, exclude_none=True) == {}
