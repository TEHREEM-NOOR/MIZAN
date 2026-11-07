from app.schemas.registry import Capability, ModelEntry

_NOT_BUILT = "Not implemented yet. Registry entry only."

_MODELS: dict[str, ModelEntry] = {
    m.id: m
    for m in (
        ModelEntry(
            id="mizan-native",
            name="MIZAN native rule-based model",
            kind="native_rule_based",
            description="MIZAN's own rule-based analyzer, built on the native engines.",
            status="planned",
            status_reason=_NOT_BUILT,
            external=False,
            profiles=["msa"],
            capabilities=[
                Capability(name="analysis", status="planned"),
                Capability(name="generation", status="planned"),
            ],
        ),
        ModelEntry(
            id="camel-tools",
            name="CAMeL Tools",
            kind="camel_tools",
            description="External comparison partner. Not the foundation of MIZAN.",
            status="planned",
            status_reason=_NOT_BUILT,
            external=True,
            profiles=["msa"],
            capabilities=[
                Capability(name="analysis", status="planned"),
                Capability(name="feature_prediction", status="planned"),
            ],
        ),
        ModelEntry(
            id="transformer-placeholder",
            name="Transformer model (not yet selected)",
            kind="transformer",
            description="A transformer-based analyzer. No model has been chosen.",
            status="planned",
            status_reason="No specific model selected. Registry entry only.",
            external=True,
            capabilities=[Capability(name="analysis", status="planned")],
        ),
        ModelEntry(
            id="llm-placeholder",
            name="LLM provider (not yet selected)",
            kind="llm",
            description="An external LLM analyzer. No provider has been chosen.",
            status="planned",
            status_reason="No provider selected. Registry entry only.",
            external=True,
            capabilities=[
                Capability(name="analysis", status="planned"),
                Capability(name="explanation", status="planned"),
            ],
        ),
    )
}


def list_models() -> list[ModelEntry]:
    return list(_MODELS.values())


def get_model(model_id: str) -> ModelEntry | None:
    return _MODELS.get(model_id)