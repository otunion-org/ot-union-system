from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.routers.signatures import router
from app.schemas import SignatureRequestCreate


def test_signature_routes_are_registered():
    routes = {(route.path, tuple(sorted(route.methods or []))) for route in router.routes}
    assert ("/signature-requests", ("POST",)) in routes
    assert ("/signature-requests", ("GET",)) in routes
    assert ("/signature-requests/{request_id}", ("GET",)) in routes
    assert ("/signature-requests/{request_id}/cancel", ("POST",)) in routes
    assert ("/signature-requests/{request_id}/verification", ("GET",)) in routes
    assert ("/signature-requests/{request_id}/participants/{participant_id}/sign-session", ("POST",)) in routes
    assert ("/signature-requests/{request_id}/participants/{participant_id}/decline", ("POST",)) in routes


def test_signature_request_rejects_duplicate_signers():
    subject = "member-123"
    with pytest.raises(ValidationError):
        SignatureRequestCreate(
            document_version_id=uuid4(),
            participant_subjects=[subject, subject],
        )


def test_signature_request_trims_and_validates_signers():
    request = SignatureRequestCreate(
        document_version_id=uuid4(),
        participant_subjects=[" member-123 "],
    )
    assert request.participant_subjects == ["member-123"]


def test_signature_request_defaults_to_sequential_workflow():
    request = SignatureRequestCreate(
        document_version_id=uuid4(),
        participant_subjects=["member-123"],
    )
    assert request.workflow_mode == "sequential"


def test_signature_request_accepts_parallel_workflow():
    request = SignatureRequestCreate(
        document_version_id=uuid4(),
        participant_subjects=["member-123", "member-456"],
        workflow_mode="parallel",
    )
    assert request.workflow_mode == "parallel"


def test_signature_request_rejects_unknown_workflow():
    with pytest.raises(ValidationError):
        SignatureRequestCreate(
            document_version_id=uuid4(),
            participant_subjects=["member-123"],
            workflow_mode="immediate",
        )



def test_signature_request_accepts_future_timezone_aware_expiry():
    expiry = datetime.now(timezone.utc) + timedelta(days=2)
    request = SignatureRequestCreate(
        document_version_id=uuid4(),
        participant_subjects=["member-123"],
        expires_at=expiry,
    )
    assert request.expires_at == expiry


def test_signature_request_rejects_expiry_without_timezone():
    expiry = datetime.now() + timedelta(days=2)
    with pytest.raises(ValidationError):
        SignatureRequestCreate(
            document_version_id=uuid4(),
            participant_subjects=["member-123"],
            expires_at=expiry,
        )


def test_signature_request_rejects_expiry_in_the_past():
    expiry = datetime.now(timezone.utc) - timedelta(minutes=1)
    with pytest.raises(ValidationError):
        SignatureRequestCreate(
            document_version_id=uuid4(),
            participant_subjects=["member-123"],
            expires_at=expiry,
        )
