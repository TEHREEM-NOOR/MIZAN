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
The shared core should provide common infrastructure for linguistic records without becoming the owner of every linguistic concept.
The following entities are architectural proposals unless explicitly marked existing.
### 3.1 Language
Status: Proposed.
Purpose: Represent a natural language independently of a particular variety or computational profile.
Conceptual attributes:
•	language_id
•	name
•	native_name
•	language_family
•	description
Relationships:
•	One Language can have multiple LanguageVarieties.
•	A LanguageVariety belongs to one Language.
For the current MIZAN scope, Arabic is the principal language.
### 3.2 LanguageVariety
Status: Proposed.
Purpose: Represent linguistic varieties and distinguish their linguistic properties.
Possible varieties include:
•	Modern Standard Arabic.
•	Classical Arabic.
•	Quranic Arabic.
•	Individual Arabic dialects.
•	Historical or archaic varieties.
Conceptual attributes:
•	variety_id
•	language_id
•	name
•	arabic_name
•	variety_type
•	historical_period
•	description
•	scope_notes
A variety is not merely a normalization setting.
For example, Quranic Arabic and Modern Standard Arabic may share many linguistic properties, but their orthographic conventions, textual sources, and grammatical evidence cannot automatically be treated as interchangeable.
### 3.3 LinguisticProfile
Status: Existing application structure; conceptual expansion proposed.
Existing evidence:
•	ProfileId
•	ProfileRef
•	ProfileDefinition
•	LinguisticProfile SQLAlchemy model
•	MSA and Quranic profile definitions
Purpose: Represent an application-facing configuration and resource scope for linguistic processing.
Conceptual attributes:
•	profile_id
•	variety_id
•	name
•	version
•	status
•	default_normalization_policy
•	resources
•	limitations
Important distinction:
A LanguageVariety is a linguistic concept. A LinguisticProfile is an application configuration and resource-selection concept.
They should not be treated as synonyms.
### 3.4 Script
Status: Proposed.
Purpose: Represent a writing system at the script level.
Possible attributes:
•	script_id
•	name
•	unicode_ranges
•	direction
•	description
Arabic script is the primary current script.
The conceptual model should not assume that every linguistic representation uses Arabic script. IPA, transliteration, and computational representations may use other writing conventions.
### 3.5 OrthographicSystem
Status: Proposed.
Purpose: Represent conventions governing written forms.
Potential attributes:
•	orthography_id
•	name
•	variety_id
•	script_id
•	diacritic_policy
•	character_policy
•	orthographic_conventions
•	description
This distinction is important because Arabic orthography is not represented adequately by a simple script label.
For example, Quranic orthographic conventions may contain signs and marks that should not be discarded by ordinary MSA normalization.
### 3.6 StableIdentifier
Status: Proposed as a conceptual capability, not necessarily a standalone table.
Purpose: Give linguistic records stable, unambiguous identities.
Existing ID examples include:
•	msa-c-...
•	msa-v-...
•	msa-seq-...
•	kb-...
•	RCL-...
•	MR-...
Recommendation:
Use identifiers that are stable within the owning domain and preserve ownership information where useful.
Do not rely on database row numbers as permanent linguistic identities.
### 3.7 Source
Status: Partially existing through SourceRef; expanded shared entity proposed.
Purpose: Identify a bibliographic or documentary source.
Potential attributes:
•	source_id
•	title
•	author
•	year
•	publisher
•	identifier
•	source_type
•	license
•	source_url
A source identifies the work from which information may originate.
It does not, by itself, identify the exact location supporting an individual claim.
### 3.8 SourceReference
Status: Existing partial structures; shared conceptual expansion proposed.
Existing evidence:
•	SourceRef
•	SourceLocator
•	DatasetProvenance
Purpose: Identify a specific location within a source.
Potential attributes:
•	source_reference_id
•	source_id
•	page
•	chapter
•	section
•	table
•	paragraph
•	url_fragment
•	locator_text
Different source types require different locator formats.
For example, a printed book may require a page and section, while an online reference inventory may require a URL, heading, and table location.
### 3.9 Provenance
Status: Existing schema; broader conceptual application proposed.
Existing structure: Provenance.
Existing fields:
•	evidence_status
•	verification
•	sources
•	notes
Existing evidence categories:
•	source_supported
•	generalization
•	profile_specific
•	hypothesis
•	engineering_assumption
Existing verification categories:
•	unverified
•	source_checked
Purpose:
Record where information came from and the evidence classification associated with it.
Provenance should be available to all important linguistic records.
### 3.10 Evidence
Status: Proposed.
Purpose: Represent the actual material supporting a linguistic claim.
Potential evidence types:
•	Published example.
•	Minimal pair.
•	Corpus attestation.
•	Quranic occurrence.
•	Dictionary entry.
•	Paradigm example.
•	Experimental observation.
•	Linguistic argument.
Conceptual attributes:
•	evidence_id
•	evidence_type
•	content
•	source_reference_id
•	profile_id
•	notes
Evidence and Provenance are related but not identical.
Provenance describes origin and evidence classification. Evidence represents the supporting material itself.
### 3.11 EvidenceStatus
Status: Existing partially through EvidenceStatus; broader conceptual separation proposed.
The current schema already provides evidence classification.
Recommendation:
Preserve the existing evidence categories as evidence classifications, rather than using them as substitutes for teacher review, source checking, or engine implementation.
### 3.12 VerificationRecord
Status: Proposed.
Purpose: Record an actual verification event.
Potential attributes:
•	verification_id
•	record_id
•	verification_type
•	reviewer
•	verification_date
•	result
•	source_reference_id
•	notes
Possible verification types:
•	Source verification.
•	Linguistic verification.
•	Transcription verification.
•	Example verification.
•	Profile-scope verification.
The existing VerificationStatus is a current status field. A future VerificationRecord would provide a history of how that status was reached.
### 3.13 ReviewRecord
Status: Proposed.
Purpose: Track human review separately from source verification.
Potential attributes:
•	review_id
•	record_id
•	reviewer_role
•	review_status
•	review_date
•	comments
•	decision
Teacher review, owner approval, and research review should be distinguishable.
### 3.14 DatasetVersion
Status: Existing partial patterns; shared conceptual expansion proposed.
Existing examples:
•	PatternInventory.dataset_id
•	PatternInventory.dataset_version
•	RootClassInventory.dataset_version
•	RuleInventory.dataset_version
Purpose: Identify a particular release of a linguistic reference dataset.
Potential attributes:
•	dataset_id
•	dataset_version
•	release_date
•	source_basis
•	change_summary
•	status
A dataset version must not be confused with an individual schema version.
### 3.15 SchemaVersion
Status: Existing in several schemas; shared policy proposed.
Examples:
•	SCHEMA_VERSION
•	REFERENCE_SCHEMA_VERSION
•	schema_version fields on linguistic records
Purpose: Identify the structural contract used to interpret a record.
Schema version changes should be managed independently from linguistic dataset releases.
### 3.16 Generic Annotation
Status: Proposed, requiring careful design.
A shared annotation envelope may provide:
•	annotation_id
•	target_record_id
•	annotation_type
•	profile_id
•	provenance
•	schema_version
However, specialized annotations should remain typed and module-owned.
For example:
•	A phonological annotation needs sound-related semantics.
•	A morphological annotation needs morphological feature structures.
•	A Quranic annotation needs verse and token references.
•	A syntactic annotation needs syntactic relations.
Recommendation: Use a shared annotation metadata envelope only where it provides real value. Do not replace specialized annotations with a universal untyped JSON object.
________________________________________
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
This section consolidates the proposed and existing entities into one ownership catalogue.
Entity or structure	Owner	Status
StrictModel	Shared foundation	Existing
SourceRef	Shared foundation	Existing
Provenance	Shared foundation	Existing
ProfileDefinition	Shared foundation	Existing
ProfileRef	Shared foundation	Existing
Language	Shared foundation	Proposed
LanguageVariety	Shared foundation	Proposed
LinguisticProfile expansion	Shared foundation	Proposed expansion
Script	Shared foundation	Proposed
OrthographicSystem	Shared foundation	Proposed
StableIdentifier capability	Shared foundation	Proposed
Source	Shared foundation	Proposed expansion
SourceReference	Shared foundation	Proposed expansion
Evidence	Shared foundation	Proposed
VerificationRecord	Shared foundation	Proposed
ReviewRecord	Shared foundation	Proposed
DatasetVersion	Shared foundation	Proposed expansion
SchemaVersion policy	Shared foundation	Existing partial; policy proposed
Generic Annotation envelope	Shared foundation	Proposed, research-needed
Concept	M1	Existing
Consonant	M2	Existing
Vowel	M2	Existing
SoundSequence	M2	Existing
Realization	M2	Existing
AllophoneRecord	M2	Existing
ContrastRecord	M2	Existing
ContrastExample	M2	Existing
PhonotacticRule	M3	Existing
Syllable	M3	Existing
SyllabifiedWord	M3	Existing
SyllableStructure	M3	Proposed
SyllableWeightClass	M3	Existing concepts; shared formalization proposed
MorphologicalProcess	M4	Proposed
Morpheme	M4	Proposed
Root	M5	Existing
RootClass	M5	Existing
PatternRecord	M5	Existing
MeasureDefinition	M5	Existing
StemTemplate	M5	Existing
RuleRecord	M5 reference inventory	Existing
LexicalEntry	M6	Existing
StoredStem	M6	Existing
CompoundInfo	M6	Existing
WordSpecifiers	M6	Existing
StemPackage	M6	Existing
GrammaticalFeature	M7	Proposed
FeatureBundle	M7	Proposed
InflectionParadigm	M7	Proposed
InflectedForm	M7	Proposed
ComputationalModel	M8	Existing model infrastructure; broader domain proposed
EvaluationDataset	M8	Proposed
EvaluationRun	M8	Proposed
EvaluationMetric	M8	Proposed
ModelPrediction	M8	Proposed
AnalysisResult	M9	Proposed
GenerationRequest	M9	Proposed
GenerationResult	M9	Proposed
OperationTrace	M9	Proposed
Sentence	M10	Proposed
ParseTree	M10	Proposed
SyntacticNode	M10	Proposed
SyntacticRelation	M10	Proposed
QuranicDocument	M11	Proposed
Surah	M11	Proposed
Ayah	M11	Proposed
QuranicToken	M11	Proposed
QuranicAnnotation	M11	Proposed
RecitationMetadata	M11	Proposed
TextVariant	M11	Proposed
The catalogue describes conceptual ownership. It does not prescribe immediate creation of all listed structures.
________________________________________
## 6. Entity Relationships and Cardinality
### 6.1 Shared-core relationships
Relationship	Cardinality	Meaning
Language → LanguageVariety	1	One language has multiple varieties
LanguageVariety → LinguisticProfile	1	A variety may be supported by multiple application profiles
Script → OrthographicSystem	1	A script may have multiple orthographic conventions
LanguageVariety → OrthographicSystem	1	A variety may use one or more orthographic systems
Source → SourceReference	1	A source has multiple specific locations
LinguisticRecord → Provenance	1:1 conceptual	A record carries its provenance
LinguisticRecord → Evidence	1	A record may have multiple supporting items
LinguisticRecord → VerificationRecord	1	A record may be verified multiple times
LinguisticRecord → ReviewRecord	1	A record may undergo multiple reviews
Dataset → DatasetVersion	1	A dataset may have multiple releases
The proposed LinguisticRecord in this table is a conceptual umbrella, not an existing universal base class or table.
### 6.2 Phonology relationships
Relationship	Cardinality	Meaning
Sound inventory → Consonant	1	Inventory contains consonant records
Sound inventory → Vowel	1	Inventory contains vowel records
Phoneme → Realization	1	A phoneme may have multiple realizations
Phoneme → AllophoneRecord	1	A phoneme may have multiple associated variants
ContrastRecord → ContrastExample	1	A contrast may have supporting examples
Sound → SoundSequence	N conceptually	A sound sequence contains references to sound records
Concept → Sound	N	A concept may use sounds as examples
These relationships describe conceptual ownership. Existing schemas may encode some of them using IDs and lists rather than database foreign keys.
### 6.3 Morphology relationships
Relationship	Cardinality	Meaning
Root → RootClass	N conceptually	Root classifications may involve multiple properties
Root → DerivedStem	1	A root-pattern process may produce multiple derived stems
Pattern → Template	1	A pattern may have multiple stem templates
Pattern → Rule	N	A pattern may be affected by multiple rules
LexicalEntry → StoredStem	1	An entry owns its concrete stems
LexicalEntry → CompoundInfo	0:1	A compound entry may have compound information
LexicalEntry → LexicalRelation	1	An entry may have lexical relationships
LexicalEntry → StemPackage	1 over executions	Different requests may produce different packages
StemPackage → InflectionRequest	1 over executions	A selected stem may be used in multiple inflection requests
InflectionRequest → InflectedForm	1	A request may generate multiple forms
Important: A StemPackage is a computational handover contract, not necessarily a persistent linguistic entity.
### 6.4 Analysis and syntax relationships
Relationship	Cardinality	Meaning
Text → Token	1	Text contains token occurrences
Token → AnalysisResult	1	A token may have multiple analyses
AnalysisResult → AlternativeAnalysis	1	An analysis may contain alternatives
AnalysisResult → OperationTrace	1	Analysis may include processing steps
Sentence → ParseTree	1	A sentence may have multiple candidate parses
ParseTree → SyntacticNode	1	A parse tree contains nodes
SyntacticNode → SyntacticRelation	1	A node may participate in multiple relations
### 6.5 Quranic relationships
Relationship	Cardinality	Meaning
QuranicDocument → Surah	1	Document contains surahs
Surah → Ayah	1	Surah contains verses
Ayah → QuranicToken	1	Verse contains token occurrences
QuranicToken → QuranicOrthographicForm	1 conceptually	Token may have distinct representation records
QuranicToken → QuranicAnnotation	1	Token may receive multiple annotations
Ayah → TextVariant	1	Verse may have documented textual variants
QuranicAnnotation → SourceReference	N:1 or N	Annotation may cite one or multiple sources
The exact representation of Quranic source traditions, variants and recitation metadata requires dedicated linguistic research.
________________________________________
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
    LANGUAGE_VARIETY ||--o{ LINGUISTIC_PROFILE : configured_by
    SCRIPT ||--o{ ORTHOGRAPHIC_SYSTEM : supports
    LANGUAGE_VARIETY ||--o{ ORTHOGRAPHIC_SYSTEM : uses

    SOURCE ||--o{ SOURCE_REFERENCE : contains
    LINGUISTIC_RECORD ||--|| PROVENANCE : carries
    LINGUISTIC_RECORD ||--o{ EVIDENCE : supported_by
    LINGUISTIC_RECORD ||--o{ VERIFICATION_RECORD : verified_through
    LINGUISTIC_RECORD ||--o{ REVIEW_RECORD : reviewed_through

    DATASET ||--o{ DATASET_VERSION : released_as
```
LINGUISTIC_RECORD is a conceptual abstraction. The diagram does not require a single physical supertable.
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
This is one of the most important parts of the architecture.
### 9.1 Four independent questions
Every important linguistic record should make it possible to answer:
Question	Concept
Where did this information originate?	Source and Provenance
What supports this claim?	Evidence
Has the claim been checked or reviewed?	VerificationRecord and ReviewRecord
Is it implemented computationally?	Engine or implementation status
These questions must not be answered by one universal status field.
### 9.2 Existing versus proposed
Existing:
•	SourceRef
•	Provenance
•	EvidenceStatus
•	VerificationStatus
•	ReferenceStatus
•	Source locators in M5 reference data
Proposed:
•	Evidence records as independently addressable entities.
•	Verification history.
•	Review history.
•	Unified source registry.
•	Cross-domain provenance policy.
### 9.3 Recommended conceptual flow
```mermaid
flowchart TD
    S["Source"]
    SR["SourceReference"]
    C["Linguistic Claim"]
    E["Evidence"]
    P["Provenance"]
    V["VerificationRecord"]
    R["ReviewRecord"]
    I["Implementation Status"]

    S --> SR
    SR --> E
    E --> C
    SR --> P
    C --> P
    C --> V
    C --> R
    C --> I
```
### 9.4 Example
Suppose MIZAN contains a claim about an Arabic phonological contrast.
The record should distinguish:
•	The two phoneme IDs.
•	The claim that they contrast.
•	The example words.
•	The source supporting those examples.
•	Whether the examples were checked.
•	Whether a teacher reviewed the claim.
•	Whether the contrast is supported in the relevant profile.
•	Whether a computational comparison is available.
A computed feature difference must not automatically establish the contrast.
### 9.5 Five-dimensional M5 precedent
The existing M5 ReferenceStatus provides a particularly useful precedent:
•	Source verification.
•	Owner-scope approval.
•	Teacher review.
•	Transcription certainty.
•	Engine implementation.
These should remain independent dimensions.
DA02 recommends generalizing the principle, not necessarily copying the exact M5 field names into every module.
________________________________________
## 10. Language Variety, Script and Orthography
### 10.1 Distinctions
The architecture should distinguish:
•	Language.
•	LanguageVariety.
•	LinguisticProfile.
•	Script.
•	OrthographicSystem.
•	OrthographicForm.
•	NormalizationPolicy.
These are related but not interchangeable.
### 10.2 Example conceptual structure
Concept	Example
Language	Arabic
LanguageVariety	Modern Standard Arabic
LanguageVariety	Quranic Arabic
LinguisticProfile	msa
LinguisticProfile	quranic
Script	Arabic script
OrthographicSystem	MSA orthographic conventions
OrthographicSystem	Quranic orthographic conventions
NormalizationPolicy	none or a future explicit policy
### 10.3 Normalization principles
The architecture should retain:
1.	Original input.
2.	Selected profile.
3.	Selected normalization policy.
4.	Normalized representation, if any.
5.	Transformation history.
6.	Unresolved anomalies.
7.	Character offsets and offset convention.
The current M2 processing architecture already preserves original and normalized text separately.
The M5 FormValue design provides an additional precedent through explicit source and normalized forms plus replayable differences.
### 10.4 Arabic Unicode
The architecture must account for:
•	Arabic base letters.
•	Combining marks.
•	Diacritics.
•	Shadda.
•	Sukun.
•	Quranic-specific marks.
•	Unicode normalization.
•	Presentation forms.
•	Directionality controls.
•	Original character sequence.
•	Offset interpretation.
Unicode normalization must not be confused with linguistic normalization.
A string may be Unicode-normalized without being linguistically normalized, and vice versa.
________________________________________
## 11. Quranic Data Preservation
The Quranic module requires additional preservation constraints.
### 11.1 Original text is authoritative
The original text obtained from an approved source must be preserved without silent modification.
A normalized or search-friendly representation, if needed, should be stored separately and linked to the original.
### 11.2 Separate textual layers
The proposed design should distinguish:
1.	Original Quranic document.
2.	Surah and ayah structure.
3.	Original token text.
4.	Orthographic representation.
5.	Diacritic and Quranic sign information.
6.	Linguistic annotation.
7.	Recitation-related metadata.
8.	Textual variants and source information.
### 11.3 Annotation provenance
Every Quranic annotation should be traceable to:
•	The target verse or token.
•	The annotation source.
•	The annotator or process.
•	The profile and annotation scheme.
•	Verification and review state.
•	Schema or dataset version.
### 11.4 Licensing and source selection
The current Quranic profile documentation indicates that a textual source has not yet been selected and licensing has not been checked.
This remains an explicit open question.
No Quranic corpus should be integrated until the owner approves its source, license, textual conventions and permitted use.
________________________________________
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
The following questions should remain open rather than being resolved through assumptions.
ID	Question	Why it matters
DA02-Q01	Should Language and LanguageVariety be persisted as independent records?	Determines the formal linguistic identity model
DA02-Q02	Can existing ProfileDefinition be linked to LanguageVariety without breaking its current contract?	Connects application profiles with linguistic identity
DA02-Q03	Should SourceRef be expanded or should a dedicated Source registry be introduced?	Prevents fragmented source metadata
DA02-Q04	What exact review roles and approval states are required?	Supports teacher, owner and research verification
DA02-Q05	Should Evidence be a separate entity or remain embedded for selected record types?	Affects traceability and reuse
DA02-Q06	What is the authoritative identifier policy across all modules?	Ensures stable cross-module references
DA02-Q07	How should M5's reference inventories relate to its executable measure catalogue?	Prevents reference/engine confusion
DA02-Q08	What is the final M6-to-M7 feature and stem contract?	M7 has not started
DA02-Q09	What evaluation dataset and prediction-history model does M8 require?	Defines model research and reproducibility
DA02-Q10	What should M9 preserve as a persistent result versus transient execution output?	Controls result storage
DA02-Q11	Which syntactic theories and annotation conventions will M10 support?	Prevents premature syntax modelling
DA02-Q12	Which Quranic textual source and license will M11 use?	Essential for lawful and accurate data acquisition
DA02-Q13	Which Quranic orthographic and recitation conventions must be represented?	Determines M11-specific structures
DA02-Q14	How should M1 concepts link to M2–M11 domain records?	Establishes cross-module knowledge relationships
DA02-Q15	Should a generic annotation envelope be introduced, or should domain-specific annotations remain fully independent?	Avoids unnecessary abstraction
These questions are not blockers to the conceptual design. They are decision points for future approved work.
________________________________________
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
Requirement	Acceptance condition
Shared core	Common concepts identified and justified
Module ownership	All eleven modules have explicit ownership boundaries
Existing structures	Actual repository structures distinguished from proposals
Entity catalogue	Major entities classified by owner and status
Relationships	Important relationships and cardinalities documented
Cross-module dependencies	Data flow and module consumption described
Provenance	Origin, evidence and source references separated
Verification	Source checking, teacher review and owner approval distinguished
Implementation	Engine status kept separate from linguistic verification
Versioning	Schema, dataset, engine and profile versions distinguished
Text preservation	Original and normalized representations separated
Arabic language varieties	MSA, Classical, Quranic and dialectal distinctions supported conceptually
Orthography	Script and orthographic conventions separated
M5	Reference inventories and executable engine catalogue distinguished
M6/M7	StemPackage ownership and handover preserved
M8/M9	Model predictions distinguished from integrated analysis
M10	Syntax domain identified without inventing implementation
M11	Quranic source and annotation preservation addressed
Diagrams	Shared-core, phonology, morphology, Quranic and dependency diagrams included
Open questions	Unresolved matters documented
Scope compliance	No code, schema, model, migration or application modifications
________________________________________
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

