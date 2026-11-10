"""M6 Stem-Based Morphology Engine.

Orchestrates lexical entry retrieval, stem selection, morphophonological
operations, Word-Formatives Grammar evaluation, and StemPackage construction.
"""

from app.lexicon.lookup import LexicalRepository
from app.lexicon.selection import select_stem
from app.lexicon.wfg import WFGEvaluator
from app.schemas.lexicon import StemPackage
from app.schemas.lexicon_engine import EngineStemResult, StemSelectionRequest


class StemEngine:
    """The central M6 morphology engine for stem selection and grammar-lexis evaluation."""

    def __init__(
        self,
        repository: LexicalRepository | None = None,
        wfg_evaluator: WFGEvaluator | None = None,
    ) -> None:
        self.repository = repository if repository is not None else LexicalRepository()
        self.wfg_evaluator = wfg_evaluator if wfg_evaluator is not None else WFGEvaluator()

    def resolve_stem(self, request: StemSelectionRequest) -> EngineStemResult:
        """Resolve a stem selection request and produce a validated StemPackage.

        Raises:
            LexicalEntryNotFoundError: if entry_id is not registered.
            StemSelectionError: if no stem can be matched or derived.
            WFGEvaluationError: if strict_wfg=True and a rule is violated.
        """
        # 1. Retrieve entry
        entry = self.repository.get_entry(request.entry_id)

        # 2. Select or compute stem
        selected_stem, op_rec = select_stem(entry, request)

        # 3. Evaluate Word-Formatives Grammar rules
        wfg_results = self.wfg_evaluator.evaluate_all(entry, selected_stem, request)

        issues: list[str] = []
        for r in wfg_results:
            if r.status == "violated":
                issues.append(f"WFG rule '{r.rule_id}' violated: {r.rationale}")

        # 4. Construct StemPackage for M7
        declension = entry.specifiers.nominal.declension if entry.specifiers.nominal else None
        plural_strat = entry.specifiers.nominal.plural_strategy if entry.specifiers.nominal else None
        transitivity = entry.specifiers.verbal.transitivity if entry.specifiers.verbal else None
        admits_passive = entry.specifiers.verbal.admits_passive if entry.specifiers.verbal else True

        # Admits sound plural logic
        admits_sound = True
        if entry.specifiers.nominal:
            if selected_stem.stem_role == "broken_plural" or not entry.specifiers.nominal.admits_sound_plural:
                admits_sound = False

        # Admits enclitics and forbidden classes logic
        admits_enclitics = True
        forbidden_enclitics: list[str] = []
        if transitivity == "intransitive":
            admits_enclitics = False
            forbidden_enclitics.append("direct_object")

        # Required proclitic (e.g. lexicalized article in compounds like al-Kuwayt)
        required_proclitic: str | None = None
        if (
            entry.entry_type == "morphological_compound"
            and entry.compound_info
            and entry.compound_info.frozen_extension_type == "lexicalized_article"
        ):
            required_proclitic = entry.compound_info.frozen_morpheme

        package = StemPackage(
            entry_id=entry.entry_id,
            lemma=entry.lemma,
            selected_stem=selected_stem.form,
            stem_role=selected_stem.stem_role,
            pos=entry.pos,
            declension=declension,
            plural_strategy=plural_strat,
            transitivity=transitivity,
            admits_passive=admits_passive,
            admits_sound_plural=admits_sound,
            admits_enclitics=admits_enclitics,
            forbidden_enclitic_classes=forbidden_enclitics,
            required_proclitic=required_proclitic,
        )

        return EngineStemResult(
            success=(len(issues) == 0),
            package=package,
            selected_stem=selected_stem,
            operation_record=op_rec,
            wfg_results=wfg_results,
            issues=issues,
        )
