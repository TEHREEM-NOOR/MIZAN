"""M6 Lexical/Stem-Based Morphology Lab package.

This module owns:
- Lexical entries and stored stem records
- Morphological compounds and lexical freezing
- Type 1 and Type 2 stem classifications
- Word-specifier metadata (w-specifiers)
- Initial verified MSA reference datasets
- Stem-based morphology engine, hollow verb rules, apophony, and WFG evaluator
"""

from app.lexicon.engine import StemEngine
from app.lexicon.errors import (
    LexicalEntryNotFoundError,
    LexiconError,
    MorphophonemicError,
    StemSelectionError,
    WFGEvaluationError,
)
from app.lexicon.lookup import LexicalRepository
from app.lexicon.selection import select_stem
from app.lexicon.wfg import WFGEvaluator

__all__ = [
    "StemEngine",
    "LexicalRepository",
    "WFGEvaluator",
    "select_stem",
    "LexiconError",
    "LexicalEntryNotFoundError",
    "StemSelectionError",
    "MorphophonemicError",
    "WFGEvaluationError",
]
