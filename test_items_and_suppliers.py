from item_checks import find_items_without_price, find_missing_item_fields
from missing_checks import find_missing_tax_id


def make_item(group="Food", unit="Bag", price="5000"):
    return {"id": "I1", "name": "Rice Bag", "group": group, "unit": unit, "price": price}


def test_complete_item_has_no_problems():
    items = [make_item()]

    assert find_missing_item_fields(items) == []
    assert find_items_without_price(items) == []


def test_m3_finds_item_without_unit():
    problems = find_missing_item_fields([make_item(unit="")])

    assert problems[0]["missing"] == ["unit"]


def test_m4_finds_empty_and_zero_price():
    warnings = find_items_without_price([make_item(price=""), make_item(price="0")])

    assert len(warnings) == 2


def test_m1_finds_supplier_without_tax_id():
    suppliers = [{"id": "S1", "name": "Lahore Medicine Supply", "tax_id": ""}]

    problems = find_missing_tax_id(suppliers, skip_people=False)

    assert len(problems) == 1