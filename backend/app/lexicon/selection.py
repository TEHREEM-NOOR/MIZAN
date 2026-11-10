"""M6 Stem Selection Service.

Selects the appropriate stem from a LexicalEntry or triggers justified
morphophonological stem operations based on grammatical features.
"""

from app.lexicon.apophony import compute_form_1_imperfective_stem
from app.lexicon.errors import StemSelectionError
from app.lexicon.hollow import (
    compute_hollow_stem_form,
    determine_hollow_stem_variety,
    resolve_hollow_role,
)
from app.schemas.lexicon import LexicalEntry, StemRole, StoredStem
from app.schemas.lexicon_engine import StemOperationRecord, StemSelectionRequest
from app.schemas.provenance import Provenance, SourceRef


def select_stem(
    entry: LexicalEntry,
    request: StemSelectionRequest,
) -> tuple[StoredStem, StemOperationRecord]:
    """Select or compute the stem for a lexical entry given the request parameters.

    Returns:
        tuple of (selected_stem, operation_record).
    """
    # 1. Explicit target role requested
    if request.target_role is not None:
        return _select_by_explicit_role(entry, request, request.target_role)

    # 2. Verbal selection
    if entry.pos == "verb":
        return _select_verbal_stem(entry, request)

    # 3. Nominal selection (nouns, proper nouns, deverbals, adjectives)
    if entry.pos in ("noun", "proper_noun", "deverbal", "adjective"):
        return _select_nominal_stem(entry, request)

    # 4. Fallback default to first base stem
    base_stems = [s for s in entry.stems if s.stem_role == "base_nominal"]
    if base_stems:
        stem = base_stems[0]
        rec = StemOperationRecord(
            operation_type="default_base_selection",
            is_stored=(stem.stem_status == "stored_stem"),
            source_stem_form=stem.form,
            output_stem_form=stem.form,
            applied_rule="Default base nominal stem selection",
            allomorph_alternatives=[s.form for s in entry.stems if s.stem_id != stem.stem_id],
        )
        return stem, rec

    if not entry.stems:
        raise StemSelectionError(
            f"Lexical entry '{entry.entry_id}' contains no stems to select.",
            code="NO_STEMS_AVAILABLE",
        )

    # Select the first available stem
    stem = entry.stems[0]
    rec = StemOperationRecord(
        operation_type="default_base_selection",
        is_stored=(stem.stem_status == "stored_stem"),
        source_stem_form=stem.form,
        output_stem_form=stem.form,
        applied_rule="First available stem fallback",
    )
    return stem, rec


def _select_by_explicit_role(
    entry: LexicalEntry,
    request: StemSelectionRequest,
    target_role: StemRole,
) -> tuple[StoredStem, StemOperationRecord]:
    """Select a stem matching an explicit StemRole."""
    matching = [s for s in entry.stems if s.stem_role == target_role]

    if not matching:
        # Check if we can compute a hollow variant on the fly
        if (
            request.allow_computed_variant
            and entry.specifiers.verbal
            and entry.specifiers.verbal.hollow_class is not None
            and entry.root_letters
            and target_role.startswith("hollow_")
        ):
            return _compute_hollow_variant(entry, request, target_role)

        # Check if we can compute a Form I apophonic imperfective variant
        if (
            request.allow_computed_variant
            and entry.pos == "verb"
            and target_role == "verbal_imperf_act"
            and entry.specifiers.verbal
            and entry.specifiers.verbal.form_1_vowel
            and entry.root_letters
        ):
            return _compute_apophonic_variant(entry, request)

        raise StemSelectionError(
            f"No stem with role '{target_role}' found in entry '{entry.entry_id}'.",
            code="ROLE_NOT_FOUND",
        )

    # If multiple match (e.g. broken plurals), respect preference rank
    if len(matching) > 1:
        if request.preference_rank is not None:
            rank_matches = [s for s in matching if s.preference_rank == request.preference_rank]
            if rank_matches:
                selected = rank_matches[0]
            else:
                selected = matching[0]
        else:
            # Sort by rank (rank 1 first, None last)
            sorted_stems = sorted(
                matching,
                key=lambda s: s.preference_rank if s.preference_rank is not None else 99,
            )
            selected = sorted_stems[0]
    else:
        selected = matching[0]

    allomorphs = [s.form for s in matching if s.stem_id != selected.stem_id]
    rec = StemOperationRecord(
        operation_type="stored_stem_retrieval",
        is_stored=(selected.stem_status == "stored_stem"),
        source_stem_form=selected.form,
        output_stem_form=selected.form,
        applied_rule=f"Explicit role selection: {target_role}",
        allomorph_alternatives=allomorphs,
    )
    return selected, rec


def _select_nominal_stem(
    entry: LexicalEntry,
    request: StemSelectionRequest,
) -> tuple[StoredStem, StemOperationRecord]:
    """Select nominal stem according to number and broken plural preferences."""
    is_plural = request.number == "plural"
    has_bp = (
        entry.specifiers.nominal is not None
        and entry.specifiers.nominal.has_broken_plural
    )

    if is_plural and has_bp and request.prefer_broken_plural:
        bp_stems = [s for s in entry.stems if s.stem_role == "broken_plural"]
        if not bp_stems:
            raise StemSelectionError(
                f"Entry '{entry.entry_id}' specifies has_broken_plural=True but has no broken_plural stem.",
                code="MISSING_BROKEN_PLURAL_STEM",
            )
        if request.preference_rank is not None:
            rank_stems = [s for s in bp_stems if s.preference_rank == request.preference_rank]
            selected = rank_stems[0] if rank_stems else bp_stems[0]
        else:
            sorted_bp = sorted(
                bp_stems,
                key=lambda s: s.preference_rank if s.preference_rank is not None else 99,
            )
            selected = sorted_bp[0]

        allomorphs = [s.form for s in bp_stems if s.stem_id != selected.stem_id]
        rec = StemOperationRecord(
            operation_type="broken_plural_selection",
            is_stored=True,
            source_stem_form=entry.lemma,
            output_stem_form=selected.form,
            applied_rule="Broken plural allostem selection (BPSTEM)",
            allomorph_alternatives=allomorphs,
            citation="Cavalli-Sforza & Soudi (2007, pp. 103, 107-108)",
        )
        return selected, rec

    # Default to base nominal stem
    base_stems = [s for s in entry.stems if s.stem_role == "base_nominal"]
    if not base_stems:
        # Fallback to any stem if base_nominal not specifically flagged
        if entry.stems:
            base_stems = [entry.stems[0]]
        else:
            raise StemSelectionError(
                f"No base nominal stem found for entry '{entry.entry_id}'.",
                code="NO_BASE_NOMINAL_STEM",
            )

    selected = base_stems[0]
    rec = StemOperationRecord(
        operation_type="default_base_selection",
        is_stored=True,
        source_stem_form=selected.form,
        output_stem_form=selected.form,
        applied_rule="Base nominal stem selection (singular/dual/sound plural base)",
        allomorph_alternatives=[s.form for s in entry.stems if s.stem_id != selected.stem_id],
    )
    return selected, rec


def _select_verbal_stem(
    entry: LexicalEntry,
    request: StemSelectionRequest,
) -> tuple[StoredStem, StemOperationRecord]:
    """Select verbal stem according to aspect, voice, and person-number syncretism."""
    aspect = request.aspect or "perfective"
    voice = request.voice or "active"

    # Check if entry is a hollow verb
    is_hollow = (
        entry.specifiers.verbal is not None
        and entry.specifiers.verbal.hollow_class is not None
    )

    if is_hollow:
        h_class = entry.specifiers.verbal.hollow_class  # type: ignore
        tense = "perfective" if aspect == "perfective" else "imperfective"
        variety = determine_hollow_stem_variety(
            tense=tense,
            person=request.person,
            number=request.number,
            gender=request.gender,
        )
        target_role = resolve_hollow_role(tense, variety)

        # Look for pre-stored stem
        matching = [s for s in entry.stems if s.stem_role == target_role]
        if matching:
            selected = matching[0]
            rec = StemOperationRecord(
                operation_type="hollow_verb_stem_selection",
                is_stored=True,
                source_stem_form=entry.lemma,
                output_stem_form=selected.form,
                applied_rule=f"Hollow verb Class {h_class} syncretism -> {variety} stem ({target_role})",
                allomorph_alternatives=[s.form for s in entry.stems if s.stem_id != selected.stem_id],
                citation="Cavalli-Sforza & Soudi (2007, pp. 92-94, Table 6.1)",
            )
            return selected, rec

        # If not pre-stored and computed variants allowed:
        if request.allow_computed_variant and entry.root_letters:
            return _compute_hollow_variant(entry, request, target_role)

        raise StemSelectionError(
            f"Hollow stem '{target_role}' not pre-stored and cannot be computed.",
            code="HOLLOW_STEM_UNAVAILABLE",
        )

    # Strong verb stem selection
    role_map = {
        ("perfective", "active"): "verbal_perf_act",
        ("imperfective", "active"): "verbal_imperf_act",
        ("imperative", "active"): "verbal_imper_act",
        ("perfective", "passive"): "verbal_perf_pass",
        ("imperfective", "passive"): "verbal_imperf_pass",
    }
    target_role = role_map.get((aspect, voice), "verbal_perf_act")

    matching = [s for s in entry.stems if s.stem_role == target_role]
    if matching:
        selected = matching[0]
        rec = StemOperationRecord(
            operation_type="stored_stem_retrieval",
            is_stored=True,
            source_stem_form=selected.form,
            output_stem_form=selected.form,
            applied_rule=f"Verbal principal stem selection: {aspect} {voice}",
            citation="Cavalli-Sforza & Soudi (2007, p. 91)",
        )
        return selected, rec

    # If imperfective active is missing, try computing via Form I apophony
    if (
        request.allow_computed_variant
        and aspect == "imperfective"
        and voice == "active"
        and entry.specifiers.verbal
        and entry.specifiers.verbal.form_1_vowel
        and entry.root_letters
    ):
        return _compute_apophonic_variant(entry, request)

    # Fallback to any verbal stem if specific voice/aspect is not stored
    verbal_stems = [s for s in entry.stems if s.stem_role.startswith("verbal_")]
    if verbal_stems:
        selected = verbal_stems[0]
        rec = StemOperationRecord(
            operation_type="stored_stem_retrieval",
            is_stored=True,
            source_stem_form=selected.form,
            output_stem_form=selected.form,
            applied_rule=f"Fallback verbal stem ({selected.stem_role})",
        )
        return selected, rec

    raise StemSelectionError(
        f"No suitable verbal stem found for aspect='{aspect}', voice='{voice}' in entry '{entry.entry_id}'.",
        code="VERBAL_STEM_NOT_FOUND",
    )


def _compute_hollow_variant(
    entry: LexicalEntry,
    request: StemSelectionRequest,
    target_role: StemRole,
) -> tuple[StoredStem, StemOperationRecord]:
    """Compute a hollow verb stem variant dynamically."""
    h_class = entry.specifiers.verbal.hollow_class  # type: ignore
    tense: HollowTense = "perfective" if "perf" in target_role else "imperfective"
    variety: HollowStemVariety = "short" if "short" in target_role else "long"

    vocalized, unvocalized = compute_hollow_stem_form(
        radicals=entry.root_letters,  # type: ignore
        hollow_class=h_class,
        tense=tense,
        variety=variety,
    )
    computed_stem = StoredStem(
        stem_id=f"{entry.entry_id}_computed_{target_role}",
        form=vocalized,
        unvocalized_form=unvocalized,
        stem_role=target_role,
        stem_status="computed_variant",
        morphophonemic_class=f"hollow_class_{h_class}",
        provenance=Provenance(
            evidence_status="source_supported",
            verification="source_checked",
            sources=[
                SourceRef(
                    title="Arabic Computational Morphology: A Trade-off Between Multiple Operations and Multiple Stems",
                    author="Cavalli-Sforza & Soudi",
                    year=2007,
                    locator="p. 92, Hollow Verb Classes",
                )
            ],
            notes="Computed morphophonological variant.",
        ),
    )
    rec = StemOperationRecord(
        operation_type="hollow_verb_computed_variant",
        is_stored=False,
        source_stem_form=entry.lemma,
        output_stem_form=vocalized,
        applied_rule=f"Computed hollow Class {h_class} {variety} stem ({target_role})",
        citation="Cavalli-Sforza & Soudi (2007, p. 92)",
    )
    return computed_stem, rec


def _compute_apophonic_variant(
    entry: LexicalEntry,
    request: StemSelectionRequest,
) -> tuple[StoredStem, StemOperationRecord]:
    """Compute a Form I imperfective active stem dynamically using stored form_1_vowel."""
    vowel = entry.specifiers.verbal.form_1_vowel  # type: ignore
    vocalized, unvocalized = compute_form_1_imperfective_stem(
        radicals=entry.root_letters,  # type: ignore
        vowel=vowel,
    )
    computed_stem = StoredStem(
        stem_id=f"{entry.entry_id}_computed_imperf_act",
        form=vocalized,
        unvocalized_form=unvocalized,
        stem_role="verbal_imperf_act",
        stem_status="computed_variant",
        morphophonemic_class="sound_apophonic",
        provenance=Provenance(
            evidence_status="source_supported",
            verification="source_checked",
            sources=[
                SourceRef(
                    title="Arabic Computational Morphology: A Trade-off Between Multiple Operations and Multiple Stems",
                    author="Cavalli-Sforza & Soudi",
                    year=2007,
                    locator="pp. 94-95, Table 6.2",
                )
            ],
            notes=f"Computed imperfective active stem using lexical vowel '{vowel}'.",
        ),
    )
    rec = StemOperationRecord(
        operation_type="form_1_apophonic_generation",
        is_stored=False,
        source_stem_form=entry.lemma,
        output_stem_form=vocalized,
        applied_rule=f"Form I imperfective CCvC stem using stored V2='{vowel}'",
        citation="Cavalli-Sforza & Soudi (2007, pp. 94-95, Table 6.2)",
    )
    return computed_stem, rec
