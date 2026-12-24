from missing_checks import find_missing_group_or_territory, find_missing_tax_id


def test_m1_finds_company_without_tax_id():
    records = [{"id": "C1", "name": "City Pharmacy", "tax_id": "", "type": "Company"}]

    problems = find_missing_tax_id(records)

    assert len(problems) == 1


def test_m1_ignores_person_without_tax_id():
    records = [{"id": "C1", "name": "Bismillah Store", "tax_id": "", "type": "Individual"}]

    problems = find_missing_tax_id(records)

    assert problems == []


def test_m2_lists_every_empty_field():
    records = [{"id": "C1", "name": "Al Noor Traders", "group": "", "territory": " "}]

    warnings = find_missing_group_or_territory(records)

    assert warnings[0]["missing"] == ["group", "territory"]


def test_m2_ignores_complete_customer():
    records = [{"id": "C1", "name": "Ali Traders", "group": "Wholesale", "territory": "Kotli"}]

    warnings = find_missing_group_or_territory(records)

    assert warnings == []