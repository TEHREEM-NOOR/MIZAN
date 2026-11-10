"""Load the versioned reference datasets (JSON) and check them against each other.

The datasets are data, not code: patterns.json, root_classes.json and
rules.json live in the data/ folder next to this module. They are validated
by the schemas in app.schemas.root_pattern_reference on every load. Returned
objects are deep copies, so callers cannot change the cached data.
"""

import json
from functools import lru_cache
from pathlib import Path

from app.schemas.root_pattern_reference import (
    PatternInventory,
    PatternRecord,
    RootClassInventory,
    RuleInventory,
)

DATA_DIR = Path(__file__).resolve().parent / "data"


def _read(name: str) -> dict:
    # utf-8-sig tolerates a byte-order mark added by some Windows editors.
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8-sig"))


@lru_cache(maxsize=1)
def _patterns() -> PatternInventory:
    return PatternInventory.model_validate(_read("patterns.json"))


@lru_cache(maxsize=1)
def _classes() -> RootClassInventory:
    return RootClassInventory.model_validate(_read("root_classes.json"))


@lru_cache(maxsize=1)
def _rules() -> RuleInventory:
    return RuleInventory.model_validate(_read("rules.json"))


def load_patterns() -> PatternInventory:
    return _patterns().model_copy(deep=True)


def load_root_classes() -> RootClassInventory:
    return _classes().model_copy(deep=True)


def load_rules() -> RuleInventory:
    return _rules().model_copy(deep=True)


def get_pattern(pattern_id: str) -> PatternRecord | None:
    for record in _patterns().patterns:
        if record.pattern_id == pattern_id:
            return record.model_copy(deep=True)
    return None


def check_cross_references() -> list[str]:
    """Return a list of problems between the three datasets (empty when consistent)."""
    patterns, classes, rules = _patterns(), _classes(), _rules()
    problems: list[str] = []
    pattern_ids = {p.pattern_id for p in patterns.patterns}
    class_ids = {c.class_id for c in classes.classes}
    rule_ids = {r.rule_id for r in rules.rules}
    affected: dict[str, set[str]] = {}
    for rule in rules.rules:
        for pid in rule.affected_pattern_ids:
            if pid not in pattern_ids:
                problems.append(f"{rule.rule_id} names unknown pattern {pid}.")
            affected.setdefault(pid, set()).add(rule.rule_id)
        for cid in rule.related_root_classes:
            if cid not in class_ids:
                problems.append(f"{rule.rule_id} names unknown root class {cid}.")
    for record in patterns.patterns:
        listed = set(record.rule_ids)
        if not listed <= rule_ids:
            problems.append(f"{record.pattern_id} lists unknown rules {sorted(listed - rule_ids)}.")
        if listed != affected.get(record.pattern_id, set()):
            problems.append(f"{record.pattern_id}.rule_ids does not match the rules that name it.")
    return problems