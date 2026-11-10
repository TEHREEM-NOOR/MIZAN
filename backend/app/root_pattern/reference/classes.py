"""Map the engine's root classification onto the inventory's root classes.

A root can have several properties at once, so the result is a LIST of class
ids, never one exclusive class. The mapping is read from root_classes.json;
nothing here changes or extends the engine's classification rules.
"""

from app.root_pattern.reference.loader import load_root_classes
from app.schemas.root_classification import RootClassification


def inventory_classes_for(result: RootClassification) -> list[str]:
    """Inventory class ids that apply to a classification result.

    A failed classification gives an empty list (it never becomes a class).
    Quadriliteral roots only get 'sound' or 'hamzated': the engine defines no
    positional classes for four radicals (RC-10).
    """
    if not result.success:
        return []
    inventory = {c.class_id: c for c in load_root_classes().classes}
    properties = set(result.properties)
    weak = set(result.weak_positions)
    found: list[str] = []
    if result.arity == 4:
        if "hamzated" in properties:
            found.append("RCL-HAMZATED")
        if not properties and not weak:
            found.append("RCL-SOUND")
        return found
    if not properties:
        return ["RCL-SOUND"]
    for class_id, record in inventory.items():
        if not record.engine_properties:
            continue
        if record.class_id.startswith("RCL-LAFEEF"):
            if set(record.positions) <= weak:
                found.append(class_id)
        elif set(record.engine_properties) <= properties and len(record.engine_properties) == 1:
            found.append(class_id)
    return found