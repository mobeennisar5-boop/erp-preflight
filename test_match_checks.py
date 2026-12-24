from match_checks import find_different_customers, find_missing_orders, find_over_invoiced_orders

ORDERS = [{"id": "SO-1", "customer_id": "C1", "total": "1000"}]


def make_invoice(order_id="SO-1", customer_id="C1", total="1000"):
    return {"id": "INV-1", "order_id": order_id, "customer_id": customer_id, "total": total}


def test_correct_invoice_has_no_problems():
    invoices = [make_invoice()]

    assert find_missing_orders(ORDERS, invoices) == []
    assert find_different_customers(ORDERS, invoices) == []
    assert find_over_invoiced_orders(ORDERS, invoices) == []


def test_x1_finds_order_that_does_not_exist():
    problems = find_missing_orders(ORDERS, [make_invoice(order_id="SO-9")])

    assert len(problems) == 1


def test_x1_ignores_invoice_without_order():
    problems = find_missing_orders(ORDERS, [make_invoice(order_id="")])

    assert problems == []


def test_x2_finds_different_customer():
    problems = find_different_customers(ORDERS, [make_invoice(customer_id="C2")])

    assert len(problems) == 1


def test_x3_adds_all_invoices_of_one_order():
    invoices = [make_invoice(total="600"), make_invoice(total="600")]

    problems = find_over_invoiced_orders(ORDERS, invoices)

    assert problems[0]["extra"] == "200"


def test_x3_allows_one_rupee_difference():
    problems = find_over_invoiced_orders(ORDERS, [make_invoice(total="1001")])

    assert problems == []