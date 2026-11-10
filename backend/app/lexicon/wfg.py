"""M6 Word-Formatives Grammar (WFG) Rule Evaluator.

Grounded in:
Dichy & Farghaly (2007), Chapter 7: 'Grammar-Lexis Relations in the
Computational Morphology of Arabic', pp. 126-135.

Evaluates the three WFG contextual operators:
- =>  'entails' (détermine)
- /=> 'excludes' (exclut)
- **  'compatible_with' (admet)
"""

from app.lexicon.errors import WFGEvaluationError
from app.lexicon.reference.data import INITIAL_WFG_RULES
from app.schemas.lexicon import LexicalEntry, StoredStem, WFGRuleRecord
from app.schemas.lexicon_engine import StemSelectionRequest, WFGEvaluationResult

PREPOSITION_PROCLITICS = {"bi", "li", "ka", "\u0628", "\u0644", "\u0643"}
DIRECT_OBJECT_ENCLITICS = {
    "hu", "ha", "huma", "hum", "hunna", "ka", "ki", "kuma", "kum", "kunna", "ni", "na",
    "\u0647", "\u0647\u0627", "\u0647\u0645\u0627", "\u0647\u0645", "\u0647\u0646",
    "\u0643", "\u0643\u0645\u0627", "\u0643\u0645", "\u0646\u064a", "\u0646\u0627",
}


class WFGEvaluator:
    """Evaluates declarative Word-Formatives Grammar rules against entries and contexts."""

    def __init__(self, rules: list[WFGRuleRecord] | None = None) -> None:
        self.rules = rules if rules is not None else INITIAL_WFG_RULES

    def evaluate_all(
        self,
        entry: LexicalEntry,
        selected_stem: StoredStem,
        request: StemSelectionRequest,
    ) -> list[WFGEvaluationResult]:
        """Evaluate all registered WFG rules for a given entry, stem, and request context."""
        results: list[WFGEvaluationResult] = []
        for rule in self.rules:
            result = self.evaluate_rule(rule, entry, selected_stem, request)
            results.append(result)
            if request.strict_wfg and result.status == "violated":
                raise WFGEvaluationError(
                    result.rationale,
                    rule_id=rule.rule_id,
                )
        return results

    def evaluate_rule(
        self,
        rule: WFGRuleRecord,
        entry: LexicalEntry,
        selected_stem: StoredStem,
        request: StemSelectionRequest,
    ) -> WFGEvaluationResult:
        """Evaluate a specific WFG rule."""
        rule_id = rule.rule_id

        if rule_id == "wfg_prep_entails_noun":
            has_prep = any(p in PREPOSITION_PROCLITICS for p in request.proclitics)
            if not has_prep:
                return WFGEvaluationResult(
                    rule_id=rule_id,
                    operator=rule.operator,
                    is_applicable=False,
                    status="not_applicable",
                    rationale="No preposition proclitic requested in context.",
                    citation="Dichy & Farghaly (2007, p. 131)",
                )
            # Preposition entails nominal nucleus
            is_nominal = entry.pos in ("noun", "proper_noun", "deverbal", "adjective")
            if is_nominal:
                return WFGEvaluationResult(
                    rule_id=rule_id,
                    operator=rule.operator,
                    is_applicable=True,
                    status="satisfied",
                    rationale=f"Preposition proclitic correctly entails nominal nucleus (pos='{entry.pos}').",
                    citation="Dichy & Farghaly (2007, p. 131)",
                )
            else:
                return WFGEvaluationResult(
                    rule_id=rule_id,
                    operator=rule.operator,
                    is_applicable=True,
                    status="violated",
                    rationale=f"Preposition proclitic cannot attach to verbal nucleus (pos='{entry.pos}').",
                    citation="Dichy & Farghaly (2007, p. 131)",
                )

        elif rule_id == "wfg_prep_entails_genitive_case":
            has_prep = any(p in PREPOSITION_PROCLITICS for p in request.proclitics)
            if not has_prep:
                return WFGEvaluationResult(
                    rule_id=rule_id,
                    operator=rule.operator,
                    is_applicable=False,
                    status="not_applicable",
                    rationale="No preposition proclitic requested in context.",
                    citation="Dichy & Farghaly (2007, p. 131)",
                )
            return WFGEvaluationResult(
                rule_id=rule_id,
                operator=rule.operator,
                is_applicable=True,
                status="satisfied",
                rationale="Preposition proclitic entails downstream genitive case suffixation.",
                citation="Dichy & Farghaly (2007, p. 131)",
            )

        elif rule_id == "wfg_diptote_case_endings":
            is_diptote = (
                entry.specifiers.nominal is not None
                and entry.specifiers.nominal.declension == "diptote"
            )
            if not is_diptote:
                return WFGEvaluationResult(
                    rule_id=rule_id,
                    operator=rule.operator,
                    is_applicable=False,
                    status="not_applicable",
                    rationale="Lexical entry is not a diptote.",
                    citation="Dichy & Farghaly (2007, p. 132)",
                )
            return WFGEvaluationResult(
                rule_id=rule_id,
                operator=rule.operator,
                is_applicable=True,
                status="satisfied",
                rationale="Diptote stem restricts case endings to {u, a, i} and strictly excludes nunation.",
                citation="Dichy & Farghaly (2007, p. 132)",
            )

        elif rule_id == "wfg_broken_plural_excludes_sound_masc":
            is_bp_stem = selected_stem.stem_role == "broken_plural"
            if not is_bp_stem:
                return WFGEvaluationResult(
                    rule_id=rule_id,
                    operator=rule.operator,
                    is_applicable=False,
                    status="not_applicable",
                    rationale="Selected stem is not a broken plural stem.",
                    citation="Dichy & Farghaly (2007, p. 132)",
                )
            return WFGEvaluationResult(
                rule_id=rule_id,
                operator=rule.operator,
                is_applicable=True,
                status="satisfied",
                rationale="Broken plural stem selection excludes sound masculine plural suffixation (-uwna / -iyna).",
                citation="Dichy & Farghaly (2007, p. 132)",
            )

        elif rule_id == "wfg_intransitive_excludes_object_enclitic":
            is_intransitive = (
                entry.specifiers.verbal is not None
                and entry.specifiers.verbal.transitivity == "intransitive"
            )
            if not is_intransitive:
                return WFGEvaluationResult(
                    rule_id=rule_id,
                    operator=rule.operator,
                    is_applicable=False,
                    status="not_applicable",
                    rationale="Verb is not intransitive.",
                    citation="Dichy & Farghaly (2007, p. 132)",
                )
            has_obj_enclitic = any(e in DIRECT_OBJECT_ENCLITICS for e in request.enclitics)
            if has_obj_enclitic:
                return WFGEvaluationResult(
                    rule_id=rule_id,
                    operator=rule.operator,
                    is_applicable=True,
                    status="violated",
                    rationale="Intransitive verb excludes complement direct object enclitics.",
                    citation="Dichy & Farghaly (2007, p. 132)",
                )
            return WFGEvaluationResult(
                rule_id=rule_id,
                operator=rule.operator,
                is_applicable=True,
                status="satisfied",
                rationale="Intransitive verb excludes complement direct object enclitics (none requested).",
                citation="Dichy & Farghaly (2007, p. 132)",
            )

        # Fallback for unrecognized/generic rules
        return WFGEvaluationResult(
            rule_id=rule_id,
            operator=rule.operator,
            is_applicable=False,
            status="not_applicable",
            rationale=f"Rule '{rule_id}' has no custom evaluation handler.",
            citation=rule.provenance.sources[0].locator if rule.provenance.sources else None,
        )
