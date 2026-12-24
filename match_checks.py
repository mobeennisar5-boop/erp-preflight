from decimal import Decimal

ALLOWED_DIFFERENCE = Decimal("1")


def find_missing_orders(orders, invoices):
    order_ids = [order["id"] for order in orders]
    problems = []

    for invoice in invoices:
        order_id = invoice["order_id"]

        if order_id != "" and order_id not in order_ids:
            problems.append({"rule": "X1", "invoice": invoice["id"], "missing_order": order_id})

    return problems


def find_different_customers(orders, invoices):
    order_customers = {order["id"]: order["customer_id"] for order in orders}
    problems = []

    for invoice in invoices:
        order_id = invoice["order_id"]

        if order_id not in order_customers:
            continue

        if invoice["customer_id"] != order_customers[order_id]:
            problems.append({
                "rule": "X2",
                "invoice": invoice["id"],
                "invoice_customer": invoice["customer_id"],
                "order": order_id,
                "order_customer": order_customers[order_id],
            })

    return problems


def find_over_invoiced_orders(orders, invoices):
    problems = []

    for order in orders:
        order_total = Decimal(order["total"])
        invoice_total = Decimal("0")
        invoice_ids = []

        for invoice in invoices:
            if invoice["order_id"] == order["id"]:
                invoice_total += Decimal(invoice["total"])
                invoice_ids.append(invoice["id"])

        if invoice_total - order_total > ALLOWED_DIFFERENCE:
            problems.append({
                "rule": "X3",
                "order": order["id"],
                "order_total": str(order_total),
                "invoice_total": str(invoice_total),
                "extra": str(invoice_total - order_total),
                "invoices": invoice_ids,
            })

    return problems