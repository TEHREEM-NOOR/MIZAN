"""M6 Lexical Entry Repository and Lookup Service."""

from app.lexicon.errors import LexicalEntryNotFoundError
from app.lexicon.reference.data import INITIAL_LEXICAL_ENTRIES
from app.schemas.lexicon import LexicalEntry, PartOfSpeech, StemCategory


class LexicalRepository:
    """Repository for registered and verified lexical entries."""

    def __init__(self, entries: list[LexicalEntry] | None = None) -> None:
        self._entries: dict[str, LexicalEntry] = {}
        source_entries = entries if entries is not None else INITIAL_LEXICAL_ENTRIES
        for entry in source_entries:
            self.register(entry)

    def register(self, entry: LexicalEntry) -> None:
        """Register a lexical entry."""
        self._entries[entry.entry_id] = entry

    def get_entry(self, entry_id: str) -> LexicalEntry:
        """Retrieve an entry by ID or raise LexicalEntryNotFoundError."""
        entry = self._entries.get(entry_id)
        if entry is None:
            raise LexicalEntryNotFoundError(entry_id)
        return entry

    def exists(self, entry_id: str) -> bool:
        """Check whether an entry ID is registered."""
        return entry_id in self._entries

    def all_entries(self) -> list[LexicalEntry]:
        """Return all registered lexical entries."""
        return list(self._entries.values())

    def search(
        self,
        lemma: str | None = None,
        unvocalized_lemma: str | None = None,
        pos: PartOfSpeech | None = None,
        stem_category: StemCategory | None = None,
    ) -> list[LexicalEntry]:
        """Filter entries by search criteria."""
        results: list[LexicalEntry] = []
        for entry in self._entries.values():
            if lemma is not None and entry.lemma != lemma:
                continue
            if unvocalized_lemma is not None and entry.unvocalized_lemma != unvocalized_lemma:
                continue
            if pos is not None and entry.pos != pos:
                continue
            if stem_category is not None and entry.stem_category != stem_category:
                continue
            results.append(entry)
        return results

    def __len__(self) -> int:
        return len(self._entries)
