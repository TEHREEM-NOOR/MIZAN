"""M6 Lexicon Domain Exceptions."""


class LexiconError(Exception):
    """Base exception for all M6 Lexicon engine errors."""

    def __init__(self, message: str, code: str = "LEXICON_ERROR") -> None:
        super().__init__(message)
        self.message = message
        self.code = code


class LexicalEntryNotFoundError(LexiconError):
    """Raised when a requested lexical entry ID does not exist."""

    def __init__(self, entry_id: str) -> None:
        super().__init__(
            f"Lexical entry '{entry_id}' was not found in the repository.",
            code="ENTRY_NOT_FOUND",
        )
        self.entry_id = entry_id


class StemSelectionError(LexiconError):
    """Raised when no suitable stem can be selected for the requested criteria."""

    def __init__(self, message: str, code: str = "STEM_SELECTION_FAILED") -> None:
        super().__init__(message, code=code)


class MorphophonemicError(LexiconError):
    """Raised when a morphophonemic operation fails or encounters invalid input."""

    def __init__(self, message: str, code: str = "MORPHOPHONEMIC_ERROR") -> None:
        super().__init__(message, code=code)


class WFGEvaluationError(LexiconError):
    """Raised when Word-Formatives Grammar evaluation encounters a strict violation."""

    def __init__(self, message: str, rule_id: str, code: str = "WFG_VIOLATION") -> None:
        super().__init__(f"WFG Rule '{rule_id}' violation: {message}", code=code)
        self.rule_id = rule_id
