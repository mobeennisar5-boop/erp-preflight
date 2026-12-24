from checks import find_same_name, find_same_tax_id


def test_d1_ignores_dash():
    records = [
        {"id": "C1", "name": "Ali Traders", "tax_id": "1234567-1"},
        {"id": "C2", "name": "Ali Traders Lahore", "tax_id": "12345671"},
    ]

    problems, blank_ids = find_same_tax_id(records)

    assert len(problems) == 1
    assert blank_ids == []


def test_d1_blank_tax_ids_are_not_duplicates():
    records = [
        {"id": "C1", "name": "City Pharmacy", "tax_id": ""},
        {"id": "C2", "name": "Bismillah Store", "tax_id": ""},
    ]

    problems, blank_ids = find_same_tax_id(records)

    assert problems == []
    assert blank_ids == ["C1", "C2"]


def test_d2_ignores_company_words():
    records = [
        {"id": "C1", "name": "Kashmir Textiles"},
        {"id": "C2", "name": "KASHMIR TEXTILES Private Limited"},
    ]

    problems = find_same_name(records)

    assert len(problems) == 1


def test_d2_different_names_are_not_duplicates():
    records = [
        {"id": "C1", "name": "Noor Foods"},
        {"id": "C2", "name": "City Pharmacy"},
    ]

    problems = find_same_name(records)

    assert problems == []