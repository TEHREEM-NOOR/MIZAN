import unicodedata

MAX_TEXT_LENGTH = 1000

# Invisible formatting characters that occur legitimately in Arabic text.
# Other "Cf" characters (for example bidi overrides) are rejected.
_ALLOWED_FORMAT_CHARS = {
    "\u200c",  # zero width non-joiner
    "\u200d",  # zero width joiner
    "\u200e",  # left-to-right mark
    "\u200f",  # right-to-left mark
    "\u061c",  # Arabic letter mark
}


def is_arabic_letter(ch: str) -> bool:
    """True for characters whose Unicode name starts with 'ARABIC LETTER'."""
    return unicodedata.name(ch, "").startswith("ARABIC LETTER")


def validate_arabic_text(value: str) -> str:
    """Check Arabic input and return it UNCHANGED.

    This function never normalizes, strips or reorders anything.
    """
    if not value.strip():
        raise ValueError("Text must not be empty.")
    if len(value) > MAX_TEXT_LENGTH:
        raise ValueError(f"Text must not exceed {MAX_TEXT_LENGTH} characters.")
    for ch in value:
        category = unicodedata.category(ch)
        if category == "Cc" or (category == "Cf" and ch not in _ALLOWED_FORMAT_CHARS):
            raise ValueError(
                f"Text contains a disallowed control character (U+{ord(ch):04X})."
            )
    if not any(is_arabic_letter(ch) for ch in value):
        raise ValueError("Text must contain at least one Arabic letter.")
    return value