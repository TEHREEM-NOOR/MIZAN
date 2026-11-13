import pytest
from pydantic import ValidationError

from app.schemas.inflection import (
    IMPERATIVE_SLOT_IDS,
    VERBAL_PARADIGM_SLOTS,
    VerbalParadigmSlot,
    get_imperative_paradigm_slots,
    get_verbal_paradigm_slot,
)


EXPECTED_SLOTS = {
    "third_singular_masculine": ("third", "singular", "masculine"),
    "third_singular_feminine": ("third", "singular", "feminine"),
    "third_dual_masculine": ("third", "dual", "masculine"),
    "third_dual_feminine": ("third", "dual", "feminine"),
    "third_plural_masculine": ("third", "plural", "masculine"),
    "third_plural_feminine": ("third", "plural", "feminine"),
    "second_singular_masculine": ("second", "singular", "masculine"),
    "second_singular_feminine": ("second", "singular", "feminine"),
    "second_dual_shared": ("second", "dual", None),
    "second_plural_masculine": ("second", "plural", "masculine"),
    "second_plural_feminine": ("second", "plural", "feminine"),
    "first_singular_shared": ("first", "singular", None),
    "first_plural_shared": ("first", "plural", None),
}


def test_msa_verbal_paradigm_contains_exactly_thirteen_slots():
    assert len(VERBAL_PARADIGM_SLOTS) == 13
    assert {slot.slot_id for slot in VERBAL_PARADIGM_SLOTS} == set(EXPECTED_SLOTS)


@pytest.mark.parametrize(("slot_id", "expected_features"), EXPECTED_SLOTS.items())
def test_each_verbal_slot_has_correct_grammatical_features(slot_id, expected_features):
    slot = get_verbal_paradigm_slot(slot_id)
    assert (slot.person, slot.number, slot.gender) == expected_features


def test_shared_gender_slots_are_represented_with_none():
    assert get_verbal_paradigm_slot("second_dual_shared").gender is None
    assert get_verbal_paradigm_slot("first_singular_shared").gender is None
    assert get_verbal_paradigm_slot("first_plural_shared").gender is None


def test_only_second_person_slots_are_imperative_eligible():
    eligible = {
        slot.slot_id for slot in VERBAL_PARADIGM_SLOTS
        if slot.imperative_eligible
    }
    assert eligible == set(IMPERATIVE_SLOT_IDS)
    assert len(eligible) == 5


def test_imperative_inventory_contains_five_slots():
    slots = get_imperative_paradigm_slots()
    assert len(slots) == 5
    assert {slot.slot_id for slot in slots} == set(IMPERATIVE_SLOT_IDS)
    assert all(slot.person == "second" for slot in slots)


def test_third_person_slot_cannot_be_marked_imperative_eligible():
    with pytest.raises(ValidationError):
        VerbalParadigmSlot(
            slot_id="third_singular_masculine",
            person="third",
            number="singular",
            gender="masculine",
            imperative_eligible=True,
        )


def test_slot_identifier_cannot_be_assigned_inconsistent_features():
    with pytest.raises(ValidationError):
        VerbalParadigmSlot(
            slot_id="third_singular_masculine",
            person="third",
            number="singular",
            gender="feminine",
            imperative_eligible=False,
        )


def test_second_dual_requires_shared_gender_representation():
    with pytest.raises(ValidationError):
        VerbalParadigmSlot(
            slot_id="second_dual_shared",
            person="second",
            number="dual",
            gender="masculine",
            imperative_eligible=True,
        )


def test_unknown_slot_identifier_is_rejected():
    with pytest.raises(ValidationError):
        VerbalParadigmSlot(
            slot_id="second_dual_masculine",
            person="second",
            number="dual",
            gender="masculine",
            imperative_eligible=True,
        )
