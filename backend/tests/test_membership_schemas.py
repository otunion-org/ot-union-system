import pytest
from pydantic import ValidationError

from app.schemas import CircleCreate, CircleUpdate


def test_circle_code_is_required_and_constrained():
    with pytest.raises(ValidationError):
        CircleCreate(code="bad code", name="Test")
    assert CircleCreate(code="C-01", name="Test").code == "C-01"


def test_circle_patch_allows_deactivation():
    assert CircleUpdate(is_active=False).is_active is False


def test_empty_circle_patch_is_representable_for_api_rejection():
    assert CircleUpdate().model_dump(exclude_unset=True, exclude_none=True) == {}
