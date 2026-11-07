"""The shared Arabic text processing pipeline (M2.5).

ArabicTextProcessor connects character inspection, orthographic
classification, tokenization and (optional) normalization.

Rules:
- Characters, orthography and tokens are computed from the ORIGINAL text,
  so all offsets refer to what the user typed.
- Normalization is a separate output. The default policy is "none".
- No morphological analysis is performed.
"""

from app.schemas.arabic import validate_arabic_text
from app.schemas.text_processing import (
    CharacterInfoOut,
    NormalizationOut,
    OrthographyOut,
    ProcessingMetadata,
    TextProcessResponse,
    TokenOut,
)
from app.text_processing.normalization.normalizer import normalize
from app.text_processing.normalization.policies import (
    DEFAULT_POLICY,
    NormalizationPolicy,
    check_allowed,
)
from app.text_processing.orthography import (
    classify_orthography_text,
    summarize_categories,
)
from app.text_processing.tokenizer import tokenize
from app.text_processing.unicode_inspector import inspect_text

PROCESSOR_VERSION = "m2.5"

PROFILE_NOTES = {
    "msa": (
        "MSA profile: shared Arabic text processing. MSA-specific linguistic "
        "resources (lexicon, patterns, rules) are not implemented."
    ),
    "quranic": (
        "Quranic profile: shared text processing with only Unicode-safe "
        "normalization policies. Quranic verse data, annotations and rules "
        "are not implemented."
    ),
}


class ArabicTextProcessor:
    def __init__(
        self,
        profile: str = "msa",
        normalization_policy: "str | NormalizationPolicy" = DEFAULT_POLICY,
    ) -> None:
        # Raises for an unknown profile/policy or a policy the profile rejects.
        self.policy = check_allowed(normalization_policy, profile)
        self.profile = profile

    def validate(self, text: str) -> str:
        """Apply the M1 input validation. Returns the text unchanged."""
        return validate_arabic_text(text)

    def inspect_characters(self, text: str) -> list[CharacterInfoOut]:
        return [
            CharacterInfoOut(
                position=c.position,
                character=c.character,
                code_point=c.code_point,
                unicode_name=c.unicode_name,
                unicode_category=c.unicode_category,
                combining_class=c.combining_class,
                character_type=c.character_type.value,
                is_arabic_letter=c.is_arabic_letter,
                is_combining_mark=c.is_combining_mark,
                is_arabic_script=c.is_arabic_script,
                diacritic_name=c.diacritic_name,
            )
            for c in inspect_text(text)
        ]

    def classify_orthography(self, text: str) -> list[OrthographyOut]:
        return [
            OrthographyOut(
                position=i.position,
                character=i.character,
                category=i.category.value,
                family=i.family.value,
                is_letter=i.is_letter,
                is_ordinary_diacritic=i.is_ordinary_diacritic,
                is_quranic_specific=i.is_quranic_specific,
                is_arabic_punctuation=i.is_arabic_punctuation,
            )
            for i in classify_orthography_text(text)
        ]

    def tokenize(self, text: str) -> list[TokenOut]:
        return [
            TokenOut(
                index=t.index,
                text=t.text,
                start=t.start,
                end=t.end,
                token_type=t.token_type.value,
            )
            for t in tokenize(text)
        ]

    def apply_normalization(self, text: str) -> NormalizationOut:
        r = normalize(text, self.policy, self.profile)
        return NormalizationOut(
            policy=r.policy.value,
            profile=r.profile,
            original_text=r.original_text,
            normalized_text=r.normalized_text,
            changed=r.changed,
            length_before=r.length_before,
            length_after=r.length_after,
            warnings=list(r.warnings),
        )

    def process(self, text: str) -> TextProcessResponse:
        """Run the whole pipeline and produce the result."""
        text = self.validate(text)
        characters = self.inspect_characters(text)
        orthography = self.classify_orthography(text)
        tokens = self.tokenize(text)
        normalization = self.apply_normalization(text)

        warnings: list[str] = []
        if self.profile == "msa" and any(o.is_quranic_specific for o in orthography):
            warnings.append(
                "The text contains Quranic-specific marks. They are classified "
                "separately, but the MSA profile has no Quranic rules."
            )
        warnings.extend(normalization.warnings)

        metadata = ProcessingMetadata(
            processor_version=PROCESSOR_VERSION,
            profile=self.profile,
            profile_note=PROFILE_NOTES[self.profile],
            offsets_unit="unicode_code_points",
            character_count=len(characters),
            token_count=len(tokens),
            normalization_applied=self.policy is not NormalizationPolicy.NONE,
            morphological_analysis_performed=False,
        )
        return TextProcessResponse(
            original_text=text,
            profile=self.profile,
            normalization_policy=self.policy.value,
            normalized_text=normalization.normalized_text,
            characters=characters,
            orthography=orthography,
            orthography_summary=summarize_categories(text),
            tokens=tokens,
            normalization=normalization,
            warnings=warnings,
            metadata=metadata,
        )