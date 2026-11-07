import pytest
from pydantic import ValidationError

from app.schemas.provenance import Provenance, SourceRef


def test_default_verification_is_unverified():
    p = Provenance(evidence_status="hypothesis")
    assert p.verification == "unverified"
    assert p.sources == []


def test_hypothesis_without_sources_is_allowed():
    Provenance(evidence_status="engineering_assumption")


def test_source_supported_requires_a_source():
    with pytest.raises(ValidationError):
        Provenance(evidence_status="source_supported")


def test_source_supported_with_source_is_valid():
    p = Provenance(
        evidence_status="source_supported",
        sources=[SourceRef(title="Example title")],
    )
    assert p.verification == "unverified"


def test_source_checked_requires_locator():
    with pytest.raises(ValidationError):
        Provenance(
            evidence_status="source_supported",
            verification="source_checked",
            sources=[SourceRef(title="Example title")],
        )


def test_source_checked_with_locator_is_valid():
    p = Provenance(
        evidence_status="source_supported",
        verification="source_checked",
        sources=[SourceRef(title="Example title", locator="section 2")],
    )
    assert p.verification == "source_checked"


def test_unknown_field_is_rejected():
    with pytest.raises(ValidationError):
        Provenance(evidence_status="hypothesis", extra_field="x")


def test_invalid_status_is_rejected():
    with pytest.raises(ValidationError):
        Provenance(evidence_status="certain")


def test_source_title_must_not_be_empty():
    with pytest.raises(ValidationError):
        SourceRef(title="")