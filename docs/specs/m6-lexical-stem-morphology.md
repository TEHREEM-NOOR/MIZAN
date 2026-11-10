# M6: Lexical/Stem-Based Morphology Lab — Linguistic Research, Requirements and Architecture

> **MIZAN (ميزان) — Arabic Linguistics & Computational Morphology Workbench**  
> *Tagline: Understanding Arabic Through Linguistic Structure and Computation.*  
> **Milestone**: M6 — Lexical/Stem-Based Morphology Lab  
> **Task**: M6-T01 — Linguistic Research, Requirements and Architecture  
> **Status**: IMPLEMENTED AND DOCUMENTED — Approved; implemented in M6-T02 to M6-T04; finalized in M6-T05 (see section 13)  
> **Variety**: Modern Standard Arabic (MSA)  
> **Design Stance**: Research & Architecture only. No engine or frontend implementation. No M5 modifications.

---

## Executive Summary

Milestone M6 establishes the **Lexical/Stem-Based Morphology Lab** (Module 6: `lexicon`, المعجم). In contrast to the pure root-and-pattern engine developed in Milestone M5 (which models abstract root-template intersections and non-concatenative derivation), M6 grounds morphological computation in **attested lexical entries, stored stems, allostemic variants, and grammar-lexis relations (word-specifiers)**.

This specification draws primarily upon two foundational chapters in *Arabic Computational Morphology: Knowledge-based and Empirical Methods* (Soudi, van den Bosch, and Neumann, eds., Springer, 2007):
1. **Chapter 6**: Violetta Cavalli-Sforza and Abdelhadi Soudi, *"Arabic Computational Morphology: A Trade-off Between Multiple Operations and Multiple Stems"* (pp. 89–114).
2. **Chapter 7**: Joseph Dichy and Ali Farghaly, *"Grammar-Lexis Relations in the Computational Morphology of Arabic"* (pp. 115–140).

The research demonstrates that a pure root-and-pattern approach cannot serve as the sole foundation of an Arabic computational lexicon because:
- Over 95% of mathematically possible root-pattern combinations represent non-attested lexical gaps (Dichy & Farghaly 2007, p. 130).
- Roots and patterns are morphological abstractions that lack syntactic categories (parts of speech), subcategorization frames, gender, transitivity, and inflectional classes; these properties inhere strictly in **stems** (Dichy & Farghaly 2007, p. 122).
- Non-derived nouns, foreign borrowings, and proper names (Type 2 stems, e.g. *fīziyāʾ* فيزياء, *tilīfūn* تليفون, *ʾIsmāʿīl* إسماعيل) lack triliteral/quadriliteral roots and cannot be generated via root-pattern interdigitation (Dichy & Farghaly 2007, p. 125).
- Arabic broken plurals and verbal apophony exhibit high allomorphy and idiosyncratic distribution that cannot be reliably predicted by rule alone, requiring lexically recorded stems and allomorph substitutions (Cavalli-Sforza & Soudi 2007, pp. 94–95, 102–104).
- Morphological compound entries (e.g. *SuHufiyy* صحفي, *madrasah* مدرسة, *maktabah* مكتبة) involve lexicalized affixes (*nisba*, feminine *-at*) undergoing "lexical freezing" (*figement lexical*) that must be stored as distinct lexical entries (Dichy & Farghaly 2007, pp. 132–134).

M6 formalizes the **Word-Formatives Grammar (WFG)**, separating lexical stem storage and stem-level morphophonology from downstream inflectional spell-out (M7), while linking back to M5 roots and measures for etymological and derivational clustering.

---

## 1. M6 Linguistic Research Report

This section investigates and answers the ten mandated linguistic research questions, grounded strictly in Chapters 6 and 7 of the primary reference.

### 1.1 What Lexical/Stem-Based Morphology Means

In theoretical linguistics, traditional morphological analysis decomposes words into minimal meaningful linear strings delimited by morpheme boundaries (`+`). This concatenative Item-and-Arrangement model breaks down in Semitic languages like Arabic due to non-concatenative root-and-pattern interdigitation, infixes, and complex morphophonemic processes (Cavalli-Sforza & Soudi 2007, p. 89; Dichy & Farghaly 2007, pp. 117–118).

**Lexical/Stem-Based Morphology** is a computational and theoretical framework that resolves this challenge by adopting the principles of **Lexeme-Based Morphology (LBM)** (Aronoff 1994; Beard 1995) and the **Separation Hypothesis** (Cavalli-Sforza & Soudi 2007, pp. 89–90; Dichy & Farghaly 2007, pp. 120–123).

Under this approach:
1. **Priority of Stems**: The stem—the pronounceable, category-bearing base of a word—is treated as the primary grammatical unit upon which inflection operates.
2. **The Separation Hypothesis**: Morphological derivation (the creation of stems and lexical entries) is strictly separated from inflectional spell-out (the attachment of inflectional affixes). 
3. **Linearization (Making Arabic Concatenative)**: By computing or retrieving the correct stem first, downstream inflectional affixation becomes concatenative (Cavalli-Sforza & Soudi 2007, p. 90). The non-concatenative complexities of Arabic are encapsulated at the stem level.
4. **Elimination of the Neo-Leibnitzian Fallacy**: Traditional computational morphology often posited that any pattern (*wazn*) could apply to any root to generate valid words—a concept critiqued by Dichy (1993) and Dichy & Farghaly (2007, p. 119) as a "neo-Leibnitzian myth". In reality, the Arabic lexicon is constrained: a stem-based lexicon records attested lexical items, eliminating millions of non-existent "virtual" forms.

### 1.2 What Constitutes a Lexical Entry

In a rigorous Arabic computational lexicon, a **lexical entry** is an autonomous lexical sign comprising phonological, orthographic, morphological, syntactic, and semantic specifications.

According to Dichy & Farghaly (2007, pp. 124–125, 132–134), Arabic lexical entries are partitioned into two fundamental structural classes:

#### 1.2.1 Simple Lexical Entries
A simple lexical entry is one where the citation headword (or lemma) **coincides directly with the lexical stem (nucleus formative)** without frozen affixes (Dichy & Farghaly 2007, p. 133).
- *Example*: *maktab* مَكْتَب ("office", "bureau").
- When inserted into a complex word-form, it serves directly as the nucleus: e.g., *wa-bi-maktab-i-nā* وَبِمَكْتَبِنَا ("and by our office").

#### 1.2.2 Morphological Compound Entries (*Figement Lexical*)
A morphological compound entry represents a **non-compositional lexicalized combination** of a lexical nucleus with an extension formative (typically an affix) that has undergone **lexical freezing** (*figement lexical*) (Dichy 1997, 2003; Dichy & Farghaly 2007, pp. 132–134).
- Although it contains an affixal morpheme, it functions syntactically, semantically, and lexicographically as an independent, non-decomposable lexical entry.
- *Example 1: Relative Adjective / Nisba Freezing*:
  - *SuHufiyy* صُحُفِيّ ("journalist"). This does not merely mean "pertaining to sheets"; it is a specialized lexical nomination.
  - The stem is *SuHuf* صُحُف ("sheets", "papers", root `S-H-f`, pattern `CuCuC`).
  - The frozen suffix is `+iy~` (يَاء النِّسْبَة *yāʾ al-nisba*).
  - It inflects as an independent noun: *wa-bi-SuHufiyy-i-nā* وَبِصُحُفِيِّنَا ("and by our journalist").
  - Historical parallel: *kutubiyy* كُتُبِيّ ("bookseller/librarian", attested since the 2nd century AH / 8th century CE; Dichy & Farghaly 2007, p. 133).
- *Example 2: Feminine Suffix Freezing with Lexical Split*:
  - *jāmiʿah* جَامِعَة ("university", distinct from *jāmiʿ* جَامِع "mosque"). 
  - Analysable either as a frozen morphological compound (*jāmiʿ+ah*, meaning "university", taking sound feminine plural *jāmiʿāt* جَامِعَات or archaic broken plural *jawāmiʿ* جَوَامِع) or as the productive feminine active participle of *jamaʿa* جَمَعَ (*jāmiʿ+at*, "she who collects/compiles"). DIINAR.1 mandates encoding these as distinct lexical entries with distinct grammar-lexis specifiers (Dichy & Farghaly 2007, p. 133). Note: *jāmiʿ* جَامِع ("mosque") is an independent masculine noun taking broken plural *jawāmiʿ* جَوَامِع; it is a separate lexical headword from *jāmiʿah*.
- *Example 3: Broken Plural Pre-emption in Compounds*:
  - *madrasah* مَدْرَسَة ("school", stem *madras* + `+ah`) takes the broken plural *madāris* مَدَارِس.
  - *maktabah* مَكْتَبَة ("library", stem *maktab* + `+ah`) takes the sound feminine plural *maktabāt* مَكْتَبَات, because the expected broken plural *makātib* مَكَاتِب is already lexically assigned to the simple entry *maktab* مَكْتَب ("office") (Dichy & Farghaly 2007, pp. 134–135).
- *Example 4: Proper Names with Frozen Proclitics*:
  - Proper nouns such as *al-Kuwayt* الكُوَيْت ("Kuwait"), where the definite article *al-* is an inseparable, lexicalized part of the entry (Dichy & Farghaly 2007, p. 134).

#### 1.2.3 Stem Typology (Type 1 vs Type 2)
Dichy (1984) and Dichy & Farghaly (2007, pp. 124–125) classify Arabic stems into:
- **Type 1 Stems**: Major lexical categories (verbs, deverbals, derived nouns/adjectives) that can be formally represented as the intersection of an ordered consonantal **ROOT** (3-C or 4-C) and a **PATTERN** (syllabic template with root radicals and affixes). Type 1 stems include **all verbs and all deverbals** in the Arabic language.
- **Type 2 Stems**: Stems that **cannot** be represented in terms of root and pattern. This category consists **exclusively of nouns** (foreign loanwords, proper names, scientific terms). There are **no verbs and no particles in Type 2 stems** (particles are grammatical morphemes/particles, not Type 2 nouns). Examples: *ʾIsmāʿīl* إِسْمَاعِيل ("Ishmael"), *fīziyāʾ* فِيزْيَاء ("physics"), *tilīfūn* تِلِيفُون ("telephone").

### 1.3 How Lemmas and Stored Stems are Represented

#### 1.3.1 Lemma vs Lexeme vs Stem
- **Lexeme**: The abstract lexical unit representing a core semantic meaning and syntactic category, encompassing all its inflected forms (Aronoff 1994; Cavalli-Sforza & Soudi 2007, p. 90; Dichy & Farghaly 2007, p. 120). E.g. the verbal lexeme `{KATAB}` encompasses *kataba*, *yaktubu*, *katabnā*, etc.
- **Lemma**: The standardized conventional citation form (headword) used in lexicography:
  - For Arabic verbs: the 3rd person masculine singular perfective active form (e.g., كَتَبَ *kataba*).
  - For Arabic nouns/adjectives: the singular indefinite nominative form (e.g., كِتَاب *kitāb*).
- **Stem (Nucleus Formative, NF)**: The concrete phonological/orthographic base to which inflectional affixes (prefixes, suffixes) attach to yield actual surface word-forms (Farghaly 1987, 1994; Dichy & Farghaly 2007, p. 124). E.g., for *kataba*, the perfective active stem is *katab* كَتَبْ; for *yaktubu*, the imperfective active stem is *ktub* كْتُبْ.

#### 1.3.2 Representation of Stored Stems
Following Cavalli-Sforza & Soudi (2007, pp. 95–108) and Dichy & Farghaly (2007, p. 123), stems are stored in the lexical database with their associated morphosyntactic features:
1. **Verb Stem Paradigms**: A verbal lexical entry is associated with its principal stem forms:
   - Perfective active stem (e.g., *katab*)
   - Imperfective active stem (e.g., *ktub*)
   - Imperative stem (e.g., *ktub*)
   - Passive perfective stem (e.g., *kutib*)
   - Passive imperfective stem (e.g., *ktab*)
   *(Cf. SYSTRAN monolingual dictionary entry format in Figure 7.1, p. 123: `[perfect=zaraʿa], [imperfect=yazraʿu], [imperative=ʾizraʿ], [passperf=zuriʿa], [passimperf=yuzraʿu]`)*.
2. **Noun Allostem Inventory (The Multiple-Stem Approach)**:
   - Regular sound nouns store a single base stem (*mudarris* مُدَرِّس) with a flag for sound plural type (`SP_UN` for masculine *-ūna*, `SP_AT` for feminine *-āt*).
   - Broken plural nouns store an **inventory of two stems labeled by Number**:
     - Base / Singular-Dual Allostem: e.g., *rajul* رَجُل
     - Broken Plural Allostem (`BPSTEM`): e.g., *rijāl* رِجَال (Cavalli-Sforza & Soudi 2007, pp. 103, 107–108).

### 1.4 How Lexical Information Differs from Morphological Information

The boundary between lexis and morphology is governed by **predictability and systematicity** (Cavalli-Sforza & Soudi 2007, p. 90; Dichy & Farghaly 2007, p. 122):

| Dimension | Lexical Information (Stored in Lexicon) | Morphological Information (Computed by Rules) |
|---|---|---|
| **Predictability** | Idiosyncratic, irregular, non-predictable by general rule. | Systematic, regular, rule-governed across broad classes. |
| **Syntactic Category** | Part of speech (Noun, Verb, Adjective, Particle) belongs strictly to the lexical entry / stem. Roots and patterns have NO syntactic category. | Category preservation or derivation rules applying to stems. |
| **Subcategorization & Argument Structure** | Transitivity, intransitivity, required prepositions (e.g. *ʾaHāTa bi-* أَحَاطَ بِـ), human/non-human complement restrictions. | Application of morphosyntactic agreement rules based on argument features. |
| **Nominal Number Classes** | Whether a noun takes a broken plural, and which specific broken plural pattern it selects (e.g. *wazn* -> *ʾawzān*; *kalb* -> *kilāb*). | Regular dual suffixation (`-ān/-ayn`) and regular sound plural inflection (`-ūna/-īna`, `-āt`). |
| **Verbal Apophony (Form I)** | The stem vowel ($V_2$) of Form I imperfective stems (`u`, `i`, or `a`) cannot be reliably predicted and must be lexically stored (`IMPV`). | Regular prefixes (`ʾa-`, `ta-`, `ya-`, `na-`) and suffixes (`-ta`, `-tum`, `-na`) across all verbal forms. |
| **Declension Class** | Diptote status (*mamnūʿ min al-Sarf*) must be marked on the lexical entry. | Case suffixation rules (nominative *-u*, accusative *-a*, genitive *-i* / *-a* for diptotes). |

### 1.5 How Stem Variants are Represented

Stems in Arabic undergo both systematic morphophonological variation and lexically conditioned suppletion. Cavalli-Sforza & Soudi (2007, pp. 92–95) and Dichy & Farghaly (2007, pp. 134–135) document three primary mechanisms for representing stem variants:

#### 1.5.1 Hollow Verb Stem Alternation (Weak Middle Radical)
Hollow verbs exhibit two systematic stems in both perfective and imperfective aspects:
1. **Long Stem**: Used before vocalic suffixes (3rd person singular, dual, and 3rd plural masculine). Characterized by a long medial vowel or glide (e.g., *zār-*, *nām-*, *bāʿ-*, *hāb-*).
2. **Short Stem**: Used before consonantal suffixes (1st and 2nd persons, and 3rd plural feminine). The medial glide elides and the preceding short vowel alternates (e.g., *zur-*, *nim-*, *biʿ-*, *hib-*).

Cavalli-Sforza & Soudi (2007, p. 92) classify hollow verbs into four classes:
- **Class 1 ($CawaC$)**: Perfective stems $CuC$ / $CuwC$; Imperfective stems $CuC$ / $CuwC$.  
  *Example*: زَارَ *zāra* (root `z-w-r`): Perf short *zur-* (*zurtu* زُرْتُ) / long *zār-* (*zārat* زَارَتْ); Imperf short *zur-* (*yazurna* يَزُرْنَ) / long *zūwr-* (*yazūru* يَزُورُ).
- **Class 2 ($CawiC$)**: Perfective stems $CiC$ / $CaAC$; Imperfective stems $CaC$ / $CaAC$.  
  *Example*: نَامَ *nāma* (root `n-w-m`): Perf short *nim-* (*nimtu* نِمْتُ) / long *nām-* (*nāmat* نَامَتْ); Imperf short *nam-* (*yanamna* يَنَمْنَ) / long *nām-* (*yanāmu* يَنَامُ).
- **Class 3 ($CayaC$)**: Perfective stems $CiC$ / $CaAC$; Imperfective stems $CiC$ / $CiyC$.  
  *Example*: بَاعَ *bāʿa* (root `b-y-ʿ`): Perf short *biʿ-* (*biʿtu* بِعْتُ) / long *bāʿ-* (*bāʿat* بَاعَتْ); Imperf short *biʿ-* (*yabiʿna* يَبِعْنَ) / long *biyʿ-* (*yabīʿu* يَبِيعُ).
- **Class 4 ($CayiC$)**: Perfective stems $CiC$ / $CaAC$; Imperfective stems $CaC$ / $CaAC$.  
  *Example*: هَابَ *hāba* (root `h-y-b`): Perf short *hib-* (*hibtu* هِبْتُ) / long *hāb-* (*hābat* هَابَتْ); Imperf short *hab-* (*yahabna* يَهَبْنَ) / long *hāb-* (*yahābu* يَهَابُ).

*Optimization Note*: Classes 2 and 4 can be merged in generative morphology because their perfective and imperfective stem alternations are identical (p. 92).

#### 1.5.2 Form I Verbal Apophony ($V_2$ Alternation)
In Form I strong verbs, the active perfective stem vowel ($V_2$) alternates with the imperfective stem vowel in an irregular manner (Cavalli-Sforza & Soudi 2007, pp. 94–95):
- *kataba* -> *yaktubu* (perf `a` -> imperf `u`)
- *jalasa* -> *yajlisu* (perf `a` -> imperf `i`)
- *fataHa* -> *yaftaHu* (perf `a` -> imperf `a`)
- *fariHa* -> *yafraHu* (perf `i` -> imperf `a`)
- *Hasiba* -> *yaHsibu* or *yaHsabu* (perf `i` -> imperf `i` or `a`)
- *karuma* -> *yakrumu* (perf `u` -> imperf `u`)

Because this alternation cannot be reliably deduced from phonological context alone, the lexical entry must store the imperfective vowel feature (`IMPV = u | i | a`).

#### 1.5.3 Broken Plural Allostems
Because the mapping between singular noun patterns and broken plural patterns is highly allomorphic (over 27 patterns, ranging from 2 to 5 rival plurals per singular pattern; see Levy 1971 / Table 6.4, pp. 103–104), M6 models broken plurals via **allostem substitution** (`BPSTEM`):
- Singular / Dual stem: *rajul* رَجُل
- Plural allostem: *rijāl* رِجَال
Inflectional affixes then apply directly to the selected allostem.

### 1.6 How Morphological Operations Apply to Stored Stems

Morphological operations apply to stored stems according to the **Word-Formatives Grammar (WFG)** (Dichy 1987, 1990; Dichy & Farghaly 2007, pp. 126–134) and the **Two-Stage Linearization Model** (Cavalli-Sforza & Soudi 2007, pp. 95–101).

#### 1.6.1 Structure of the Arabic Word-Form
Every standard Arabic word-form comprises **one lexical nucleus and one only**, flanked by extension formatives (Dichy & Farghaly 2007, p. 124, 126):

```
## PCL # PRF + Stem(NF) + SUF # ECL ##
```

Where:
- `##` = Word boundary
- `#` = Clitic boundary
- `+` = Affix boundary
- `NF` = **Nucleus Formative** (the lexical stem, e.g. *qaAbil* قَابِل)
- `aEF` = **Ante-positioned Extension Formatives**:
  - `PCL` (Proclitics): conjunctions (*wa-*, *fa-*), prepositions (*bi-*, *li-*, *ka-*), future particle (*sa-*), definite article (*ʾal-*).
  - `PRF` (Prefixes): imperfective subject prefixes (*ʾa-*, *ta-*, *ya-*, *na-*).
- `pEF` = **Post-positioned Extension Formatives**:
  - `SUF` (Suffixes): verbal subject/mood suffixes (*-tu*, *-at*, *-ū*, *-na*), nominal dual/plural suffixes, case endings, feminine *-at*.
  - `ECL` (Enclitics): direct object pronouns on verbs, possessive pronouns on nouns, prepositional object pronouns.

#### 1.6.2 The Two-Stage Linearization Process
In the generation model formulated by Cavalli-Sforza & Soudi (2007, pp. 95–101):
1. **Stage 1 (`GEN STEM`)**: The Feature Structure (FS) of the desired word traverses the Morphological Form Hierarchy (MFH).
   - If the node specifies an allomorph (e.g. `BPSTEM`), the alternate stem is retrieved from the lexicon.
   - If the stem requires morphophonological adaptation (e.g. hollow verb short stem rule), transformational infix/vowel operators modify the base stem (e.g. *zawar* -> *zur*).
   - The computed stem is temporarily bound to the lexical stem slot.
2. **Stage 2 (`GEN PSFIX`)**: The MFH is traversed a second time with `GEN PSFIX`.
   - Inflectional prefixes (`+P`) and suffixes (`+S`) are attached to the computed stem.
   - Example: stem *nim* + suffix *tu* -> *nimtu* نِمْتُ ("I slept").

### 1.7 How Irregular and Exceptional Lexical Entries are Represented

Arabic lexical entries exhibit multiple classes of irregularities that must be explicitly encoded in the lexicon:

1. **Defective Conjugation Paradigms**:
   - Stative verbs (e.g. *Hasuna* حَسُنَ "to be good", Form IX *iHmarr* اِحْمَرَّ "to turn red") lack passive paradigms.
   - Verbs lacking imperative forms or specific tenses (e.g. defective verbs *laysa* لَيْسَ, *kāda* كَادَ).
   - In M6, these are encoded via **paradigm restriction w-specifiers** (Dichy & Farghaly 2007, p. 134).
2. **Diptotes (*Al-Mamnuwʿ mina AlS-Sarf* مَمْنُوع مِنَ الصَّرْف)**:
   - Nouns and adjectives that reject nunation (*tanwīn*) and take an open vowel (*fatHa* `-a`) in the genitive indefinite state (e.g. *masājid* مَسَاجِد, *ʾaHmad* أَحْمَد).
   - Governed by the WFG rule: `Stem = diptote ==> SUF = {u, a, i}` where `/i/` is restricted to construct state (*iDAfa*) or definite state with *ʾal-* (Dichy & Farghaly 2007, p. 132).
3. **Plural Asymmetry and Defective Plurals**:
   - Nouns with broken plurals often strictly exclude sound masculine plural suffixes: `Noun with broken plural =/=> SUF = {+ūna, +īna}` (Dichy & Farghaly 2007, p. 132).
   - Pluralia tantum (nouns with only plural forms, e.g. *nafs* -> *ʾanfus* vs collective terms).
   - Suppletive plurals: e.g. *marʾah* اِمْرَأَة ("woman") -> plural *nisāʾ* نِسَاء; *fam* فَم ("mouth") -> plural *ʾafwāh* أَفْوَاه. Stored directly as allostems in the lexical entry.
4. **Doubly Weak Verbs**:
   - Verbs with two weak radicals:
     - Assimilated + Defective (*lafif mafruwq* لَفِيف مَفْرُوق, e.g. *waqā* وَقَى, root `w-q-y`).
     - Hollow + Defective (*lafif maqruwn* لَفِيف مَقْرُون, e.g. *Hawayā* حَوَى, root `H-w-y`).
   - Subject to dual stem reductions (e.g. imperative 2nd sing masc of *waqā* is a single letter: قِ *qi* "protect!").
5. **Irregular Forms Lexicon**:
   - Highly exceptional lexical items bypass transformational rules via an **Irregular Forms Table** indexed by form name and lemma (Cavalli-Sforza & Soudi 2007, p. 97).

### 1.8 How Lexical Information Relates to Inflectional Morphology

Lexical entries constrain downstream inflectional morphology through **Grammar-Lexis Word-Specifiers (w-specifiers)** and **Rules of Referral** (Cavalli-Sforza & Soudi 2007, pp. 93–94; Dichy & Farghaly 2007, pp. 126–134).

#### 1.8.1 Word-Specifiers (w-specifiers)
Dichy & Farghaly (2007, pp. 126–134) define w-specifiers as morphosyntactic and semantic feature sets attached to lexical entries that govern their insertion into word-forms.

Relations in the Word-Formatives Grammar operate under three logical operators:
1. $\Rightarrow$ **Entails** (*détermine*)
2. $\not\Rightarrow$ **Excludes** (*exclut*)
3. $\ast\ast$ **Admits / Is compatible with** (*est compatible avec* / used in recognition under ambiguity)

These operators govern three relational axes within the word-form:
1. **$NF \leftrightarrow EF$ Rules**:
   - `PCL = Prep ==> NF = Noun` (A preposition proclitic entails a nominal nucleus).
   - `Stem = diptote ==> SUF = {u, a, i}` (Diptote stems restrict case endings).
   - `Verb = Intransitive =/=> ECL = Object_Pronoun` (Intransitive verbs exclude complement clitics).
   - `Verb = Non_Human_Complement_Only =/=> ECL = {-hum, -ki}` (Verbs requiring non-human objects exclude human enclitics).
2. **$EF \leftrightarrow EF$ Rules**:
   - `PCL = Prep {bi#, li#} ==> SUF = {+i, +in, +a, +n, +iyna, +iy, +ayni, +ay}` (Preposition entails genitive case suffixation).
3. **$NF - NF$ Internal Derivation Links**:
   - Singular $\leftrightarrow$ Broken Plural links (*kitāb* $\leftrightarrow$ *kutub*).
   - Form I Perfective $\leftrightarrow$ Imperfective links (*kataba* $\leftrightarrow$ *yaktubu*).
   - Verb $\leftrightarrow$ Masdar links (*faʿala* $\leftrightarrow$ *maSdar*).

#### 1.8.2 Syncretism and Rules of Referral
In Arabic verbal and nominal paradigms, multiple feature combinations share identical surface realizations (syncretism). 
- In the 18-cell perfective verbal paradigm, syncretism collapses surface realizations to 13 distinct forms (Table 6.1, p. 93):
  1. 1st Person Singular: masculine and feminine are identical (*katabtu* / *zurtu*).
  2. 1st Person Dual and Plural: masculine and feminine are identical (*katabnā* / *zurnā*).
  3. 2nd Person Dual: masculine and feminine are identical (*katabtumā* / *zurtumā*).
- In hollow verbs, syncretism operates at the **stem level**:
  - 1st and 2nd persons use short stem *zur-*
  - 3rd person default uses long stem *zār-*
  - 3rd person feminine plural overrides the default and refers back to the short stem *zur-* via a **Rule of Referral** (`MORPH-EQUIVALENCE`) (Cavalli-Sforza & Soudi 2007, pp. 94, 98–100).
- Separating stem-level syncretism from affixal syncretism reduces the rule set for hollow verbs from 26 rules to 3 stem rules + 13 affix rules = 16 rules (p. 94).

### 1.9 How Lexical/Stem-Based Morphology Differs from Root-and-Pattern Morphology

| Architectural Property | Root-and-Pattern Morphology (M5) | Lexical / Stem-Based Morphology (M6) |
|---|---|---|
| **Primary Primitive** | Consonantal Root (3-C or 4-C) and Pattern/Measure (e.g. `k-t-b` + `faʿʿala`). | Attested Lexical Entry (Lemma), Stored Stems, and Allostems (e.g. *maktab*, *rijāl*). |
| **Phonological Reality** | Abstract, non-pronounceable consonantal skeleton and prosodic templates. | Concrete, pronounceable stems belonging to actual word classes. |
| **Syntactic Category** | None. Roots and patterns have no part of speech (Dichy & Farghaly 2007, p. 122). | Explicit. Stems are assigned a POS (Noun, Verb, Adjective, Particle) and syntactic subcategorization. |
| **Generative Scope** | Unconstrained combination generates over 95% lexical gaps (*formes inattestées*). | Strictly constrained to attested vocabulary; eliminates overgeneration. |
| **Treatment of Borrowings & Proper Nouns** | Cannot handle non-root words (Type 2 stems, e.g. *fīziyāʾ*, *ʾIsmāʿīl* rejected or forced into spurious roots). | Naturally accommodates Type 2 stems without forcing artificial roots. |
| **Broken Plurals & Apophony** | Assumes derivation from singular or root via complex, allomorphic rules. | Stores broken plural stems (`BPSTEM`) and Form I imperfective vowels (`IMPV`) directly in the lexicon. |
| **Compounds & Lexical Freezing** | Cannot model semantic/lexicographical divergence caused by frozen affixes. | Models morphological compounds (*figement lexical*, e.g. *SuHufiyy*, *madrasah*) as distinct entries. |
| **Inflectional Interface** | Direct tier interdigitation (McCarthy 1981). | Two-stage linearization: stem retrieval/adaptation followed by concatenative affixation. |

### 1.10 Computational Models for Representing These Relationships

Four primary computational formalisms have been developed in Arabic NLP to represent stem-based morphology and grammar-lexis relations:

1. **Morphological Form Hierarchy (MFH) / Discrimination Networks (Leavitt 1994; Cavalli-Sforza & Soudi 2007)**:
   - Represents all morphological forms in an inheritance hierarchy.
   - Internal nodes represent shared feature structures; leaf nodes represent distinct forms with attached transformational rules.
   - Enhanced with **default rules**, **rule equivalencing (`MORPH-EQUIVALENCE`)**, and **allomorph substitution (`MORPH-ALLOMORPH`)**.
   - Employs a two-stage pass (`GEN STEM` then `GEN PSFIX`) or an inheritance pass (EMORPHĒ) to linearize generation.
2. **Two-Level Morphology & Finite State Transducers (FST) (Koskenniemi 1983; Beesley & Karttunen 2003)**:
   - Compiles morphotactics and morphophonological rules into finite-state transducers.
   - Xerox Arabic Lexicon combines 4,930 roots and 400 patterns with 90,000 attested stems on the lexical side to prevent overgeneration (Beesley 2001; Dichy & Farghaly 2007, p. 123).
   - Bidirectional (handles generation and recognition), but requires complex intersective rule composition.
3. **Relational / Declarative Lexical Databases with Word-Specifiers (DIINAR.1; Dichy & Hassoun 1989; Abbès et al. 2004)**:
   - Encodes lexical entries in a structured relational database where every entry carries explicit grammar-lexis word-specifiers (w-specifiers).
   - Enforces finite contextual rules ($\Rightarrow$, $\not\Rightarrow$, $\ast\ast$) to constrain word-formation, reducing 69.2 million "virtual" inflected forms down to 7,774,938 legal forms (11.22%) (Dichy & Farghaly 2007, pp. 128–129).
4. **Default Inheritance Networks (DATR; Evans & Gazdar 1996; Al-Najem 2007)**:
   - Employs non-monotonic inheritance to model default stem vocalisms, derived measures, and inflectional paradigms, allowing regular entries to inherit default stems while exceptional entries override specific paths.

---

## 2. M6 Requirements Specification

### 2.1 Functional Requirements

- **FR-01 (Lexical Entry Repository)**: Provide a structured data model and repository for Modern Standard Arabic (MSA) lexical entries, supporting both **Simple Lexical Entries** and **Morphological Compound Entries** (*figement lexical*).
- **FR-02 (Stem Typology Support)**: Support both **Type 1 Stems** (root-and-pattern based) and **Type 2 Stems** (non-derived nouns, foreign borrowings, scientific loanwords, proper names lacking roots).
- **FR-03 (Multiple-Stem / Allostem Inventory)**: Allow lexical entries to store multiple stems indexed by grammatical category:
  - Nouns: singular/dual base stem and broken plural stem (`BPSTEM`).
  - Verbs: perfective active/passive, imperfective active/passive, imperative.
- **FR-04 (Grammar-Lexis Word-Specifiers)**: Associate each lexical entry with a finite set of declarative **w-specifiers** governing:
  - Syntactic Part of Speech (POS: Noun, Verb, Adjective, Proper Noun, Deverbal, Particle).
  - Nominal features: Gender (inherent vs marked), Declension (triptote, diptote *mamnūʿ min al-Sarf*, indeclinable *mabnī*), Plurality behavior (sound masculine, sound feminine, broken plural, collective/singulative).
  - Verbal features: Transitivity (intransitive, transitive, doubly transitive), complement preposition frames, human/non-human selection restrictions, conjugation restrictions (stative/no-passive, defective imperative).
  - Form I Apophony: Imperfective stem vowel (`IMPV = u | i | a`).
- **FR-05 (Word-Formatives Grammar Rule Engine)**: Formulate the logical relations:
  - $\Rightarrow$ (Entailment): e.g. Diptote entails `{u, a, i}` without nunation.
  - $\not\Rightarrow$ (Exclusion): e.g. Broken plural excludes sound masculine plural suffixes; Intransitive verb excludes complement enclitics.
  - $\ast\ast$ (Admission/Compatibility): e.g. Ambiguity resolution in recognition.
- **FR-06 (Stem-Level Morphophonology Engine)**: Implement stem-level transformation rules for:
  - Triliteral hollow verbs (Classes 1–4): generating long stems (*zār-*, *nām-*, *bāʿ-*, *hāb-*) and short stems (*zur-*, *nim-*, *biʿ-*, *hib-*).
  - Triliteral Form I vowel alternation using stored `IMPV`.
- **FR-07 (M5 Etymological Linking)**: For Type 1 stems, link the lexical entry to M5 `Root` and `Measure` records without duplicating root-and-pattern logic.
- **FR-08 (M7 Handoff Interface)**: Provide a standardized export interface returning the appropriate concrete stem and active w-specifiers to the M7 Inflectional Engine.

### 2.2 Linguistic Integrity Requirements

- **LR-01 (MSA Target Variety)**: The initial target variety is Modern Standard Arabic (MSA). Classical Arabic, Quranic Arabic, and dialectal forms must remain distinct profiles.
- **LR-02 (Orthographic & Diacritic Preservation)**: Full Arabic Unicode, diacritical signs (*HarakaAt* حَرَكَات, *šadda* شَدَّة, *tanwīn* تَنْوِين), and orthographic distinctions must be strictly preserved. No silent stripping of diacritics in core models.
- **LR-03 (Provenance Mandatory)**: Every lexical entry, stem record, and grammar-lexis rule must carry a `Provenance` block specifying `evidence_status` and `verification` status.
- **LR-04 (No Artificial Roots)**: Type 2 stems must NOT be assigned artificial or speculative roots.
- **LR-05 (Lexical Gaps Honored)**: Overgeneration must be prevented. Forms not attested in standard reference lexica (e.g. Wehr, DIINAR.1) must not be generated.

### 2.3 Non-Functional Requirements & Constraints

- **NFR-01 (Stateless, Reproducible Core)**: Core linguistic rules, data models, and stem transformations must be stateless, deterministic, and runnable in isolated Python environments without external network access.
- **NFR-02 (Modular Coexistence)**: M6 must reside in `backend/app/lexicon/` and `backend/app/schemas/lexicon*.py`. No modifications to `backend/app/root_pattern/`.
- **NFR-03 (Performance)**: Stem retrieval and w-specifier validation must execute in sub-millisecond time ($< 1\,\text{ms}$) per lexical query.
- **NFR-04 (Strict Schema Validation)**: All contracts must use Pydantic `StrictModel` with explicit validation.

---

## 3. M6 Proposed Data Model

The proposed data model formalizes the concepts of Lexeme-Based Morphology (Cavalli-Sforza & Soudi 2007) and the Word-Formatives Grammar (Dichy & Farghaly 2007).

```
+------------------------------------------------------------------------------+
|                                LexicalEntry                                  |
+------------------------------------------------------------------------------+
| id: str                                                                      |
| lemma: str (e.g. "كَتَبَ", "كِتَاب", "صُحُفِيّ", "فِيزْيَاء")                 |
| entry_type: Literal["simple", "morphological_compound"]                      |
| stem_type: Literal["type_1", "type_2"]                                       |
| pos: PartOfSpeech (noun, verb, adjective, proper_noun, deverbal, particle)   |
| profile: ProfileId = "msa"                                                   |
| root_ref: str | None (M5 root reference, Type 1 only)                        |
| measure_ref: str | None (M5 measure reference, Type 1 only)                  |
| stems: list[StoredStem]                                                      |
| compound_info: CompoundInfo | None (if entry_type == "morphological_compound")|
| specifiers: WordSpecifiers                                                   |
| provenance: Provenance                                                       |
+------------------------------------------------------------------------------+
                                | 1..*
                                v
+------------------------------------------------------------------------------+
|                                 StoredStem                                   |
+------------------------------------------------------------------------------+
| stem_id: str                                                                 |
| form: str (canonical vocalized stem, e.g. "كَتَب", "كْتُب", "رِجَال")        |
| unvocalized_form: str                                                        |
| stem_slot: StemSlot                                                          |
|   (e.g., base, bpstem, perf_act, imperf_act, imper_act, perf_pass, imperf_pass) |
| morphophonemic_class: str | None (e.g. "hollow_class_1", "sound_apophonic")   |
+------------------------------------------------------------------------------+
                                | 1..1
                                v
+------------------------------------------------------------------------------+
|                                WordSpecifiers                                |
+------------------------------------------------------------------------------+
| nominal: NominalSpecifiers | None                                            |
| verbal: VerbalSpecifiers | None                                              |
| deverbal: DeverbalSpecifiers | None                                          |
| general: GeneralSpecifiers                                                   |
+------------------------------------------------------------------------------+
```

### 3.1 Formal Schema Definitions (Proposal)

```python
"""M6 lexical and stem-based morphology contracts (PROPOSAL).

Conforming to Cavalli-Sforza & Soudi (2007) and Dichy & Farghaly (2007).
MSA only. Preserves strict provenance and validation.
"""

from typing import Literal
from pydantic import Field, field_validator, model_validator
from app.schemas.arabic import is_arabic_letter, validate_arabic_text
from app.schemas.base import StrictModel
from app.schemas.profile import ProfileId
from app.schemas.provenance import Provenance

PartOfSpeech = Literal[
    "noun",
    "verb",
    "adjective",
    "proper_noun",
    "deverbal",
    "particle",
]

StemCategory = Literal["type_1", "type_2"]

EntryType = Literal["simple", "morphological_compound"]

NominalDeclension = Literal[
    "triptote",        # munSaraf (takes all 3 cases + tanwin)
    "diptote",         # mamnu' min al-Sarf (takes u, a; no tanwin)
    "indeclinable",    # mabni
    "defective_i",     # manquuS (e.g. qaadin)
    "invariable_aa",   # maqSuur (e.g. maSfaa)
]

PluralStrategy = Literal[
    "sound_masculine",  # takes -uwna / -iyna
    "sound_feminine",   # takes -aatu / -aati
    "broken",           # takes internal broken plural (stored in bpstem)
    "collective",       # ism jam' / singulative takes taa' marbuuTa
    "pluralia_tantum",  # only exists in plural
]

VerbalTransitivity = Literal[
    "intransitive",     # laazim (excludes object enclitics)
    "transitive",       # muta'addin li-waaHid (admits 1 object enclitic)
    "doubly_transitive" # muta'addin li-ithnayn (admits 2 object enclitics)
]

Form1ApophonicVowel = Literal["u", "i", "a"]

StemSlot = Literal[
    "base",             # generic singular noun / base stem
    "bpstem",           # broken plural stem
    "verb_perf_act",    # perfective active stem (e.g. katab)
    "verb_imperf_act",  # imperfective active stem (e.g. ktub)
    "verb_imper_act",   # imperative active stem
    "verb_perf_pass",   # perfective passive stem (e.g. kutib)
    "verb_imperf_pass", # imperfective passive stem (e.g. ktab)
    "hollow_short_perf",# hollow verb short perfective stem (e.g. zur, nim, bi')
    "hollow_short_imperf", # hollow verb short imperfective stem (e.g. zur, nam, bi')
]


class StoredStem(StrictModel):
    """A concrete, vocalized stem stored in the lexicon."""

    stem_id: str
    form: str
    unvocalized_form: str
    stem_slot: StemSlot = "base"
    morphophonemic_class: str | None = None

    @field_validator("form")
    @classmethod
    def _validate_stem_text(cls, value: str) -> str:
        return validate_arabic_text(value)


class CompoundInfo(StrictModel):
    """Information regarding a morphological compound entry (figement lexical)."""

    base_stem_form: str
    frozen_extension_type: Literal[
        "nisba_suffix",         # yaa' al-nisba (+iy~) e.g. SuHufiyy
        "feminine_suffix",      # taa' marbuuTa (+ah) e.g. madrasah, maktabah
        "lexicalized_article",  # 'al- e.g. al-Kuwayt
        "locative_nominalizer", # compound noun of place
    ]
    frozen_morpheme: str
    free_stem_available: bool = True  # whether the unfrozen base exists separately


class NominalSpecifiers(StrictModel):
    """Grammar-lexis word-specifiers for nominal entries (w-specifiers)."""

    declension: NominalDeclension = "triptote"
    plural_strategy: PluralStrategy = "sound_masculine"
    has_broken_plural: bool = False
    is_animate: bool = False
    is_human: bool = False
    admits_sound_plural: bool = True
    admits_construct_state: bool = True
    requires_preposition: str | None = None


class VerbalSpecifiers(StrictModel):
    """Grammar-lexis word-specifiers for verbal entries (w-specifiers)."""

    transitivity: VerbalTransitivity = "transitive"
    form_1_vowel: Form1ApophonicVowel | None = None  # IMPV feature
    hollow_class: Literal[1, 2, 3, 4] | None = None
    admits_passive: bool = True
    admits_imperative: bool = True
    admits_human_object_only: bool = False
    admits_non_human_object_only: bool = False
    preposition_subcategorization: list[str] = Field(default_factory=list)


class WordSpecifiers(StrictModel):
    """Full set of morphosyntactic and grammar-lexis w-specifiers."""

    nominal: NominalSpecifiers | None = None
    verbal: VerbalSpecifiers | None = None
    notes: str | None = None


class LexicalEntry(StrictModel):
    """Autonomous lexical entry in the MIZAN lexicon."""

    entry_id: str
    lemma: str
    unvocalized_lemma: str
    entry_type: EntryType = "simple"
    stem_category: StemCategory = "type_1"
    pos: PartOfSpeech
    profile: ProfileId = "msa"

    # M5 linkages (optional, strictly for Type 1 stems)
    root_letters: list[str] | None = None
    measure_id: str | None = None

    # Stems inventory (Multiple-stem representation)
    stems: list[StoredStem] = Field(min_length=1)

    # Compound specification
    compound_info: CompoundInfo | None = None

    # Grammar-lexis relations
    specifiers: WordSpecifiers = Field(default_factory=WordSpecifiers)

    # Scientific Provenance
    provenance: Provenance

    @model_validator(mode="after")
    def _validate_entry_consistency(self) -> "LexicalEntry":
        # Verbs are strictly Type 1 (Dichy 1984)
        if self.pos == "verb" and self.stem_category != "type_1":
            raise ValueError("All Arabic verbs must be Type 1 stems (Dichy 1984).")

        # Type 2 stems must not assert root letters
        if self.stem_category == "type_2" and self.root_letters:
            raise ValueError("Type 2 stems cannot assert consonantal roots.")

        # Morphological compounds require compound_info
        if self.entry_type == "morphological_compound" and not self.compound_info:
            raise ValueError("Morphological compound entries require compound_info.")

        # Broken plural alignment
        if self.specifiers.nominal and self.specifiers.nominal.has_broken_plural:
            has_bpstem = any(s.stem_slot == "bpstem" for s in self.stems)
            if not has_bpstem:
                raise ValueError(
                    "Nominal entry marked has_broken_plural=True requires a stem with stem_slot='bpstem'."
                )

        return self
```

---

## 4. M6 Computational Architecture

### 4.1 Subsystem Architecture & Component Hierarchy

The M6 Lexical/Stem-Based Morphology Lab is organized as a modular subsystem under `backend/app/lexicon/`:

```
backend/app/
├── root_pattern/           # M5 (Untouched, sound root-pattern combination)
└── lexicon/                # M6 Subsystem
    ├── __init__.py
    ├── repository/         # Lexical entries & stem storage
    │   ├── registry.py     # In-memory registry / query index
    │   └── data/           # Reference lexical records (MSA verified lemmas)
    ├── morphophonology/    # Stem-level morphophonological rules
    │   ├── hollow.py       # Hollow verb stem alternations (Classes 1-4)
    │   └── apophony.py     # Form I imperfective vowel selection
    ├── grammar_lexis/      # Word-Formatives Grammar (WFG) relations
    │   ├── specifiers.py   # W-specifier evaluator
    │   └── relations.py    # Entailment & exclusion rule engine
    └── services/           # High-level query & analysis services
        ├── lookup.py       # Stem & lemma lookup service
        └── exporter.py     # M7 handoff adapter (stem + w-specifier export)
```

### 4.2 Data Flow Architecture: The Two-Stage Pipeline

```
+--------------------------------------------------------------------------------+
| User Query / M7 Inflection Request:                                            |
| (Lemma: "زَارَ", Features: {tense: PERF, person: 1, number: SG, voice: ACT})    |
+--------------------------------------------------------------------------------+
                                       |
                                       v
+--------------------------------------------------------------------------------+
| STAGE 1: Lexical Retrieval & Stem Selection (M6 Domain)                        |
|                                                                                |
| 1. Query LexicalEntry by Lemma ("زَارَ")                                       |
| 2. Check StemCategory: Type 1 (hollow_class=1, root=[z, w, r])                 |
| 3. Evaluate Person/Number Syncretism:                                         |
|    - Features contain (person=1, number=SG) -> Match Short Stem Condition      |
|    - Apply Hollow Class 1 Short Stem Rule:                                     |
|      "zawar" -> Replace Infix "awa" with "u" -> "zur" (زُرْ)                   |
| 4. Retrieve Active W-Specifiers:                                               |
|    - Transitivity: transitive                                                  |
|    - Object Pronoun Compatibility: admits human & non-human enclitics          |
| 5. Output Stem Package:                                                        |
|    Stem: "زُرْ", StemSlot: "hollow_short_perf", W-Specifiers                   |
+--------------------------------------------------------------------------------+
                                       |
                                       v
+--------------------------------------------------------------------------------+
| STAGE 2: Inflectional Morphotactics & Clitic Agglutination (M7 Domain)         |
|                                                                                |
| 1. Receive Stem Package ("زُرْ", W-Specifiers)                                 |
| 2. Select Inflectional Affix:                                                  |
|    - Perf 1-SG suffix: "-tu" (تُ)                                              |
| 3. Concatenate Stem + Suffix:                                                  |
|    "زُرْ" + "تُ" = "زُرْتُ" (zurtu, "I visited")                                |
| 4. Check Enclitic / Proclitic Legality via W-Specifiers:                       |
|    - If request has proclitic "wa-": Valid -> "وَزُرْتُ"                       |
|    - If request has enclitic "-hu": Valid (transitive) -> "وَزُرْتُهُ"         |
+--------------------------------------------------------------------------------+
```

### 4.3 Heritage Modern Design System Compliance

For future M6 UI implementation (M6-T04 / M6-T05), the Heritage Modern design system must be preserved exactly:

- **Palette Application**:
  - Primary navigation, buttons, and laboratory actions: **Deep Teal** (`#145B59`).
  - Linguistic research documentation, model comparisons: **Lapis Blue** (`#294C85`).
  - Validated entries and verified stems: **Emerald** (`#26765A`).
  - Irregular forms, diptotes, defective warnings: **Terracotta** (`#BD684D`).
  - Root linkages and lexical highlights: **Saffron** (`#D6A33E`).
  - Ambiguity, homographs, multiple analyses: **Rose** (`#B96F79`).
  - Derivational patterns and morphological compounds: **Jade** (`#75A99A`).
  - Reading surfaces, scholarly glosses: **Parchment** (`#F2E8D5`) on **Ivory** (`#FCFAF4`).
  - Main text: **Ink** (`#292F35`); Borders: **Sand** (`#D7C5A6`).
- **Surface Roles**:
  - *Manuscript Surface*: Ivory/Parchment background for scholarly lexical citations, dictionary headwords, and semantic notes.
  - *Laboratory Surface*: Deep Teal header and accents for stem calculators, hollow verb manipulators, and w-specifier rule debuggers.
  - *Research Surface*: Lapis Blue cards for comparing root-and-pattern vs stem-based coverage ratios.
- **Typography**: Inter (UI English), Noto Sans Arabic (UI Arabic), Amiri (scholarly Arabic examples), JetBrains Mono (stems, phonetic IDs, w-specifier code).
- **Layout & Structure**: Independent RTL and LTR viewports, 14–18px border radius, soft multi-layer box shadows.

---

## 5. M5 / M6 / M7 Responsibility Boundaries & Interface Contracts

To avoid duplication and maintain architectural separation, the boundaries between M5, M6, and M7 are defined as follows:

```
+-----------------------------------------------------------------------------------+
| MILESTONE 5: Root-and-Pattern Engine (Module 5: `roots`)                          |
| Scope: Abstract Root-Pattern Morphology                                           |
| - Consonantal roots (3-C and 4-C) and root classification (sound, hollow, etc.).   |
| - Consonantal-vocalic templates (Measures I-XV, QI-QIV).                          |
| - Non-concatenative combination (sound roots only).                               |
| - Identifies derivational families and Measure derivations.                       |
| - DOES NOT: Store parts of speech, gender, lexical entries, or inflection.        |
+-----------------------------------------------------------------------------------+
                                       |
                                       | Etymological Root/Measure Links (Type 1)
                                       v
+-----------------------------------------------------------------------------------+
| MILESTONE 6: Lexical/Stem-Based Morphology Lab (Module 6: `lexicon`)              |
| Scope: The Arabic Lexicon & Stored Stem Representations                           |
| - Stores attested Lexical Entries (Lemmas) for both Type 1 and Type 2 words.     |
| - Stores concrete Stems and Allostems (Singular stems, Broken Plurals `BPSTEM`).  |
| - Encodes Morphological Compounds (lexical freezing, *nisba*, feminine *-at*).    |
| - Resolves stem-level morphophonology (Hollow verb short/long stems, apophony).   |
| - Attaches Grammar-Lexis Word-Specifiers (w-specifiers: POS, diptote, transitivity)|
| - Filters out lexical gaps (prevents overgeneration of non-words).                |
| - DOES NOT: Generate full inflectional paradigms or attach clitics.               |
+-----------------------------------------------------------------------------------+
                                       |
                                       | Stem Package (Concrete Stem + W-Specifiers)
                                       v
+-----------------------------------------------------------------------------------+
| MILESTONE 7: Inflectional Morphology Engine (Module 7: `inflection`)              |
| Scope: Surface Inflection & Clitic Agglutination                                  |
| - Generates complete verbal conjugation paradigms (18-cell grid: aspect/mood/voice)|
| - Generates nominal declension paradigms (case endings, nunation, dual, plurals).  |
| - Word-Formatives Grammar morphotactics (attaching proclitics and enclitics).     |
| - Enforces EF <-> EF and NF <-> EF compatibility at word-form level.              |
+-----------------------------------------------------------------------------------+
```

### 5.1 Formal Interface Contract (M6 to M7)

```python
class StemPackage(StrictModel):
    """Payload delivered from M6 Lexicon to M7 Inflection Engine."""

    entry_id: str
    lemma: str
    selected_stem: str
    stem_slot: StemSlot
    pos: PartOfSpeech
    declension: NominalDeclension | None = None
    plural_strategy: PluralStrategy | None = None
    transitivity: VerbalTransitivity | None = None
    admits_passive: bool = True
    admits_sound_plural: bool = True
    admits_enclitics: bool = True
    forbidden_enclitic_classes: list[str] = Field(default_factory=list)
    required_proclitic: str | None = None
```

When M7 inflects a word, it queries M6 with `(entry_id, target_features)`. M6 selects the exact stem allomorph (e.g. *zur* for 1st person perfective), bundles it with the entry's w-specifiers, and passes the `StemPackage` to M7. M7 then performs concatenative affixation (*zur* + *tu* -> *zurtu*).

---

## 6. Source and Provenance Register

Every linguistic claim, pattern count, and example in this specification is traceable to verified primary literature.

### 6.1 Primary Literature Citations

```
[SRC-01]
Author: Violetta Cavalli-Sforza and Abdelhadi Soudi
Title: "Arabic Computational Morphology: A Trade-off Between Multiple Operations and Multiple Stems"
Book: Arabic Computational Morphology: Knowledge-based and Empirical Methods
Editors: Abdelhadi Soudi, Antal van den Bosch, and Günter Neumann
Publisher: Springer, Dordrecht
Year: 2007
Pages: 89–114
Evidence Status: source_supported
Verification: source_checked (PDF OCR verified)

[SRC-02]
Author: Joseph Dichy and Ali Farghaly
Title: "Grammar-Lexis Relations in the Computational Morphology of Arabic"
Book: Arabic Computational Morphology: Knowledge-based and Empirical Methods
Editors: Abdelhadi Soudi, Antal van den Bosch, and Günter Neumann
Publisher: Springer, Dordrecht
Year: 2007
Pages: 115–140
Evidence Status: source_supported
Verification: source_checked (PDF OCR verified)

[SRC-03]
Author: Mark Aronoff
Title: Morphology by Itself: Stems and Inflectional Classes
Publisher: MIT Press, Cambridge, MA
Year: 1994
Cited In: Cavalli-Sforza & Soudi (2007, p. 90); Dichy & Farghaly (2007, p. 120)
Evidence Status: source_supported
Verification: unverified (secondary citation in primary source)

[SRC-04]
Author: Robert Beard
Title: Lexeme-Morpheme Base Morphology: A General Theory of Inflection and Word Formation
Publisher: State University of New York Press, Albany
Year: 1995
Cited In: Cavalli-Sforza & Soudi (2007, p. 90)
Evidence Status: source_supported
Verification: unverified (secondary citation in primary source)

[SRC-05]
Author: Mary M. Levy
Title: The Plural of the Noun in Modern Standard Arabic
Publisher: Doctoral Dissertation, University of Michigan
Year: 1971
Cited In: Cavalli-Sforza & Soudi (2007, pp. 103–104)
Evidence Status: source_supported
Verification: source_checked (statistical distribution table reproduced in Ch. 6, Table 6.4)
```

### 6.2 Key Source Claims and Page Cross-References

| Claim / Concept | Source | Exact Locator | Evidence Status |
|---|---|---|---|
| Separation of stem generation from inflectional affixation | Cavalli-Sforza & Soudi | p. 90 | `source_supported` |
| Hollow verb classification into 4 classes | Cavalli-Sforza & Soudi | p. 92 | `source_supported` |
| Hollow verb perfective syncretism (18 cells -> 13 surface forms) | Cavalli-Sforza & Soudi | p. 93, Table 6.1 | `source_supported` |
| Stem-level syncretism reducing hollow verb rules from 26 to 16 | Cavalli-Sforza & Soudi | p. 94 | `source_supported` |
| Form I apophony irregularity; imperfective vowel stored in lexicon | Cavalli-Sforza & Soudi | pp. 94–95, Table 6.2 | `source_supported` |
| Extreme allomorphy of broken plurals (2 to 5 plurals per singular) | Cavalli-Sforza & Soudi | pp. 102–104, Table 6.4 | `source_supported` |
| Multiple-stem representation for broken plural nouns (`BPSTEM`) | Cavalli-Sforza & Soudi | pp. 103, 105–108 | `source_supported` |
| Morphological Form Hierarchy (MFH) discrimination network | Cavalli-Sforza & Soudi | pp. 95–101, 106–110 | `source_supported` |
| DIINAR.1 database (120,000 lemma-entries) & SYSTRAN MT system | Dichy & Farghaly | pp. 115–116 | `source_supported` |
| Neither root nor pattern belongs to syntactic word classes | Dichy & Farghaly | p. 118, 122 | `source_supported` |
| Blind root-pattern combination generates 95%+ non-words / gaps | Dichy & Farghaly | p. 130 | `source_supported` |
| DIINAR.1 entries per root ratio (18.28) vs Buckwalter-Xerox (18.25) | Dichy & Farghaly | p. 130 | `source_supported` |
| Word-Form structure: `## PCL # PRF + Stem(NF) + SUF # ECL ##` | Dichy & Farghaly | p. 126, Fig. 7.2 | `source_supported` |
| Type 1 stems (Root+Pattern, all verbs) vs Type 2 stems (nouns only, no root) | Dichy & Farghaly | pp. 124–125 | `source_supported` |
| Simple lexical entries vs Morphological compound entries (*figement lexical*) | Dichy & Farghaly | pp. 132–134 | `source_supported` |
| Lexicalized nisba (*SuHufiyy*) and feminine (*madrasah* vs *maktabah*) | Dichy & Farghaly | pp. 133–135 | `source_supported` |
| WFG contextual relation operators ($\Rightarrow$, $\not\Rightarrow$, $\ast\ast$) | Dichy & Farghaly | p. 130 | `source_supported` |
| Diptote case constraint: `Stem = diptote ==> SUF = {u, a, i}` | Dichy & Farghaly | p. 132 | `source_supported` |
| Finiteness of morphosyntactic w-specifiers across the open lexicon | Dichy & Farghaly | pp. 135–136 | `source_supported` |

---

## 7. Unresolved Linguistic Questions

The following questions arise from the comparative research and require supervisory / owner decisions before or during M6 implementation tasks:

1. **ULQ-01: Scope of Hollow Verb Rule Merging**:
   - Cavalli-Sforza & Soudi (2007, p. 92) note that Hollow Classes 2 and 4 can be merged in generation because their perfective and imperfective stem alternations are identical. However, in passive participle formation, Classes 1 and 2 behave alike (*mazūr*, *manūl*), while Classes 3 and 4 behave alike (*mabīʿ*, *mahīb*).
   - *Question for Owner*: Should M6 preserve the four distinct classes in the schema metadata for explanatory clarity in the workbench, while merging them in generative code?
   - *Recommendation*: Preserve all 4 classes in the metadata schema; apply shared execution rules in the engine.
2. **ULQ-02: Deverbal Classification (Nouns vs Deverbals)**:
   - Dichy & Farghaly (2007, p. 125, fn. 8) argue that traditional Arabic grammar obscures the boundary between deverbals (active participle *ism al-fāʿil*, passive participle *ism al-mafʿūl*, verbal noun *maSdar*) and fully nominalized nouns. For example, *sākin* سَاكِن when meaning "living/residing" takes a sound plural (*sākinūn*) and retains verbal argument structure, but when meaning "inhabitant" it has undergone nominalization and takes the broken plural *sukkān* سُكَّان.
   - *Question for Owner*: Should M6 require two separate lexical records when a deverbal undergoes nominalization with distinct plural morphology, or link them as sub-senses within a single entry?
   - *Recommendation*: Create two separate lexical entries with cross-references, exactly as advocated by DIINAR.1 (Dichy & Farghaly 2007, p. 125).
3. **ULQ-03: Representation of Multiple Broken Plurals**:
   - In Table 6.4 (Levy 1971), many Arabic singular nouns admit two or more broken plurals (e.g. *ʿayn* -> *ʿuyūn* or *ʾaʿyun*; *Himār* -> *Hamīr*, *Humur*, *ʾaHmira*). Cavalli-Sforza & Soudi (2007, p. 103) note that for generation, storing a single preferred plural stem suffices, but for analysis, all attested plurals must be recognized.
   - *Question for Owner*: Should `StoredStem` support a list of broken plural allostems labeled with frequency / register preference, or store only a single primary stem initially?
   - *Recommendation*: Support a list of `StoredStem` records with `stem_slot="bpstem"` and an optional `preference_rank: int` field.
4. **ULQ-04: Transliteration Standard in Lexical Schemas**:
   - Chapter 6 uses CMU ASCII transliteration (`c` for `ʿayn`, `A` for `ʾalif`, `~` for `šadda`); Chapter 7 uses a European phonological/orthographic transliteration; M5 uses Arabic Unicode radicals with separate display transliteration.
   - *Decision*: In M6, all canonical representations will use Arabic Unicode strings; Romanized transliteration is strictly for UI display and must never be the primary lookup key.

---

## 8. Proposed Implementation Sequence (M6-T02 through M6-T05)

The implementation of Milestone M6 is structured into four sequential, verifiable engineering tasks:

```
+-------------------------------------------------------------------------------+
| M6-T01: Linguistic Research, Requirements and Architecture (THIS DELIVERABLE) |
| Output: Research Report, Data Model Specification, Boundary Contracts        |
+-------------------------------------------------------------------------------+
                                       |
                                       v (Requires Owner Review & Authorization)
+-------------------------------------------------------------------------------+
| M6-T02: Data Model, Schemas, and Provenance Foundation                        |
| - Implement Pydantic models: `LexicalEntry`, `StoredStem`, `WordSpecifiers`,  |
|   `CompoundInfo`, `StemPackage` in `backend/app/schemas/lexicon.py`.          |
| - Unit tests for schema validation, immutability, and provenance compliance.  |
| - Seed initial verified dataset of MSA reference lemmas (sound, hollow,       |
|   diptotes, broken plurals, Type 2 loanwords).                                |
+-------------------------------------------------------------------------------+
                                       |
                                       v
+-------------------------------------------------------------------------------+
| M6-T03: Stem-Level Morphophonology & Word-Formatives Grammar Engine           |
| - Implement hollow verb stem generator (Classes 1-4) in `lexicon/morpho/`.    |
| - Implement Form I apophonic vowel selector using stored `IMPV`.              |
| - Implement Word-Formatives Grammar evaluator (Entailment/Exclusion rules).    |
| - Unit tests for stem generation, referral rules, and w-specifier constraints.|
+-------------------------------------------------------------------------------+
                                       |
                                       v
+-------------------------------------------------------------------------------+
| M6-T04: Backend API, Query Service, and M7 Export Interface                   |
| - Build FastAPI endpoints:                                                    |
|   `GET /api/v1/lexicon/entries` (search/filter by lemma, POS, stem type).     |
|   `GET /api/v1/lexicon/entries/{id}` (full entry with stems and w-specifiers).|
|   `POST /api/v1/lexicon/stems/resolve` (resolves stem package for M7 handoff).|
|   `GET /api/v1/lexicon/wfg/rules` (inspect Word-Formatives Grammar rules).    |
| - Full backend test suite integration.                                        |
+-------------------------------------------------------------------------------+
                                       |
                                       v
+-------------------------------------------------------------------------------+
| M6-T05: Frontend Lexical Lab, Regression Testing, and Release Verification     |
| - Implement Frontend feature `frontend/src/features/lexicon/LexiconPage.tsx`: |
|   - Heritage Modern Laboratory surface: stem inspector, hollow verb simulator,|
|     diptote/compound explorer, WFG rule visualizer.                           |
|   - Reusable components: Ivory/Parchment cards, Teal buttons, Saffron accents.|
| - Frontend services, hooks, and Vitest test suite.                            |
| - End-to-end integration tests and regression audit.                          |
+-------------------------------------------------------------------------------+
```

---

## 9. Verification & Review Note

> [!NOTE]
> Milestone task **M6-T01: Linguistic Research, Requirements and Architecture** was approved by the project owner with supervisory corrections incorporated into the data model in **M6-T02**.

---

## 10. M6-T02 Implementation Report: Lexical Database and Data Model

The data model and initial reference dataset for Milestone M6 were implemented in task **M6-T02**:

### 10.1 Implemented Files
1. **`backend/app/schemas/lexicon.py`**:
   - `LexicalEntry`: Central model for autonomous lexical entries. Enforces Type 1 vs Type 2 constraints, compound info checks, POS-specifier compatibility, and broken-plural stem consistency.
   - `StoredStem`: Models concrete stems with explicit distinction between `stored_stem`, `attested_variant`, and `computed_variant`, alongside granular stem roles (`verbal_perf_act`, `hollow_short_perf`, `broken_plural`, etc.) and optional `preference_rank`.
   - `CompoundInfo`: Represents morphological compounds (*figement lexical*) with base stem, frozen extension type (*nisba*, feminine, article), and availability flags.
   - `WordSpecifiers` (`NominalSpecifiers`, `VerbalSpecifiers`, `GeneralSpecifiers`): Granular declarative morphosyntactic specifiers.
   - `LexicalRelation`: Explicit relationships between entries (`deverbal_of`, `nominalization_of`, `derived_from`, etc.).
   - `WFGRuleRecord`: Declarative data structure for Word-Formatives Grammar relations ($\Rightarrow$, $\not\Rightarrow$, $\ast\ast$).
   - `StemPackage`: Handoff contract for delivering concrete stems and w-specifiers to M7 Inflection.
2. **`backend/app/lexicon/reference/data.py`**:
   - Seed reference dataset containing **16 verified lexical entries** and **5 WFG rules**, directly traceable to Chapters 6 & 7 of Soudi et al. (2007).
   - Covers Form I sound verbs with apophony (*kataba*), all four hollow verb classes (*zāra*, *nāma*, *bāʿa*, *hāba*), broken plurals with multiple allostems (*ʿayn*), morphological compounds (*SuHufiyy*, *madrasah*, *maktabah*, *al-Kuwayt*), split deverbal/nominalized entries (*sākin*), and pure Type 2 borrowings (*fīziyāʾ*, *ʾIsmāʿīl*).
3. **`backend/tests/test_lexicon_schemas.py`**:
   - 22 comprehensive contract, validation, edge-case, and invalid-case tests.
   - Full regression test verifying M5 `Root` schemas remain completely unaffected.

### 10.2 Supervisor Corrections Implemented
- **Type 2 Stems Exclusion**: Particles are strictly barred from being classified as Type 2 nouns. Type 2 stems are exclusively non-derived nouns (loanwords, proper names).
- **Lexical Distinction**: Clarified that *jāmiʿah* جَامِعَة ("university") and *jāmiʿ* جَامِع ("mosque") are distinct lexical entries, not spelling variants.
- **Stem Status & Preference Ranks**: Explicitly distinguished stored stems from variants; preference ranks are optional, restricted to roles that justify ranking (such as multiple broken plurals), and prohibited on verbal principal stems.
- **Hollow Verb Classes**: All four classes preserved in metadata.
- **Deverbal/Nominal Separation**: Separate records for active participles vs nominalized nouns with broken plurals, cross-linked via `LexicalRelation`.

---

## 11. M6-T03 Implementation Report: Stem-Based Morphology Engine

Task **M6-T03: Stem-Based Morphology Engine** was implemented and verified with 100% test coverage across both the targeted M6 test suite (52 tests) and the full MIZAN backend test suite (1,092 tests).

### 11.1 Engine Modules and Responsibilities
1. **`backend/app/lexicon/errors.py`**:
   - `LexiconError`: Domain base exception.
   - `LexicalEntryNotFoundError`: Explicit entry lookup error with `ENTRY_NOT_FOUND` code.
   - `StemSelectionError`: Raised when grammatical criteria fail to match any stored or derivable stem.
   - `MorphophonemicError`: Raised on invalid hollow verb classes or malformed radical arity.
   - `WFGEvaluationError`: Raised when strict Word-Formatives Grammar rule evaluation is violated.
2. **`backend/app/schemas/lexicon_engine.py`**:
   - `StemSelectionRequest`: Input contract capturing entry ID, aspect, voice, person, number, gender, broken plural preferences, and proclitic/enclitic context.
   - `StemOperationRecord`: Audit trail recording operation type, whether stored or computed, source stem, output stem, applied rule, allomorph alternatives, and citations.
   - `WFGEvaluationResult`: Status (`satisfied`, `violated`, `not_applicable`) and detailed rationale for each evaluated WFG rule.
   - `EngineStemResult`: Structured output wrapping the `StemPackage`, selected stem, operation record, WFG results, and issue warnings.
3. **`backend/app/lexicon/lookup.py`**:
   - `LexicalRepository`: In-memory verified registry providing constant-time lookup and structured search by lemma, unvocalized lemma, POS, and stem category.
4. **`backend/app/lexicon/hollow.py`**:
   - Models the 4 hollow-verb classes from Cavalli-Sforza & Soudi (2007, §6.3.1, p. 92):
     - Class 1: CawaC (*zāra* / *yazūru*)
     - Class 2: CawiC (*nāma* / *yanāmu*)
     - Class 3: CayaC (*bāʿa* / *yabīʿu*)
     - Class 4: CayiC (*hāba* / *yahābu*)
   - `determine_hollow_stem_variety()`: Implements person/number/gender syncretism rules (1st/2nd person perfective -> short stem; 3rd pl fem perfective -> short stem via Rule of Referral; 3rd person default -> long stem; 2nd/3rd pl fem imperfective -> short stem).
   - `compute_hollow_stem_form()`: Computes dynamic vocalized/unvocalized stems when computed variants are requested.
5. **`backend/app/lexicon/apophony.py`**:
   - `compute_form_1_imperfective_stem()`: Generates Form I imperfective active CCvC stems from radicals and stored idiosyncratic $V_2$ vowel (`form_1_vowel = "u" | "i" | "a"`), following Cavalli-Sforza & Soudi (2007, pp. 94–95, Table 6.2).
6. **`backend/app/lexicon/wfg.py`**:
   - `WFGEvaluator`: Evaluates Word-Formatives Grammar rules (Dichy & Farghaly 2007):
     - `wfg_prep_entails_noun`: Preposition proclitics entail nominal POS.
     - `wfg_prep_entails_genitive_case`: Prepositions entail genitive case suffixation.
     - `wfg_diptote_case_endings`: Diptotes restrict case endings and exclude nunation.
     - `wfg_broken_plural_excludes_sound_masc`: Broken plural stem selection excludes sound masculine plural suffixation.
     - `wfg_intransitive_excludes_object_enclitic`: Intransitive verbs exclude complement direct object enclitics.
7. **`backend/app/lexicon/engine.py`**:
   - `StemEngine`: Central orchestrator uniting retrieval, stem selection, morphophonology, WFG evaluation, and `StemPackage` synthesis.

### 11.2 Verification Results
- **M6 Engine Tests (`backend/tests/test_lexicon_engine.py`)**: 23 tests passed.
- **M6 Schema Tests (`backend/tests/test_lexicon_schemas.py`)**: 29 tests passed.
- **Full Backend Regression Suite**: 1,092 passed in 25.08s (all milestones M1–M6 passing).


## 12. M6-T04 Implementation Report: Backend API and Frontend Lexicon Lab

### 12.1 Backend API (`backend/app/api/v1/lexicon.py`, registered in `router.py`)

All routes are under `/api/v1/lexicon`. The repository and engine are module-level singletons (in-memory, deterministic).

| Endpoint | Purpose | Success | Failure behaviour |
|---|---|---|---|
| `GET /entries` | List entries; optional filters `lemma`, `unvocalized_lemma`, `pos`, `stem_category` | 200, list of `LexicalEntry` (16 in the seed dataset) | Invalid `pos` or `stem_category` value: 422 |
| `GET /entries/{entry_id}` | One entry with stems, specifiers, provenance | 200, `LexicalEntry` | Unknown id: 404, "Lexical entry not found" |
| `POST /stems/resolve` | Select or compute a stem and evaluate WFG rules | 200, `EngineStemResult` | Unknown entry or any engine error: 400 with message; unknown field, bad enum or missing `entry_id`: 422 |
| `GET /wfg/rules` | Inspect Word-Formatives Grammar rule records | 200, list of `WFGRuleRecord` (5) | none expected |

Errors use the shared envelope `{"error": {"code", "message", "details"}}` from `app/core/errors.py`. Responses are UTF-8 JSON and Arabic lemmas and stems are returned with diacritics intact.

### 12.2 Request and result contracts (`backend/app/schemas/lexicon_engine.py`)

`StemSelectionRequest` (strict; extra fields rejected): `entry_id` (required); `target_role`; verbal parameters `aspect` (perfective, imperfective, imperative), `voice` (default active), `person` (1, 2, 3), `number`, `gender`; nominal parameters `prefer_broken_plural` (default true), `preference_rank` (1-10); context `proclitics`, `enclitics`; policy `allow_computed_variant` (default true), `strict_wfg` (default false; true raises on WFG violation).

`EngineStemResult`: `success`, `package` (StemPackage or null), `selected_stem` (StoredStem or null), `operation_record`, `wfg_results`, `issues`.

`StemOperationRecord` audit trail: `operation_type` (stored_stem_retrieval, broken_plural_selection, hollow_verb_stem_selection, hollow_verb_computed_variant, form_1_apophonic_generation, default_base_selection), `is_stored`, `source_stem_form`, `output_stem_form`, `applied_rule`, `allomorph_alternatives`, `citation`.

`WFGEvaluationResult`: `rule_id`, `operator`, `is_applicable`, `status` (satisfied, violated, not_applicable), `rationale`, `citation`.

### 12.3 Frontend Lexicon Lab (`frontend/src/features/lexicon/`)

Registered as module `lexicon` (number 6, "Lexical Morphology Lab", status "in-development") and routed through `ModulePage.tsx`. Components: `LexiconPage` (entry listing and filters), `EntryDetail`, `StemResolver`, `WfgRulesPanel`, `ProvenanceView`, `ArabicText` (RTL Arabic rendering), `labels.ts` (display labels). Data access: `services/lexicon.ts` and `hooks/useLexicon.ts`. Tests: `LexiconPage.test.tsx`, `services/lexicon.test.ts`. The owner confirmed the lab working manually; no automated browser test exists.

## 13. M6-T05 Final Verification Record

M6-T05 re-ran the full verification in the project's Docker environment on 2026-11-10. No code or tests were changed; only documentation was edited.

| Check | Result | Evidence type |
|---|---|---|
| Backend full suite (`pytest -q`) | 1,092 passed, 1 warning (starlette/anyio deprecation), 30.64 s | verified 2026-11-10 |
| Lexicon tests (`pytest -q -k lexicon`) | 52 passed, 1,040 deselected (29 schema + 23 engine per the T02/T03 records) | verified 2026-11-10 |
| API route registration and behaviour | 4 routes; status codes as in 12.1 (TestClient check inside the backend container) | verified 2026-11-10 |
| Frontend tests (`npm test`) | 24 files, 156 tests passed | verified 2026-11-10 |
| TypeScript (`tsc -b`) | exit 0 | verified 2026-11-10 |
| Lint (`npm run lint`) | exit 0 | verified 2026-11-10 |
| Production build (`npm run build`) | succeeded, exit 0 | verified 2026-11-10 |
| Frontend lab behaviour in a browser | working | owner confirmed manually; no automated browser test |
| M5 regression | covered by the 1,092-test backend run; M5 code was not modified by M6 | verified 2026-11-10 |
| Git state | only docs/progress.md and docs/specs/m6-lexical-stem-morphology.md modified; nothing committed | verified 2026-11-10 |
| Teacher verification | pending | open debt |

Informational notices in the runs (not failures): one backend deprecation warning; a Vitest jsdom performance hint; a Vite plugin-timing notice during the build.
## 14. Known Limitations and Deferred Capabilities

Implemented: lexical repository, stem selection, hollow-verb stems (4 classes), Form I imperfective stem from a stored vowel, 5 WFG rules, StemPackage export, API and lab.

Not implemented or deferred:
- Full inflection, paradigms, clitic attachment and morphophonology of affixes (M7).
- Generating all possible Arabic forms; M6 only serves attested, stored entries (LR-05).
- Replacing M5 root-and-pattern analysis; M6 only links to M5 roots and measures.
- Dataset beyond 16 entries; no external resources (CAMeL Morph, Arramooz, Qutrub, Arabic Stopwords) are integrated.
- Database persistence; the repository is in-memory.
- Browser/end-to-end automated tests.
- A dedicated backend test file for the lexicon API endpoints: none exists. Endpoint behaviour was checked on 2026-11-10 with a TestClient script run inside the backend container and is not a saved regression test.
- Classical, Quranic and dialectal profiles; MSA only.
- Doubly weak, geminate and hamzated verb handling beyond stored stems.

Verification status: M6 data is source-checked against Soudi et al. (2007) only. Teacher verification is pending. "Source-supported" and "source-checked" are not equivalent to teacher-verified. External lexical resources must not become MIZAN's own verified knowledge without verification. Type 2 entries are independently representable without roots or M5 derivation (LR-04).

Known code-level observations (no change made in T05):
- `resolve_stem` converts every exception to HTTP 400; its docstring mentions 500 for unexpected errors, which the code does not do.
- A comment in `api/v1/lexicon.py` says the repository is instantiated per request; it is a module-level singleton.
- The comment in `frontend/src/app/modules.ts` says "nothing is implemented yet", which is outdated; the `status` field is authoritative.

## 15. M5, M6, M7 and M9 Responsibilities

- **M5 Root-and-Pattern Engine:** abstract roots, measures and non-concatenative combination. No part of speech, gender or inflection.
- **M6 Lexical Morphology Lab:** attested lexical entries, stored stems and allostems, compounds, w-specifiers, stem-level selection. Supplies a StemPackage. No inflection.
- **M7 Inflectional Morphology Engine (التصريف):** consumes StemPackage and performs affixation and inflection.
- **M9 Arabic Word Analyzer and Generator:** user-facing analysis and generation across the engines; it consumes M5, M6 and M7 and must not reimplement them.

## 16. M6-to-M7 Handover

M7 title: Inflectional Morphology Engine, المورفولوجيا التصريفية.

Proposed M7 responsibilities: nominal and verbal inflection; person, number, gender; tense and aspect; mood and voice; case and state; agreement; affixation and clitics; morphophonological changes; weak, hollow, geminate and hamzated verb inflection.

Integration boundary:
- M7 requests a stem by calling the M6 engine (`StemSelectionRequest`, via `POST /stems/resolve` or the `StemEngine`) and consumes the `StemPackage` in `EngineStemResult.package`.
- Fields confirmed in the captured API output: `entry_id`, `lemma`, `selected_stem`, `stem_role`, `pos`, `declension`, `plural_strategy`, `transitivity`, `admits_passive`, `admits_sound_plural`. The captured output was truncated; the authoritative field list, types and optionality are in `backend/app/schemas/lexicon.py`. Nominal fields are null for verbs and verbal fields are null for nouns.
- `package` may be null when `success` is false; M7 must check `success` and `issues`.
- `wfg_results` and `operation_record` provide the audit trail for stem choice and rule status.
- The StemPackage schema was not changed in T05 and no defect was found in it.

M7 must not duplicate the M5 engine, the M6 repository or entry database, or M6 stem-selection logic. Outside M6: affix selection, clitic attachment, paradigm generation, case and state endings.

## 17. Corrections to Earlier Sections

- Section 3 proposes `StemSlot` and `stem_slot`; the implementation uses `StemRole` and `stem_role` (see `StemSelectionRequest.target_role` and the StemPackage output).
- Section 4.1 proposes `repository/`, `morphophonology/`, `grammar_lexis/` and `services/exporter.py`. The implementation is flat: `lexicon/{engine,selection,hollow,apophony,wfg,lookup,errors}.py` and `lexicon/reference/data.py`. There is no separate exporter; the M7 handoff is the StemPackage in the engine result.
- Section 10.1 states 22 schema tests while section 11.2 states 29; 29 is the later figure.
- Section 11 reports 52 M6 tests (23 engine + 29 schema). This was confirmed on 2026-11-10 by `pytest -k lexicon` (52 passed). An earlier captured run showed 63 tests under a different, unrecorded selector that also matched some M5 test files; that figure is not used.
