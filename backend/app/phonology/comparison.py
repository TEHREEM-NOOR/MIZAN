"""Computed feature comparison (M3.3).

Nothing is stored: the comparison is derived from the inventory records,
so it can never disagree with them.

Consonants and vowels have different feature schemas, so they are not
compared feature by feature. Such a request returns comparable=False.
"""

from app.phonology.feature_definitions import PHARYNGEALIZED, get_definition
from app.schemas.phonology_api import (
    ComparisonResponse,
    FeatureComparison,
    FeatureValueRef,
)
from app.schemas.sound import Consonant, Vowel

NOTICE = (
    "Computed from provisional, unverified records. A feature difference is "
    "not automatically a phonemic contrast."
)


def feature_values(sound: Consonant | Vowel) -> dict[str, str]:
    result: dict[str, str] = {}
    for name, value in sound.features.model_dump().items():
        result[name] = str(value).lower() if isinstance(value, bool) else str(value)
    return result


def _describe(feature: str, value: str) -> str | None:
    if feature == "pharyngealized":
        return PHARYNGEALIZED.description if value == "true" else None
    definition = get_definition(feature, value)
    return definition.description if definition else None


def compare_sounds(sounds: list[Consonant | Vowel]) -> ComparisonResponse:
    ids = [s.sound_id for s in sounds]
    kinds = [s.kind for s in sounds]
    unverified = sum(1 for s in sounds if s.provenance.verification == "unverified")

    if len(set(kinds)) != 1:
        return ComparisonResponse(
            sound_ids=ids,
            kinds=kinds,
            comparable=False,
            differing_count=0,
            unverified_count=unverified,
            notice=NOTICE,
            notes=[
                "Consonants and vowels use different feature schemas, so they "
                "are not compared feature by feature."
            ],
        )

    per_sound = [feature_values(s) for s in sounds]
    shared: list[FeatureComparison] = []
    differing: list[FeatureComparison] = []

    for feature in per_sound[0]:
        entry = FeatureComparison(
            feature=feature,
            values=[
                FeatureValueRef(
                    sound_id=s.sound_id,
                    value=values[feature],
                    description=_describe(feature, values[feature]),
                )
                for s, values in zip(sounds, per_sound)
            ],
        )
        if len({values[feature] for values in per_sound}) == 1:
            shared.append(entry)
        else:
            differing.append(entry)

    return ComparisonResponse(
        sound_ids=ids,
        kinds=kinds,
        comparable=True,
        shared=shared,
        differing=differing,
        differing_count=len(differing),
        unverified_count=unverified,
        notice=NOTICE,
        notes=[],
    )