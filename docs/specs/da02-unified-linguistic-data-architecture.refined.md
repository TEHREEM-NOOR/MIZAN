# MIZAN DA02 — Unified Linguistic Data Architecture
Project: MIZAN (ميزان) — Arabic Linguistics & Computational Morphology Workbench
Task: DA02 — Unified Linguistic Data Skeleton Design
Status: Architecture draft
Scope: Conceptual data architecture and documentation only
Implementation status: No implementation authorized
Primary objective: Establish a unified, extensible linguistic data architecture for all eleven MIZAN modules.
________________________________________
## 1. Executive Summary
### 1.1 Purpose
MIZAN is intended to support Arabic linguistic research, computational morphology, phonological analysis, lexical knowledge, inflection, language processing, syntactic analysis, and Quranic Arabic exploration.
These modules require different kinds of linguistic data. However, they also need to share certain information:
•	Linguistic identity and language variety.
•	Sources and bibliographic references.
•	Evidence and provenance.
•	Verification and review history.
•	Stable identifiers.
•	Version information.
•	Relationships between linguistic records.
•	Text and orthographic information.
If every module independently defines these concepts, MIZAN risks duplication, inconsistent metadata, disconnected records, and difficult maintenance.
Conversely, forcing every linguistic concept into one generic entity would erase important distinctions between phonological, morphological, lexical, syntactic, and textual data.
The proposed architecture therefore follows a Shared Core + Domain Extensions model.
### 1.2 Main architectural recommendation
The architecture has four conceptual layers:
Layer	Responsibility
Shared linguistic foundation	Identity, profiles, varieties, sources, provenance, evidence, verification and versioning
Module-owned linguistic domains	Phonology, syllables, roots, patterns, lexical entries, inflection, syntax and Quranic structures
Computational services	Analysis, generation, validation, transformation, model prediction and evaluation
Integration and presentation	Cross-module references, integrated results, APIs and frontend representations
### 1.3 Important distinction
The architecture distinguishes three kinds of information:
1.	Linguistic knowledge: What a linguistic record claims or represents.
2.	Evidence and review: Why the claim is supported and whether it has been checked.
3.	Computational activity: What a system calculated, predicted, generated or evaluated.
These categories must remain separate.
A model prediction must not automatically become an authoritative linguistic record. An engine-generated form must not automatically become an attested form. A source citation must not automatically imply teacher approval.
### 1.4 Design principles
1.	Shared concepts should be defined once.
2.	Linguistic domains should retain ownership of their specialized entities.
3.	Cross-module relationships should use stable identifiers.
4.	Original source text must be preserved.
5.	Normalization must be explicit and traceable.
6.	Linguistic variety must be represented explicitly.
7.	Provenance, evidence, verification and implementation must remain independent.
8.	Reference inventories must remain distinguishable from executable engine catalogues.
9.	Computational outputs must remain distinguishable from authoritative linguistic records.
10.	Quranic text and orthography must not be silently converted into MSA representations.
11.	Schema version, dataset version and engine version must not be confused.
12.	Conceptual entities must not automatically be interpreted as database tables.
________________________________________
## 2. Repository Evidence and Current Architecture
### 2.1 Confirmed architectural foundations
The repository inspection identified the following existing structures.
Area	Existing evidence	Status
Shared validation	backend/app/schemas/base.py — StrictModel	Existing
Provenance	backend/app/schemas/provenance.py — SourceRef, Provenance	Existing
Profiles	backend/app/schemas/profile.py — ProfileDefinition, ProfileRef, ProfileId	Existing
Arabic text validation	backend/app/schemas/arabic.py	Existing
Text processing	backend/app/schemas/text_processing.py	Existing
Knowledge base	backend/app/schemas/knowledge.py — Concept	Existing
Phonology	backend/app/schemas/sound.py, phonology.py	Existing
Allophones	backend/app/schemas/allophone.py	Existing
Contrasts	backend/app/schemas/contrast.py	Existing
Phonotactics	backend/app/schemas/phonotactics.py	Existing
Syllables	backend/app/schemas/syllable.py	Existing
Root-pattern morphology	backend/app/schemas/root_pattern.py	Existing
M5 reference inventory	backend/app/schemas/root_pattern_reference.py	Existing
M5 measure inventory	backend/app/schemas/root_pattern_inventory.py	Existing
Lexical morphology	backend/app/schemas/lexicon.py	Existing
Lexical engine contracts	backend/app/schemas/lexicon_engine.py	Existing
Generic model analysis	backend/app/schemas/morphology.py	Existing
Database foundation	backend/app/db/models.py	Existing
Initial migration	backend/migrations/versions/8c5424d5fdbb_initial_foundational_tables.py	Existing
### 2.2 Current persistence boundary
The inspected SQLAlchemy models and initial migration confirm three application tables:
•	linguistic_profiles
•	models
•	engine_capabilities
There is also the Alembic version table used by migration tracking.
The inspected migration does not define persistence tables for:
•	Concepts.
•	Sources and evidence.
•	Texts and tokens.
•	Sounds and phonological records.
•	Syllables and phonotactic rules.
•	Roots and patterns.
•	Lexical entries and stored stems.
•	Inflectional paradigms.
•	Integrated analysis results.
•	Syntax.
•	Quranic documents and annotations.
This is a statement about the inspected database model and migration history, not a claim that these concepts do not exist in application schemas or Python reference data.
Architectural consequence: DA02 must not assume that an existing Pydantic schema is already a persisted database entity.
### 2.3 Existing implementation evidence
The inspected progress documentation and implementation files establish active work in M2–M6.
Development area	Confirmed state
Text processing	Implemented
Phonetics and phonology	Implemented; source verification pending
Phonotactics and syllable/stress	Implemented; linguistic verification pending
Root-pattern morphology	Implemented; linguistic verification pending
Lexical/stem-based morphology	Implemented; teacher verification pending
Inflection engine	Not started
Dedicated Quranic data structures	Not identified in inspected backend
Dedicated syntax structures	Not identified in inspected backend
The README and some profile descriptions contain older status statements that conflict with the newer implementation evidence. The progress tracker and actual implementation documentation should be used as the stronger evidence for current domain capabilities.
### 2.4 Module numbering clarification
MIZAN's product-level module numbering must be distinguished from development milestone numbering.
The product-level eleven-module architecture is:
1.	Linguistic Knowledge Base and Glossary.
2.	Phonetics and Phonology Lab.
3.	Phonotactics, Syllable and Stress Lab.
4.	Morphological Foundations Lab.
5.	Root-and-Pattern Engine.
6.	Lexical/Stem-Based Morphology Lab.
7.	Inflectional Morphology Engine.
8.	Computational Model Lab.
9.	Arabic Word Analyzer and Generator.
10.	Syntax and Parse Tree Lab.
11.	Quranic Arabic Explorer.
Some backend documentation uses development milestone labels such as M2 for text processing and M3 for phonology. These are not necessarily identical to the product module numbers.
Recommendation: Maintain a clear distinction between product module identity and engineering milestone identity in future documentation.
________________________________________
## 3. Proposed Shared Linguistic Core

This section defines the conceptual shared foundation. The entities and relationships below do not imply that each concept must become a separate PostgreSQL table.

### 3.1 Language

Status: Proposed.

Purpose: Represent a natural language independently of its varieties and computational configurations.

Conceptual attributes:
- language_id
- name
- native_name
- language_family
- description

Relationships:
- One Language may have multiple LanguageVarieties.
- Each LanguageVariety belongs to one Language.

Arabic is the principal language in the current MIZAN scope.

### 3.2 LanguageVariety

Status: Proposed.

Purpose: Represent a linguistically defined variety.

Possible examples:
- Modern Standard Arabic.
- Classical Arabic.
- Individual Arabic dialects.
- Historical or archaic varieties.

Potential attributes:
- variety_id
- language_id
- name
- arabic_name
- variety_type
- historical_period
- description
- scope_notes

A variety is not a normalization setting, application profile, text corpus, or orthographic system.

Quranic textual identity is not to be forced into this ordinary variety hierarchy. M11 must separately represent Quranic textual and orthographic scope. Shared linguistic concepts may be referenced where justified.

### 3.3 LinguisticProfile

Status: Existing application structure; conceptual expansion proposed.

Existing repository evidence:
- ProfileId
- ProfileRef
- ProfileDefinition
- LinguisticProfile SQLAlchemy model
- MSA and Quranic profile definitions

Purpose: Represent application-facing configuration, processing resources, limitations and supported linguistic scope.

Potential conceptual attributes:
- profile_id
- primary_variety_id
- name
- version
- status
- default_normalization_policy
- resources
- limitations

Profile scope must distinguish:
- One primary variety: the profile's principal linguistic configuration.
- Zero or more additionally supported varieties.
- Explicit orthographic and processing constraints where applicable.

The primary variety and supported varieties are different relationships. A profile may support more than one variety without treating them as equally primary.

The primary variety should be included in the profile's declared supported scope.

A future ProfileVarietyScope relationship may represent supported varieties and any scope-specific qualifications. This is a conceptual option, not a decision to create a table.

The current ProfileDefinition contract does not contain these relationships. Its expansion requires a separate compatibility decision.

A LinguisticProfile is an application configuration, not a linguistic variety.

### 3.4 Script

Status: Proposed.

Purpose: Represent a writing script.

Potential attributes:
- script_id
- name
- direction
- description

Arabic script is the principal current script.

IPA, transliteration and computational representations may use other scripts or conventions.

Unicode ranges may be useful descriptive metadata, but Unicode blocks alone do not define the complete linguistic identity or membership of a script.

### 3.5 OrthographicSystem

Status: Proposed.

Purpose: Represent conventions governing written forms.

Potential attributes:
- orthography_id
- name
- script_id
- diacritic_policy
- character_policy
- orthographic_conventions
- description
- scope_notes

An orthographic system may be associated with a language variety, textual tradition, document collection or other explicitly defined scope.

The conceptual design must not require every orthographic system to have an ordinary LanguageVariety as its sole scope.

Quranic orthographic conventions are M11-owned domain requirements. They must preserve relevant Uthmani forms, signs and marks and must not be silently reduced to MSA conventions.

A script and an orthographic system are distinct concepts.

### 3.6 StableIdentifier

Status: Proposed conceptual capability; not necessarily a standalone entity or table.

Purpose: Provide stable identities for linguistic records.

Existing ID examples include:
- msa-c-...
- msa-v-...
- msa-seq-...
- kb-...
- RCL-...
- MR-...

Identifiers should remain stable when display names change.

Owning modules should define their identifier semantics and avoid collisions. Database row numbers must not be treated as permanent linguistic identities.

### 3.7 Source

Status: Partially existing through SourceRef; expanded shared concept proposed.

Purpose: Identify a bibliographic, documentary or digital source.

Potential attributes:
- source_id
- title
- author
- year
- publisher
- identifier
- source_type
- license
- source_url

A Source identifies a work or resource. It does not identify the exact passage, page, entry or location supporting an individual claim.

### 3.8 SourceReference

Status: Existing partial source-reference representation; shared conceptual expansion proposed.

Existing repository evidence includes SourceRef. Richer source-location structures must be classified according to their actual repository implementation rather than assumed to be fully implemented.

Purpose: Identify a precise location within a source.

Potential attributes:
- source_reference_id
- source_id
- page
- chapter
- section
- table
- paragraph
- entry_identifier
- url_fragment
- locator_text

Different source types require different locator formats.

A book may require a page and section. A digital inventory may require a URL, heading, entry identifier and table location.

One Source may have many SourceReferences.

### 3.9 Provenance

Status: Existing schema; broader conceptual application proposed.

Existing Provenance fields:
- evidence_status
- verification
- sources
- notes

Existing evidence classifications:
- source_supported
- generalization
- profile_specific
- hypothesis
- engineering_assumption

Existing verification classifications:
- unverified
- source_checked

Purpose: Describe the origin and evidence classification associated with a linguistic record or claim.

Provenance answers where information came from and how its evidential basis is classified.

Provenance is not the evidence itself, not a review event and not a complete verification history.

The current implementation combines some origin and verification information. The conceptual architecture separates these concerns without claiming that the existing schema already implements that separation.

### 3.10 Evidence

Status: Proposed.

Purpose: Represent identifiable material that supports or challenges a linguistic claim.

Potential evidence types:
- Published example.
- Minimal pair.
- Corpus attestation.
- Quranic occurrence.
- Dictionary entry.
- Paradigm example.
- Experimental observation.
- Linguistic argument.

Potential attributes:
- evidence_id
- evidence_type
- content or structured evidence payload
- profile or scope context
- notes

An Evidence item may be supported by multiple SourceReferences.

A SourceReference may support multiple Evidence items.

The conceptual association is EvidenceSourceLink. It represents the relationship between evidence and its supporting source locations, including the possibility of multiple references.

Evidence must not be restricted to a single source_reference_id.

Evidence and Provenance are related but not identical. Provenance describes origin and evidence classification; Evidence represents the supporting material.

### 3.11 EvidenceStatus

Status: Existing partially through EvidenceStatus; broader conceptual policy proposed.

The current schema provides evidence classifications.

Preserve the existing classifications as evidence classifications. Do not use them as substitutes for:
- Source verification.
- Teacher review.
- Owner approval.
- Computational implementation status.

### 3.12 VerificationRecord

Status: Proposed.

Purpose: Preserve an actual verification event.

Potential attributes:
- verification_id
- target_record_reference
- verification_type
- reviewer
- verification_date
- result
- relevant_source_references
- notes
- supersedes_event_id, where applicable

Possible verification types:
- Source verification.
- Linguistic verification.
- Transcription verification.
- Example verification.
- Profile-scope verification.

Historical semantics:
- Each verification event is preserved.
- A later verification does not overwrite an earlier event.
- Corrections or reversals are represented as new events.
- A current verification status may be derived or maintained as a convenient summary.
- The summary must not replace the event history.

The target_record_reference is conceptual. DA02 does not prescribe a universal database foreign key for every module's records.

### 3.13 ReviewRecord

Status: Proposed.

Purpose: Preserve human review events separately from source verification.

Potential attributes:
- review_id
- target_record_reference
- reviewer_role
- reviewer
- review_date
- review_status
- comments
- decision
- supersedes_event_id, where applicable

Review roles may include:
- Teacher or subject expert.
- Research reviewer.
- Project owner.
- Other explicitly authorized reviewer.

Historical semantics:
- Each review decision is preserved.
- A later review does not erase an earlier decision.
- Changes are recorded as subsequent events.
- A current review summary may be maintained independently of the history.

Source checking, linguistic review and owner approval are distinct activities.

### 3.14 DatasetVersion

Status: Existing partial patterns; shared conceptual expansion proposed.

Existing examples:
- PatternInventory.dataset_id
- PatternInventory.dataset_version
- RootClassInventory.dataset_version
- RuleInventory.dataset_version

Purpose: Identify a particular release of a linguistic reference dataset.

Potential attributes:
- dataset_id
- dataset_version
- release_date
- source_basis
- change_summary
- status

A dataset version is independent of schema, profile and engine versions.

### 3.15 SchemaVersion

Status: Existing in several schemas; shared policy proposed.

Existing examples:
- SCHEMA_VERSION
- REFERENCE_SCHEMA_VERSION
- schema_version fields on linguistic records

Purpose: Identify the structural contract used to interpret a record.

Schema version changes must be managed independently of linguistic dataset releases.

### 3.16 Generic Annotation

Status: Proposed; restricted shared metadata envelope.

A shared annotation envelope may contain:
- annotation_id
- target reference
- annotation_type
- profile_id or scope reference
- provenance reference
- schema_version

Specialized annotation content remains typed and module-owned.

Examples:
- Phonological annotations contain sound-related semantics.
- Morphological annotations contain morphological feature structures.
- Syntactic annotations contain syntactic relations.
- Quranic annotations contain M11-owned verse, token, textual and orthographic references.

The conceptual target reference does not authorize a universal foreign key or an untyped JSON replacement for specialized domain records.

Use a shared envelope only where it provides genuine cross-module value.
## 4. Module-Specific Domain Extensions
The shared core provides common infrastructure. Each module retains responsibility for its own linguistic entities.
### 4.1 Module 1 — Linguistic Knowledge Base and Glossary
Existing evidence: backend/app/schemas/knowledge.py.
Existing entity:
•	Concept
Existing relationships:
•	Concept references other concepts.
•	Concept references M3 sound IDs.
Proposed extensions:
•	TerminologyCategory.
•	ConceptRelationType.
•	ConceptDefinitionVersion.
•	ConceptExample.
•	ConceptSourceLink.
Responsibilities:
•	Linguistic terminology.
•	Definitions and explanations.
•	Arabic/English terminology mapping.
•	Concept relationships.
•	Links to relevant linguistic records.
Important boundary:
A Concept explains a linguistic idea. It does not replace the actual linguistic record implementing or representing that idea.
### 4.2 Module 2 — Phonetics and Phonology Lab
Existing evidence:
•	sound.py
•	phonology.py
•	allophone.py
•	contrast.py
•	backend/app/phonology/
Existing entities:
•	Consonant
•	Vowel
•	SoundSequence
•	Realization
•	AllophoneRecord
•	ContrastRecord
•	ContrastExample
Existing principles:
•	Graphemes, phonemes and phonetic realizations remain separate.
•	IPA is stored separately from Arabic graphemes.
•	Sound IDs are stable references.
•	Feature comparisons are computed.
•	Feature differences alone do not establish phonemic contrast.
•	A claimed phonemic contrast requires a verified minimal pair.
Proposed extensions:
•	PhonologicalFeature as a reusable conceptual entity.
•	PhonemeRelation.
•	PhoneticEnvironment.
•	ContrastEvidence.
Ownership:
M2 owns sound identities, sound inventories, phonological features, phonetic realizations, allophones and phonological contrasts.
M3 and other modules should reference these sound records rather than duplicate them.
### 4.3 Module 3 — Phonotactics, Syllable and Stress Lab
Existing evidence:
•	phonotactics.py
•	syllable.py
•	weight_clusters.py
•	stress.py
•	backend/app/syllable/
Existing structures include:
•	PhonotacticRule
•	PhonotacticValidation
•	PhonotacticIssue
•	Syllable
•	SyllabifiedWord
•	Syllable patterns.
•	Syllable weight.
•	Cluster and stress analysis structures.
Proposed conceptual entities:
•	SyllableStructure.
•	SyllableWeightClass.
•	ConsonantCluster.
•	StressPattern.
•	StressRule.
•	SyllabifiedToken.
Important ownership principle:
This module owns syllable organization, phonotactic constraints, syllable weight, cluster analysis and stress.
It does not own phoneme identities.
Existing M4 design references M3 sound IDs instead of copying sound records.
Important distinction: Syllable and SyllabifiedWord are existing structures. Some additional concepts listed above are proposed extensions, not claims about existing implementation.
### 4.4 Module 4 — Morphological Foundations Lab
Status: Proposed domain; no dedicated complete implementation confirmed in the inspected repository.
Potential entities:
•	Morpheme.
•	MorphologicalProcess.
•	MorphologicalCategory.
•	DerivationalRelation.
•	InflectionalRelation.
•	MorphologicalStructure.
•	MorphemeBoundary.
•	MorphologicalFeature.
Purpose:
Provide foundational linguistic representations of morphology.
This module should explain and represent morphological concepts without duplicating M5 pattern inventories or M6 lexical entries.
Its exact boundaries require research and owner confirmation.
### 4.5 Module 5 — Root-and-Pattern Engine
Existing evidence:
•	root_pattern.py
•	root_pattern_reference.py
•	root_pattern_inventory.py
•	root_classification.py
•	backend/app/root_pattern/
Existing concepts and structures:
•	Root.
•	RootClass.
•	MeasureDefinition.
•	StemTemplate.
•	TemplateElement.
•	PatternRecord.
•	PatternInventory.
•	RootClassRecord.
•	RootClassInventory.
•	RuleRecord.
•	RuleInventory.
•	DerivedStem.
•	RuleApplication.
Responsibilities:
•	Root classification.
•	Root-radical structure.
•	Pattern and measure representation.
•	Non-concatenative root-pattern combination.
•	Derivational stem construction.
•	M5-specific recognition and generation.
Important ownership:
M5 owns abstract root-pattern knowledge and root-pattern formation.
M5 does not own:
•	Lexical POS and subcategorization.
•	Concrete attested lexical entries.
•	Lexical stem selection.
•	Full inflectional paradigms.
•	Clitic attachment.
Reference inventory versus engine catalogue
Two distinct structures must remain separate:
1.	Consolidated reference inventories.
2.	Executable measure and rule catalogues.
A reference pattern being present in an inventory does not prove that the engine implements it.
The architecture must preserve the existing independent status dimensions.
### 4.6 Module 6 — Lexical/Stem-Based Morphology Lab
Existing evidence:
•	lexicon.py
•	lexicon_engine.py
•	backend/app/lexicon/
•	docs/specs/m6-lexical-stem-morphology.md
Existing entities and structures:
•	LexicalEntry
•	StoredStem
•	CompoundInfo
•	WordSpecifiers
•	NominalSpecifiers
•	VerbalSpecifiers
•	GeneralSpecifiers
•	LexicalRelation
•	WFGRuleRecord
•	StemPackage
•	StemSelectionRequest
•	StemOperationRecord
•	WFGEvaluationResult
•	EngineStemResult
Type 1 and Type 2 distinctions
M6 must preserve its existing lexical distinction.
Type 1
Lexical items represented through root-and-pattern morphology.
Examples include verbs and derived nouns/adjectives.
Type 2
Lexical items that do not derive from the M5 root-pattern representation.
Examples include borrowings, proper names and scientific terms.
The existing implementation also distinguishes simple and morphological-compound lexical entries.
Stem ownership
M6 owns:
•	Lexical entries.
•	Concrete stored stems.
•	Attested and computed stem variants.
•	Lexical exceptions.
•	Broken-plural allostems.
•	Form I lexical vowel selection.
•	Hollow-verb stem selection.
•	Compound information.
•	Lexical specifiers.
StemPackage contract
M6 produces a StemPackage for downstream inflection.
M7 should consume that package and inspect:
•	success
•	issues
•	selected_stem
•	stem_role
•	relevant lexical specifiers
The actual implementation uses StemRole and stem_role. The older proposed StemSlot terminology should not be treated as the implemented contract.
M7 must not recreate the M6 lexical repository or stem-selection engine.
### 4.7 Module 7 — Inflectional Morphology Engine
Status: Proposed. M7 has not started.
Proposed entities:
•	GrammaticalFeature.
•	FeatureBundle.
•	InflectionRule.
•	InflectionParadigm.
•	InflectedForm.
•	AgreementFeature.
•	Case.
•	Mood.
•	Tense.
•	Aspect.
•	Person.
•	Number.
•	Gender.
•	State.
•	Voice.
Responsibilities:
•	Verbal inflection.
•	Nominal inflection.
•	Agreement.
•	Case and mood marking.
•	Affixation.
•	Clitic attachment.
•	Paradigm generation.
•	Morphological compatibility and restrictions.
Relationship with M6
M6 selects a concrete stem. M7 applies inflectional operations to it.
Conceptually:
LexicalEntry → StemSelection → StemPackage → Inflection → InflectedForm
The precise representation of M7 feature bundles and paradigms remains a research and design task.
M7 should not duplicate M6's lexical records or stem-selection rules.
### 4.8 Module 8 — Computational Model Lab
Status: Proposed as a complete evaluation domain.
Existing infrastructure includes model metadata and engine capability records, plus generic model-produced analysis contracts.
Proposed entities:
•	ComputationalModel.
•	ModelVersion.
•	ModelConfiguration.
•	EvaluationDataset.
•	EvaluationRun.
•	EvaluationMetric.
•	ModelPrediction.
Responsibilities:
•	Model registry.
•	Model configuration.
•	Evaluation datasets.
•	Benchmarking.
•	Model comparisons.
•	Prediction tracking.
•	Performance reporting.
Important distinction:
A model prediction is not an authoritative linguistic fact.
A model can predict a root, lemma, POS, or morphological feature bundle, but these predictions should remain linked to the model and evaluation context.
### 4.9 Module 9 — Arabic Word Analyzer and Generator
Status: Proposed integrated domain; no complete M9 structure confirmed.
Proposed entities:
•	AnalysisResult.
•	GenerationRequest.
•	GenerationResult.
•	Segmentation.
•	AlternativeAnalysis.
•	OperationTrace.
Responsibilities:
•	Integrate text processing.
•	Request or consume root-pattern analysis.
•	Request or consume lexical stem selection.
•	Request or consume inflection.
•	Integrate alternatives.
•	Present generation and analysis traces.
Important distinction:
M5 recognition is not the same thing as M9 integrated word analysis.
Likewise, generic CandidateAnalysis in morphology.py is not a complete M9 result.
M9 should coordinate the existing domain engines rather than reimplement them.
### 4.10 Module 10 — Syntax and Parse Tree Lab
Status: Proposed; no dedicated syntax domain structures confirmed in the inspected backend.
Proposed entities:
•	Sentence.
•	SyntacticNode.
•	ParseTree.
•	SyntacticRelation.
•	DependencyRelation.
•	GrammaticalFunction.
Responsibilities:
•	Sentence representation.
•	Constituent structure.
•	Dependency structure.
•	Grammatical functions.
•	Syntactic relationships.
•	Morphosyntactic interpretation.
Potential integration:
M10 may consume M9 token-level and morphological results where appropriate.
It should reference the relevant tokens and analysis records rather than copy their complete linguistic information.
### 4.11 Module 11 — Quranic Arabic Explorer
Status: Proposed; the inspected backend currently contains profile metadata but no dedicated Quranic document/annotation domain model.
Proposed entities:
•	QuranicDocument.
•	Surah.
•	Ayah.
•	QuranicToken.
•	QuranicOrthographicForm.
•	QuranicAnnotation.
•	RecitationMetadata.
•	TextVariant.
Potential additional entities requiring research:
•	UthmanicOrthographicForm.
•	RecitationTradition.
•	ReadingVariant.
•	VerseSegment.
•	QuranicSourceReference.
Responsibilities:
•	Preserve Quranic text.
•	Represent surahs and ayahs.
•	Preserve token boundaries and original forms.
•	Represent Quranic orthography.
•	Store linguistic annotations.
•	Track recitation and reading metadata where supported.
•	Preserve annotation source and review information.
Quranic preservation rule
Quranic text must remain distinguishable from ordinary MSA text.
Do not silently:
•	Remove Quranic signs.
•	Change diacritics.
•	Normalize orthographic forms.
•	Replace original text with a normalized version.
•	Transfer MSA linguistic rules without evidence.
A Quranic token may be analyzed using shared linguistic concepts, but its original textual identity and Quranic annotation context must remain preserved.
________________________________________
## 5. Unified Entity Catalogue

This catalogue distinguishes implementation evidence, partial implementation and conceptual proposals. "Existing" does not automatically mean database-persisted.

| Entity or structure | Owner | Status |
|---|---|---|
| StrictModel | Shared foundation | Existing schema |
| SourceRef | Shared foundation | Existing schema |
| Provenance | Shared foundation | Existing schema |
| ProfileDefinition | Shared foundation | Existing schema |
| ProfileRef | Shared foundation | Existing schema |
| LinguisticProfile SQLAlchemy model | Shared foundation | Existing database model |
| Language | Shared foundation | Proposed |
| LanguageVariety | Shared foundation | Proposed |
| LinguisticProfile scope expansion | Shared foundation | Proposed expansion |
| Script | Shared foundation | Proposed |
| OrthographicSystem | Shared foundation | Proposed |
| StableIdentifier capability | Shared foundation | Existing identifier conventions; shared policy proposed |
| Source registry | Shared foundation | Proposed expansion |
| SourceReference | Shared foundation | Partial existing representation; expansion proposed |
| Provenance policy | Shared foundation | Existing schema; broader policy proposed |
| Evidence | Shared foundation | Proposed |
| EvidenceSourceLink | Shared foundation | Proposed |
| EvidenceStatus | Shared foundation | Existing schema |
| VerificationStatus | Shared foundation | Existing schema |
| VerificationRecord | Shared foundation | Proposed |
| ReviewRecord | Shared foundation | Proposed |
| DatasetVersion | Shared foundation | Existing partial patterns; expansion proposed |
| SchemaVersion policy | Shared foundation | Existing partial conventions; policy proposed |
| Generic Annotation envelope | Shared foundation | Proposed, restricted |
| Concept | M1 | Existing |
| Consonant | M2 | Existing |
| Vowel | M2 | Existing |
| SoundSequence | M2 | Existing |
| Realization | M2 | Existing |
| AllophoneRecord | M2 | Existing |
| ContrastRecord | M2 | Existing |
| ContrastExample | M2 | Existing |
| PhonotacticRule | M3 | Existing |
| Syllable | M3 | Existing |
| SyllabifiedWord | M3 | Existing |
| SyllableStructure | M3 | Proposed |
| SyllableWeightClass | M3 | Existing concepts; formalization proposed |
| MorphologicalProcess | M4 | Proposed |
| Morpheme | M4 | Proposed |
| Root | M5 | Existing |
| RootClass | M5 | Existing |
| PatternRecord | M5 | Existing |
| MeasureDefinition | M5 | Existing |
| StemTemplate | M5 | Existing |
| RuleRecord | M5 reference inventory | Existing |
| LexicalEntry | M6 | Existing |
| StoredStem | M6 | Existing |
| CompoundInfo | M6 | Existing |
| WordSpecifiers | M6 | Existing |
| StemPackage | M6 | Existing handover contract |
| GrammaticalFeature | M7 | Proposed |
| FeatureBundle | M7 | Proposed |
| InflectionParadigm | M7 | Proposed |
| InflectedForm | M7 | Proposed |
| ComputationalModel | M8 | Existing model infrastructure; broader domain proposed |
| EvaluationDataset | M8 | Proposed |
| EvaluationRun | M8 | Proposed |
| EvaluationMetric | M8 | Proposed |
| ModelPrediction | M8 | Proposed |
| AnalysisResult | M9 | Proposed |
| GenerationRequest | M9 | Proposed |
| GenerationResult | M9 | Proposed |
| OperationTrace | M9 | Proposed |
| Sentence | M10 | Proposed |
| ParseTree | M10 | Proposed |
| SyntacticNode | M10 | Proposed |
| SyntacticRelation | M10 | Proposed |
| QuranicDocument | M11 | Proposed |
| Surah | M11 | Proposed |
| Ayah | M11 | Proposed |
| QuranicToken | M11 | Proposed |
| QuranicTextualScope | M11 | Proposed |
| QuranicOrthographicForm | M11 | Proposed |
| QuranicAnnotation | M11 | Proposed |
| RecitationMetadata | M11 | Proposed |
| TextVariant | M11 | Proposed |

The catalogue describes conceptual ownership. It does not prescribe immediate creation of all listed structures or database tables.

The status of an entity must be interpreted together with its implementation layer: schema, Python reference data, database model, API contract or conceptual proposal.
## 6. Entity Relationships and Cardinality

All relationships below are conceptual. Cardinality describes the intended domain relationship, not a mandatory SQL foreign-key implementation.

### 6.1 Shared-core relationships

| Relationship | Cardinality | Meaning |
|---|---|---|
| Language to LanguageVariety | 1:N | One language may have multiple varieties |
| LanguageVariety to primary LinguisticProfile | 1:N | A variety may be primary for multiple profiles |
| LinguisticProfile to primary LanguageVariety | N:1 | Each profile has one primary variety where applicable |
| LinguisticProfile to supported LanguageVariety | N:M | A profile may support multiple varieties |
| Script to OrthographicSystem | 1:N conceptually | A script may support multiple orthographic systems |
| OrthographicSystem to its scope | Explicit scoped association | Scope may be a variety, textual tradition or corpus |
| Source to SourceReference | 1:N | A source may have multiple precise locations |
| Evidence to SourceReference | N:M | Evidence may cite multiple references; a reference may support multiple evidence items |
| Evidence to EvidenceSourceLink | 1:N | The association records individual evidence-source links |
| Linguistic record to Provenance | 1:1 conceptually | A record carries origin and evidence-classification information |
| Linguistic claim to Evidence | 1:N | A claim may have multiple supporting or challenging evidence items |
| Linguistic record to VerificationRecord | 1:N | A record may have multiple historical verification events |
| Linguistic record to ReviewRecord | 1:N | A record may have multiple historical review events |
| Dataset to DatasetVersion | 1:N | A dataset may have multiple releases |

ProfileVarietyScope is a conceptual relationship. It may be represented differently in a future persistence design.

The Quranic textual scope is not required to be a LanguageVariety. M11 owns its textual identity and its relationship to relevant orthographic systems.

The proposed LinguisticRecord is a conceptual umbrella, not an existing universal base class or table. The actual target-reference strategy for module-owned records is deferred to a separately approved persistence design.

### 6.2 Phonology relationships

| Relationship | Cardinality | Meaning |
|---|---|---|
| Sound inventory to Consonant | 1:N | Inventory contains consonant records |
| Sound inventory to Vowel | 1:N | Inventory contains vowel records |
| Phoneme to Realization | 1:N | A phoneme may have multiple realizations |
| Phoneme to AllophoneRecord | 1:N | A phoneme may have multiple associated variants |
| ContrastRecord to ContrastExample | 1:N | A contrast may have supporting examples |
| Sound to SoundSequence | N:M conceptually | Sequences reference ordered sound records |
| Concept to Sound | N:M conceptually | Concepts may use sounds as examples |

These relationships describe conceptual ownership. Existing schemas may encode them using IDs and lists rather than database foreign keys.

### 6.3 Morphology relationships

| Relationship | Cardinality | Meaning |
|---|---|---|
| Root to RootClass | N:M conceptually | Root classification may involve multiple properties |
| Root to DerivedStem | 1:N conceptually | Root-pattern processes may produce multiple stems |
| Pattern to Template | 1:N | A pattern may have multiple stem templates |
| Pattern to Rule | N:M conceptually | A pattern may be affected by multiple rules |
| LexicalEntry to StoredStem | 1:N | An entry may own multiple concrete stems |
| LexicalEntry to CompoundInfo | 0:1 conceptually | A compound entry may have compound information |
| LexicalEntry to LexicalRelation | 1:N | An entry may have multiple lexical relationships |
| LexicalEntry to StemPackage | Execution-dependent | Different requests may produce different packages |
| StemPackage to InflectionRequest | 1:N over executions | A selected stem may be used in multiple inflection requests |
| InflectionRequest to InflectedForm | 1:N | A request may generate multiple forms |

A StemPackage is a computational handover contract, not necessarily a persistent linguistic entity.

### 6.4 Analysis and syntax relationships

| Relationship | Cardinality | Meaning |
|---|---|---|
| Text to Token | 1:N | Text contains token occurrences |
| Token to AnalysisResult | 1:N | A token may have multiple analyses |
| AnalysisResult to AlternativeAnalysis | 1:N | An analysis may contain alternatives |
| AnalysisResult to OperationTrace | 1:N conceptually | Analysis may include processing steps |
| Sentence to ParseTree | 1:N | A sentence may have multiple candidate parses |
| ParseTree to SyntacticNode | 1:N | A parse tree contains nodes |
| SyntacticNode to SyntacticRelation | N:M conceptually | A node may participate in multiple relations |

### 6.5 Quranic relationships

| Relationship | Cardinality | Meaning |
|---|---|---|
| QuranicDocument to Surah | 1:N | A document contains surahs |
| Surah to Ayah | 1:N | A surah contains verses |
| Ayah to QuranicToken | 1:N | A verse contains token occurrences |
| QuranicToken to QuranicOrthographicForm | 1:N conceptually | A token may have distinct representation records |
| QuranicToken to QuranicAnnotation | 1:N | A token may receive multiple annotations |
| Ayah to TextVariant | 1:N | A verse may have documented variants |
| QuranicAnnotation to SourceReference | N:M | An annotation may cite multiple sources |
| QuranicDocument to QuranicTextualScope | 1:1 or 1:N depending on edition model | A document is interpreted within an explicit textual scope |

M11 must preserve document, verse and token identity independently of any normalized search representation.

The exact representation of Quranic source traditions, textual variants, orthographic conventions and recitation metadata requires dedicated linguistic research.
## 7. Mermaid Architecture Diagrams
### 7.1 Overall architecture
```mermaid
flowchart TB
    CORE["Shared Linguistic Foundation"]

    CORE --> M1["M1 Knowledge Base"]
    CORE --> M2["M2 Phonetics and Phonology"]
    CORE --> M3["M3 Phonotactics and Syllables"]
    CORE --> M4["M4 Morphological Foundations"]
    CORE --> M5["M5 Root and Pattern"]
    CORE --> M6["M6 Lexical and Stem Morphology"]
    CORE --> M7["M7 Inflection"]
    CORE --> M8["M8 Computational Models"]
    CORE --> M9["M9 Analyzer and Generator"]
    CORE --> M10["M10 Syntax"]
    CORE --> M11["M11 Quranic Arabic"]

    M2 --> M3
    M4 --> M5
    M5 --> M6
    M6 --> M7

    M2 --> M9
    M5 --> M9
    M6 --> M9
    M7 --> M9
    M8 --> M9

    M9 --> M10
    M11 --> M9

    style CORE fill:#145B59,color:#fff
```
This diagram represents conceptual integration. It does not assert that every integration is already implemented.
### 7.2 Shared-core ER model

```mermaid
erDiagram
    LANGUAGE ||--o{ LANGUAGE_VARIETY : has

    LANGUAGE_VARIETY ||--o{ PROFILE_PRIMARY_SCOPE : primary_for
    LINGUISTIC_PROFILE ||--|| PROFILE_PRIMARY_SCOPE : has_primary_scope

    LINGUISTIC_PROFILE ||--o{ PROFILE_VARIETY_SCOPE : supports
    LANGUAGE_VARIETY ||--o{ PROFILE_VARIETY_SCOPE : included_in

    SCRIPT ||--o{ ORTHOGRAPHIC_SYSTEM : supports

    SOURCE ||--o{ SOURCE_REFERENCE : contains

    EVIDENCE ||--o{ EVIDENCE_SOURCE_LINK : cites
    SOURCE_REFERENCE ||--o{ EVIDENCE_SOURCE_LINK : supports

    LINGUISTIC_RECORD ||--|| PROVENANCE : carries
    LINGUISTIC_CLAIM ||--o{ EVIDENCE : supported_by
    LINGUISTIC_RECORD ||--o{ VERIFICATION_RECORD : verification_history
    LINGUISTIC_RECORD ||--o{ REVIEW_RECORD : review_history

    DATASET ||--o{ DATASET_VERSION : released_as
```

The diagram is conceptual. PROFILE_PRIMARY_SCOPE, PROFILE_VARIETY_SCOPE and EVIDENCE_SOURCE_LINK describe relationships, not approved physical tables.

LINGUISTIC_RECORD and LINGUISTIC_CLAIM are conceptual abstractions. The diagram does not require one universal physical supertable or generic foreign key.

Orthographic systems may have variety or textual-tradition scope. Quranic textual scope remains owned by M11.
### 7.3 Phonology and syllable ownership
```mermaid
erDiagram
    SOUND_INVENTORY ||--o{ CONSONANT : contains
    SOUND_INVENTORY ||--o{ VOWEL : contains

    CONSONANT ||--o{ REALIZATION : has
    VOWEL ||--o{ REALIZATION : has

    CONSONANT ||--o{ ALLOPHONE_RECORD : associated_with
    VOWEL ||--o{ ALLOPHONE_RECORD : associated_with

    CONTRAST_RECORD ||--|{ CONTRAST_EXAMPLE : supported_by

    SYLLABIFIED_WORD ||--|{ SYLLABLE : contains
    SYLLABLE }o--o{ SOUND : references
```
M3 owns sound identities. M4 owns syllabification and references the M3 sound records.
### 7.4 Root-pattern and lexical morphology
```mermaid
erDiagram
    ROOT ||--o{ DERIVED_STEM : produces
    ROOT_CLASS }o--o{ ROOT : classifies
    PATTERN ||--o{ STEM_TEMPLATE : defines
    PATTERN }o--o{ MORPHOLOGICAL_RULE : affected_by

    LEXICAL_ENTRY ||--|{ STORED_STEM : owns
    LEXICAL_ENTRY ||--o{ LEXICAL_RELATION : relates_to
    LEXICAL_ENTRY ||--o| COMPOUND_INFO : describes

    LEXICAL_ENTRY ||--o{ STEM_SELECTION_RESULT : selects
    STEM_SELECTION_RESULT ||--o| STEM_PACKAGE : produces
    STEM_PACKAGE ||--o{ INFLECTION_RESULT : consumed_by
```
STEM_SELECTION_RESULT is a conceptual description of the operation/result boundary, not a claim that this exact entity exists in the current implementation.
### 7.5 Quranic data model
```mermaid
erDiagram
    QURANIC_DOCUMENT ||--|{ SURAH : contains
    SURAH ||--|{ AYAH : contains
    AYAH ||--|{ QURANIC_TOKEN : contains

    QURANIC_TOKEN ||--o{ QURANIC_ORTHOGRAPHIC_FORM : represented_by
    QURANIC_TOKEN ||--o{ QURANIC_ANNOTATION : annotated_by
    AYAH ||--o{ TEXT_VARIANT : documents

    QURANIC_ANNOTATION }o--o{ SOURCE_REFERENCE : supported_by
```
The diagram is a proposed conceptual model. Quranic source selection, text tradition and annotation conventions remain open research questions.
### 7.6 M6-to-M7 handover
```mermaid
flowchart TD
    A["LexicalEntry (M6)"]
    B["StemSelectionRequest"]
    C["M6 Stem Selection"]
    D["StemOperationRecord"]
    E["EngineStemResult"]
    F["StemPackage"]
    G["M7 Inflection Request"]
    H["Inflection Engine"]
    I["InflectedForm"]

    A --> C
    B --> C
    C --> D
    C --> E
    E --> F
    F --> G
    G --> H
    H --> I
```
The actual current M6 contract uses StemSelectionRequest, StemOperationRecord, EngineStemResult, and StemPackage.
M7 must inspect the success state and issues before using the package.
________________________________________
## 8. Cross-Module Dependency Map
Module	Shared core entities	Module-owned entities	Consumes from	Provides to
M1 Knowledge	Profile, Source, Provenance, Evidence	Concept, ConceptRelation	M2 and other domain records as examples	All modules
M2 Phonetics	Profile, Variety, Source, Provenance	Consonant, Vowel, Realization, Allophone, Contrast	Shared core	M3, M9, M10 where appropriate
M3 Phonotactics	Profile, Source, Provenance	PhonotacticRule, Syllable, Stress, Weight	M2 sound IDs	M9 and M10 where appropriate
M4 Morphological Foundations	Profile, Source, Evidence	Morpheme, MorphologicalProcess, MorphologicalCategory	Shared concepts and linguistic evidence	M5, M6, M7
M5 Root-Pattern	Profile, Source, Provenance, DatasetVersion	Root, RootClass, Pattern, Template, DerivationRule	M4 concepts and M2 sound knowledge where required	M6 and M9
M6 Lexical Morphology	Profile, Source, Provenance	LexicalEntry, StoredStem, CompoundInfo, StemPackage	M5 links where applicable	M7 and M9
M7 Inflection	Profile, Source, Provenance	FeatureBundle, Paradigm, InflectedForm	M6 StemPackage	M9
M8 Computational Models	DatasetVersion, Source, Provenance	ModelVersion, EvaluationRun, Metric, Prediction	Domain datasets and outputs	M9 and model consumers
M9 Analyzer/Generator	Profile, Provenance, Version	AnalysisResult, GenerationResult, OperationTrace	M2, M5, M6, M7, M8	M10 and user-facing analysis
M10 Syntax	Profile, Source, Provenance	Sentence, ParseTree, SyntacticNode, Relations	Text/token and M9 results where appropriate	Syntax visualization and downstream applications
M11 Quranic	Profile, Source, Provenance, Version	QuranicDocument, Surah, Ayah, QuranicToken, Annotation	Quranic textual sources and relevant linguistic knowledge	Quranic analysis and exploration
Dependencies must be implemented only when the consuming module actually needs the upstream information.
________________________________________
## 9. Provenance, Evidence and Verification Model

This section defines separate conceptual responsibilities for source origin, supporting material, verification events, human review and computational implementation.

### 9.1 Independent questions

| Question | Concept |
|---|---|
| Where did this information originate? | Source and Provenance |
| Which precise source locations are relevant? | SourceReference |
| What supports or challenges this claim? | Evidence |
| Which references support this evidence? | EvidenceSourceLink |
| Has the source or claim been checked? | VerificationRecord |
| Has a person reviewed or approved it? | ReviewRecord |
| Is it implemented computationally? | Engine or implementation status |

These questions must not be answered by one universal status field.

### 9.2 Existing versus proposed

Existing repository structures:
- SourceRef.
- Provenance.
- EvidenceStatus.
- VerificationStatus.
- ReferenceStatus.
- Source locators in relevant reference data.

Proposed conceptual expansions:
- A unified Source registry.
- More explicit SourceReference structures.
- Independently addressable Evidence records.
- EvidenceSourceLink relationships supporting multiple sources per evidence item.
- Historical VerificationRecord events.
- Historical ReviewRecord events.
- Cross-domain provenance conventions.

Existing structures must not be described as fully implemented merely because a conceptual counterpart exists.

### 9.3 Recommended conceptual flow

```mermaid
flowchart TD
    S["Source"]
    SR["SourceReference"]
    E["Evidence"]
    ESL["EvidenceSourceLink"]
    C["Linguistic Claim"]
    P["Provenance"]
    V["VerificationRecord history"]
    R["ReviewRecord history"]
    VS["Current verification summary"]
    RS["Current review summary"]
    I["Implementation status"]

    S --> SR
    E --> ESL
    SR --> ESL
    ESL --> E
    E --> C
    SR --> P
    C --> P
    C --> V
    C --> R
    V --> VS
    R --> RS
    C --> I
```

The link association connects evidence to one or more source references. The conceptual flow does not prescribe physical database tables.

### 9.4 Historical event rules

Verification and review records are historical events.

1. A new event must not silently overwrite a previous event.
2. A correction or reversal is represented by a subsequent event.
3. Earlier events remain available for audit and interpretation.
4. Current status may be derived from the event history or maintained as a convenient summary.
5. A summary must not be treated as a replacement for historical events.
6. Source verification, linguistic correctness review and owner approval remain distinguishable.
7. The target of a verification or review event is a module-owned record reference. DA02 does not mandate a universal database foreign key.

These are conceptual integrity requirements, not claims that immutable event storage already exists in MIZAN.

### 9.5 Example

Suppose MIZAN contains a claim about an Arabic phonological contrast.

The conceptual model distinguishes:
- The two phoneme identities.
- The claim that they contrast.
- The example words.
- Evidence items supporting the contrast.
- Multiple source references supporting those evidence items.
- Provenance describing the origin and evidence classification.
- Source verification events.
- Teacher or expert review events.
- The current verification and review summaries.
- Whether a computational comparison is implemented.

A computed feature difference must not automatically establish the linguistic contrast.

### 9.6 Five-dimensional M5 precedent

The existing M5 ReferenceStatus provides a useful precedent:
- Source verification.
- Owner-scope approval.
- Teacher review.
- Transcription certainty.
- Engine implementation.

These dimensions should remain conceptually independent.

DA02 recommends generalizing this separation principle, not copying the exact M5 field names into every module.
## 10. Language Variety, Script and Orthography

### 10.1 Distinctions

The architecture should distinguish:
- Language.
- LanguageVariety.
- LinguisticProfile.
- Primary profile variety.
- Supported profile varieties.
- Script.
- OrthographicSystem.
- OrthographicForm.
- NormalizationPolicy.
- Textual scope and tradition.

These concepts are related but not interchangeable.

### 10.2 Example conceptual structure

| Concept | Example |
|---|---|
| Language | Arabic |
| LanguageVariety | Modern Standard Arabic |
| LanguageVariety | Classical Arabic |
| LanguageVariety | An explicitly identified dialect |
| LinguisticProfile | msa |
| LinguisticProfile | quranic |
| Primary profile variety | Explicitly declared where applicable |
| Supported profile varieties | One or more explicitly declared varieties |
| Script | Arabic script |
| OrthographicSystem | MSA orthographic conventions |
| OrthographicSystem | Quranic orthographic conventions |
| Quranic textual scope | M11-owned textual document or tradition scope |
| NormalizationPolicy | Explicit policy or none |

Quranic textual identity must not be inferred merely from a profile identifier.

The Quranic profile may configure processing, but M11 owns Quranic document, verse, token, source and orthographic context.

### 10.3 Normalization principles

The architecture should retain:
1. Original input.
2. Selected profile.
3. Selected normalization policy.
4. Normalized representation, if any.
5. Transformation history.
6. Unresolved anomalies.
7. Character offsets and offset convention.

The current M2 processing architecture already preserves original and normalized text separately.

The M5 FormValue design provides an additional precedent through explicit source and normalized forms plus replayable differences.

A normalized representation must never silently replace the authoritative original.

### 10.4 Arabic Unicode

The architecture must account for:
- Arabic base letters.
- Combining marks.
- Diacritics.
- Shadda.
- Sukun.
- Quranic-specific marks.
- Unicode normalization.
- Presentation forms.
- Directionality controls.
- Original character sequence.
- Offset interpretation.

Unicode normalization must not be confused with linguistic normalization.

A string may be Unicode-normalized without being linguistically normalized, and vice versa.

Quranic-specific marks and orthographic information must remain available to M11 and must not be discarded by an unrelated MSA normalization policy.
## 11. Quranic Data Preservation

M11 requires independent textual and orthographic preservation requirements. A Quranic profile alone is not a substitute for a Quranic textual data model.

### 11.1 Original text is authoritative

The original text obtained from an owner-approved source must be preserved without silent modification.

A normalized or search-friendly representation, if required, must be stored separately and linked to the original.

### 11.2 M11-owned textual structures

The proposed design should distinguish:
1. Quranic document identity and edition.
2. Textual source and textual scope.
3. Surah identity and ordering.
4. Ayah identity and ordering.
5. Original token occurrences and boundaries.
6. Original token text.
7. Uthmani orthographic representation where applicable.
8. Diacritics and Quranic signs.
9. Linguistic annotations.
10. Textual variants and their sources.
11. Recitation and reading metadata where supported.

These are M11-owned domain concepts. Their detailed implementation remains subject to linguistic research and owner decisions.

### 11.3 Quranic textual scope

Quranic textual scope must not be reduced to an ordinary LanguageVariety or a processing profile.

It should preserve the identity of the selected document, edition or textual tradition and its applicable orthographic conventions.

Shared Language, Script, Source, SourceReference, Provenance and Evidence concepts may be reused where appropriate.

M11 remains responsible for Quranic textual identity and specialized annotation semantics.

### 11.4 Annotation provenance

Every Quranic annotation should be traceable to:
- Its target document, verse or token.
- The relevant source references.
- The annotator or generating process.
- The textual and orthographic scope.
- The annotation scheme.
- Verification and review events.
- Schema or dataset version.

Quranic annotation payloads remain typed and M11-owned.

### 11.5 Preservation rules

Do not silently:
- Remove Quranic signs.
- Change diacritics.
- Normalize original orthographic forms in place.
- Replace original text with a normalized representation.
- Transfer MSA linguistic rules without evidence.
- Conflate textual variants with typographical or processing differences.

A Quranic token may be analyzed using shared linguistic concepts, but its original textual identity and Quranic annotation context must remain preserved.

### 11.6 Licensing and source selection

The current Quranic profile documentation indicates that a textual source has not yet been selected and licensing has not been checked.

This remains an explicit owner decision.

No Quranic corpus should be integrated until the owner approves its source, license, textual conventions and permitted use.
## 12. Data Ownership Rules
Ownership is essential to avoid duplicated records and circular dependencies.
Data	Authoritative owner	Other modules' responsibility
Linguistic concepts	M1	Reference concepts by ID
Phoneme identity	M2	Reference sound IDs
Phonetic realization	M2	Reference realization records
Allophone	M2	Consume phonological relationships
Phonological contrast	M2	Consume verified contrast records
Syllable structure	M3	Reference M2 sounds
Phonotactic rules	M3	Consume relevant phonological information
Morphological foundations	M4	Provide concepts and relationships
Root classification	M5	Reference root-class records
Root-pattern formation	M5	Consume patterns and derived stems
Lexical entry	M6	Reference M5 where applicable
Concrete lexical stem	M6	Pass selected stem to M7
Full inflection	M7	Consume M6 StemPackage
Model prediction	M8	Link prediction to model and evaluation context
Integrated analysis	M9	Reference module results
Syntactic structure	M10	Reference tokens and analysis outputs
Quranic source text	M11	Preserve original textual records
### 12.1 No duplicated ownership
Examples:
•	M4 must not create duplicate phoneme records.
•	M5 must not own lexical entries.
•	M6 must not redefine root-pattern templates.
•	M7 must not duplicate the M6 lexical repository.
•	M9 must not reimplement M5, M6 or M7.
•	M10 must not copy complete morphological records when references are sufficient.
•	M11 must not overwrite Quranic text with MSA-normalized text.
________________________________________
## 13. Naming and Identifier Conventions
### 13.1 Existing conventions
The repository already contains examples of domain-prefixed identifiers:
•	msa-c-...
•	msa-v-...
•	msa-seq-...
•	kb-...
•	RCL-...
•	MR-...
These are existing conventions, not a complete universal ID policy.
### 13.2 Proposed conventions
Future records should have stable, non-ambiguous IDs.
Possible conceptual formats:
Domain	Proposed example
Language	lang-ar
Variety	var-ar-msa
Profile	msa
Source	src-soudi-2007
Evidence	ev-...
Verification	ver-...
Concept	Existing kb-...
Sound	Existing sound ID convention
Pattern	Existing M5 pattern ID convention
Lexical entry	Existing M6 entry ID convention
Quranic document	qdoc-...
Quranic token	qtk-...
These examples are proposals and must be checked against actual existing identifiers before adoption.
### 13.3 Identifier rules
1.	IDs must remain stable when display names change.
2.	IDs must not depend solely on mutable labels.
3.	Domain ownership should be identifiable.
4.	Cross-module links must use the owning record's identifier.
5.	Deleted or retired records should not cause their historical identifiers to be reused.
6.	Dataset versions should not be embedded into stable entity IDs unless the entity is intentionally version-specific.
________________________________________
## 14. Versioning Strategy
MIZAN should distinguish at least four kinds of version.
Version	Purpose
Schema version	Structural format and validation contract
Dataset version	Release of a reference inventory or corpus
Engine version	Computational implementation
Profile version	Profile configuration and supported resources
For example, a root-pattern record could remain linguistically unchanged while:
•	Its schema evolves.
•	Its inventory dataset is updated.
•	Its engine implementation changes.
•	Its MSA profile configuration changes.
These changes should not be represented by one universal version number.
________________________________________
## 15. Risks and Design Alternatives
### 15.1 One universal linguistic record
Alternative: Put every linguistic concept into a single generic record with type and JSON attributes.
Risk:
•	Weak validation.
•	Confusing ownership.
•	Difficult relationships.
•	Inconsistent domain semantics.
•	Difficult frontend contracts.
Recommendation: Reject as the primary architecture. Use typed domain records with shared metadata.
### 15.2 Separate databases for every module
Alternative: Each module owns a completely independent database.
Risk:
•	Duplicated sources.
•	Duplicated linguistic identities.
•	Complex cross-module integration.
•	Difficult global search and traceability.
Recommendation: Retain conceptual shared identity and metadata. Physical database organization should be decided separately.
### 15.3 One shared Provenance object for all review states
Alternative: Extend one provenance object until it contains source, evidence, teacher review, owner approval and implementation.
Risk:
•	Semantically overloaded fields.
•	Confusing state transitions.
•	Inconsistent review history.
Recommendation: Retain provenance for origin and evidence classification. Model verification, review and implementation separately.
### 15.4 Persist every computational result
Alternative: Store every intermediate processing and engine result permanently.
Risk:
•	Large storage requirements.
•	Repeated or obsolete results.
•	Confusion between temporary outputs and authoritative knowledge.
Recommendation: Define persistence policies by result type, reproducibility needs and research requirements. Do not make every response object a permanent linguistic entity.
### 15.5 Make Quranic Arabic a simple MSA profile
Alternative: Use MSA entities and merely change the profile ID.
Risk:
•	Orthographic information loss.
•	Unsupported transfer of linguistic rules.
•	Weak textual provenance.
•	Confusion between Quranic and modern written Arabic.
Recommendation: Share the common infrastructure while preserving Quranic-specific domain structures and source-text ownership.
________________________________________
## 16. Open Research and Owner Decisions

The following questions remain open. The conceptual refinements in this document do not silently resolve decisions that require owner approval or domain research.

| ID | Question | Why it matters |
|---|---|---|
| DA02-Q01 | Should Language and LanguageVariety be persisted as independent records? | Determines the formal linguistic identity model |
| DA02-Q02 | How should ProfileDefinition represent one primary variety and multiple supported varieties without breaking its current contract? | Connects application profiles with linguistic identity |
| DA02-Q03 | Should SourceRef be expanded or should a dedicated Source registry be introduced? | Prevents fragmented source metadata |
| DA02-Q04 | Which review roles and approval states are required? | Supports teacher, owner and research review |
| DA02-Q05 | Which evidence types require independent records and which may remain embedded? | Balances traceability and complexity |
| DA02-Q06 | What is the authoritative identifier policy across all modules? | Ensures stable cross-module references |
| DA02-Q07 | How should M5 reference inventories relate to its executable measure catalogue? | Prevents reference/engine confusion |
| DA02-Q08 | What is the final M6-to-M7 feature and stem contract? | M7 has not started |
| DA02-Q09 | What evaluation dataset and prediction-history model does M8 require? | Defines model research and reproducibility |
| DA02-Q10 | What should M9 preserve as a persistent result versus transient execution output? | Controls result storage |
| DA02-Q11 | Which syntactic theories and annotation conventions will M10 support? | Prevents premature syntax modelling |
| DA02-Q12 | Which Quranic textual source and license will M11 use? | Essential for lawful and accurate data acquisition |
| DA02-Q13 | Which Quranic orthographic, textual and recitation conventions must be represented? | Determines M11-specific structures |
| DA02-Q14 | How should M1 concepts link to M2–M11 domain records? | Establishes cross-module knowledge relationships |
| DA02-Q15 | Should a generic annotation envelope be introduced, and what metadata is genuinely shared? | Avoids unnecessary abstraction |
| DA02-Q16 | Which conceptual target-reference strategy should be evaluated for module-owned records? | Avoids assuming a universal foreign key |
| DA02-Q17 | How should historical verification and review events be retained and summarized? | Establishes audit and lifecycle semantics |
| DA02-Q18 | How should orthographic systems express variety scope versus textual-tradition scope? | Prevents Quranic scope from being forced into an ordinary variety hierarchy |

These questions are decision points for future approved work. They do not authorize implementation or database design.

### 16.1 Future implementation direction — not authorized by DA02

After DA02 approval, a separately authorized task may evaluate:
1. Shared identity, variety and profile relationships.
2. Source and provenance conventions.
3. Evidence-source associations.
4. Verification and review history.
5. Record identity and versioning.
6. M7's M6 integration contract.
7. M8 evaluation and prediction ownership.
8. M9 integration result contracts.
9. M10 syntactic structures.
10. M11 textual and orthographic requirements.
11. Mapping the approved conceptual model to persistence.

Only after separate approval should implementation and migration work be planned.

The existing M2–M6 architecture should be preserved and integrated rather than rewritten simply to make every module look uniform.
## 17. Recommended Implementation Direction — Not Authorized by DA02
The following is a future architectural direction, not permission to implement it now.
A sensible sequence after DA02 approval would be:
1.	Resolve the shared identity, variety and profile model.
2.	Establish common source and provenance conventions.
3.	Confirm record identity and versioning rules.
4.	Define M7's M6 integration contract.
5.	Define M8 evaluation and prediction ownership.
6.	Design M9 integration result contracts.
7.	Research M10 syntactic structures.
8.	Establish Quranic source and orthographic requirements.
9.	Map the approved conceptual model to persistence.
10.	Only then plan implementation and migration work.
The existing M2–M6 architecture should be preserved and integrated rather than rewritten simply to make every module look uniform.
________________________________________
## 18. DA02 Acceptance Checklist

| Requirement | Acceptance condition |
|---|---|
| Shared core | Common concepts identified and justified |
| Module ownership | All eleven modules have explicit ownership boundaries |
| Existing structures | Repository evidence distinguished from proposals |
| Entity catalogue | Entities classified by owner, implementation layer and status |
| Profile scope | One primary variety and multiple supported varieties distinguished |
| Quranic scope | Quranic textual identity is not forced into an ordinary variety hierarchy |
| Relationships | Important relationships and conceptual cardinalities documented |
| Evidence sources | Evidence can cite multiple SourceReferences through an explicit association |
| Provenance | Origin, evidence and source references separated conceptually |
| Verification | Historical source and linguistic verification events distinguished |
| Review | Teacher review, research review and owner approval distinguished |
| Event history | Earlier verification and review events are preserved conceptually |
| Target references | No universal physical foreign-key strategy assumed |
| Implementation | Engine status kept separate from linguistic verification |
| Versioning | Schema, dataset, engine and profile versions distinguished |
| Text preservation | Original and normalized representations separated |
| Arabic varieties | MSA, Classical Arabic and dialectal distinctions supported conceptually |
| Orthography | Script and orthographic conventions separated |
| M5 | Reference inventories and executable engine catalogue distinguished |
| M6/M7 | StemPackage ownership and handover preserved |
| M8/M9 | Model predictions distinguished from integrated analysis |
| M10 | Syntax domain identified without inventing implementation |
| M11 | Quranic document, verse, token, textual scope and annotation preservation addressed |
| Diagrams | Shared-core, phonology, morphology, Quranic and dependency diagrams included |
| Open questions | Unresolved owner and research decisions documented |
| Scope compliance | No code, schema, model, migration or application modifications |

Passing this checklist is necessary for DA02 review, but does not itself constitute owner approval.

The final acceptance decision must be explicit.
## 19. Final Architectural Recommendation
MIZAN should adopt a shared linguistic foundation with independently owned domain extensions and explicit cross-module references.
The shared foundation should provide:
•	Language and variety identity.
•	Profiles and orthographic context.
•	Sources and source references.
•	Provenance and evidence.
•	Verification and review.
•	Stable identifiers.
•	Dataset and schema versioning.
Each module should remain responsible for its own linguistic knowledge and computational structures.
The most important boundaries are:
•	Phoneme identity versus phonetic realization.
•	Phonological knowledge versus phonotactic analysis.
•	Abstract root-pattern knowledge versus lexical entries.
•	Lexical stems versus inflected forms.
•	Reference inventories versus executable rules.
•	Linguistic facts versus model predictions.
•	Module-specific analysis versus integrated analysis.
•	Original Quranic text versus derived or normalized representations.
These boundaries allow MIZAN to become a connected linguistic research platform without sacrificing the linguistic precision required by Arabic computational morphology.
DA02 deliverable status: Architecture draft prepared. Repository evidence incorporated. Owner review and acceptance remain pending.
Scope declaration: This document proposes a conceptual architecture only. It does not authorize implementation, database redesign, migration creation, schema modification, engine modification, API changes, frontend changes, or commencement of DA03.

