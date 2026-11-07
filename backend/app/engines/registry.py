from app.schemas.registry import Capability, EngineEntry

_NOT_BUILT = "Not implemented yet."

_ENGINES: dict[str, EngineEntry] = {
    e.id: e
    for e in (
        EngineEntry(
            id="root-pattern",
            name="Root-and-Pattern Engine",
            description="Roots, patterns, derivation and word generation.",
            status="planned",
            status_reason=_NOT_BUILT,
            capabilities=[
                Capability(name="generation", status="planned"),
                Capability(name="root_extraction", status="planned"),
                Capability(name="pattern_matching", status="planned"),
            ],
        ),
        EngineEntry(
            id="lexical",
            name="Lexical / Stem-Based Engine",
            description="Solid stems, compounds, borrowings and lexicalization.",
            status="planned",
            status_reason=_NOT_BUILT,
            capabilities=[Capability(name="analysis", status="planned")],
        ),
        EngineEntry(
            id="inflection",
            name="Inflection Engine",
            description="Nominal and verbal inflection and paradigms.",
            status="planned",
            status_reason=_NOT_BUILT,
            capabilities=[
                Capability(name="generation", status="planned"),
                Capability(name="feature_prediction", status="planned"),
            ],
        ),
        EngineEntry(
            id="morphophonology",
            name="Morphophonology Engine",
            description="Sound changes at morpheme boundaries.",
            status="planned",
            status_reason=_NOT_BUILT,
            capabilities=[Capability(name="generation", status="planned")],
        ),
        EngineEntry(
            id="phonology",
            name="Phonology Engine",
            description="Phonemes, features and contrasts.",
            status="planned",
            status_reason=_NOT_BUILT,
        ),
        EngineEntry(
            id="phonotactics",
            name="Phonotactics, Syllable and Stress Engine",
            description="Permitted sequences, syllable structure and stress.",
            status="planned",
            status_reason=_NOT_BUILT,
            capabilities=[Capability(name="segmentation", status="planned")],
        ),
    )
}


def list_engines() -> list[EngineEntry]:
    return list(_ENGINES.values())


def get_engine(engine_id: str) -> EngineEntry | None:
    return _ENGINES.get(engine_id)