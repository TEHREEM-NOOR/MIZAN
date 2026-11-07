import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.adapters.registry import get_model, list_models
from app.engines.registry import get_engine, list_engines
from app.main import app
from app.profiles.registry import get_profile
from app.schemas.registry import Capability, ModelEntry

client = TestClient(app, raise_server_exceptions=False)


def test_models_endpoint_lists_all_four_kinds():
    response = client.get("/api/v1/models")
    assert response.status_code == 200
    kinds = {m["kind"] for m in response.json()}
    assert kinds == {"native_rule_based", "camel_tools", "transformer", "llm"}


def test_every_model_is_planned_and_not_implemented():
    for model in list_models():
        assert model.status == "planned"
        assert model.status_reason
        for capability in model.capabilities:
            assert capability.status == "planned"


def test_every_engine_is_planned():
    for engine in list_engines():
        assert engine.status == "planned"
        for capability in engine.capabilities:
            assert capability.status == "planned"


def test_ids_are_unique():
    model_ids = [m.id for m in list_models()]
    engine_ids = [e.id for e in list_engines()]
    assert len(model_ids) == len(set(model_ids))
    assert len(engine_ids) == len(set(engine_ids))


def test_camel_tools_is_marked_external_and_native_is_not():
    assert get_model("camel-tools").external is True
    assert get_model("mizan-native").external is False


def test_model_profiles_exist_in_profile_registry():
    for model in list_models():
        for profile_id in model.profiles:
            assert get_profile(profile_id) is not None


def test_engines_endpoint():
    response = client.get("/api/v1/engines")
    assert response.status_code == 200
    ids = [e["id"] for e in response.json()]
    assert "root-pattern" in ids
    assert "inflection" in ids


def test_engine_capabilities_endpoint():
    response = client.get("/api/v1/engines/root-pattern/capabilities")
    assert response.status_code == 200
    names = [c["name"] for c in response.json()]
    assert "generation" in names


def test_engine_with_no_capabilities_returns_empty_list():
    assert get_engine("phonology").capabilities == []
    response = client.get("/api/v1/engines/phonology/capabilities")
    assert response.status_code == 200
    assert response.json() == []


def test_unknown_engine_returns_error_shape():
    response = client.get("/api/v1/engines/xyz/capabilities")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "http_error"


@pytest.mark.parametrize(
    "status", ["planned", "available", "unavailable", "disabled", "error"]
)
def test_all_five_statuses_are_valid(status):
    entry = ModelEntry(
        id="x",
        name="X",
        kind="other",
        description="d",
        status=status,
        external=True,
        capabilities=[Capability(name="analysis", status=status)],
    )
    assert entry.status == status


def test_unknown_status_is_rejected():
    with pytest.raises(ValidationError):
        ModelEntry(
            id="x", name="X", kind="other", description="d",
            status="working", external=False,
        )


def test_unavailable_external_model_is_reported_not_raised():
    # A model whose provider is down is just data with a reason.
    entry = ModelEntry(
        id="camel-test",
        name="CAMeL test",
        kind="camel_tools",
        description="d",
        status="unavailable",
        status_reason="Package not installed.",
        external=True,
    )
    assert entry.status == "unavailable"
    assert entry.status_reason