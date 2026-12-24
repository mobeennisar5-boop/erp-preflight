from line_checks import find_wrong_invoice_totals

INVOICES = [{"id": "INV-1", "total": "1000"}]


def test_x4_accepts_correct_total():
    lines = [
        {"invoice_id": "INV-1", "qty": "2", "rate": "300"},
        {"invoice_id": "INV-1", "qty": "1", "rate": "400"},
    ]

    assert find_wrong_invoice_totals(INVOICES, lines) == []


def test_x4_finds_total_that_is_too_high():
    lines = [{"invoice_id": "INV-1", "qty": "1", "rate": "700"}]

    problems = find_wrong_invoice_totals(INVOICES, lines)

    assert problems[0]["difference"] == "300"


def test_x4_finds_total_that_is_too_low():
    lines = [{"invoice_id": "INV-1", "qty": "1", "rate": "1500"}]

    problems = find_wrong_invoice_totals(INVOICES, lines)

    assert problems[0]["difference"] == "500"


def test_x4_finds_invoice_with_no_lines():
    problems = find_wrong_invoice_totals(INVOICES, [])

    assert len(problems) == 1