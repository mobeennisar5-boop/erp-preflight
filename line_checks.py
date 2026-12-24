from decimal import Decimal

ALLOWED_DIFFERENCE = Decimal("1")


def find_wrong_invoice_totals(invoices, lines):
    problems = []

    for invoice in invoices:
        invoice_total = Decimal(invoice["total"])
        lines_total = Decimal("0")

        for line in lines:
            if line["invoice_id"] == invoice["id"]:
                lines_total += Decimal(line["qty"]) * Decimal(line["rate"])

        difference = abs(invoice_total - lines_total)

        if difference > ALLOWED_DIFFERENCE:
            problems.append({
                "rule": "X4",
                "invoice": invoice["id"],
                "invoice_total": str(invoice_total),
                "lines_total": str(lines_total),
                "difference": str(difference),
            })

    return problems