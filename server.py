import csv
from pathlib import Path

from mcp.server import MCPServer

from checks import find_same_name, find_same_tax_id, find_similar_names
from line_checks import find_wrong_invoice_totals
from match_checks import find_different_customers, find_missing_orders, find_over_invoiced_orders
from missing_checks import find_missing_group_or_territory, find_missing_tax_id
from report import make_report

DATA_FOLDER = Path(__file__).parent / "data"

mcp = MCPServer("ERP Preflight")


def read_csv(file_name):
    with open(DATA_FOLDER / file_name, encoding="utf-8-sig", newline="") as file:
        records = list(csv.DictReader(file))

    if len(records) == 0:
        raise ValueError(f"{file_name} has no records")

    return records


@mcp.tool()
def find_duplicates() -> dict:
    """Find customers that may be entered twice: same tax ID (D1), same name after cleaning (D2), or almost the same name (D3, warning only)."""
    customers = read_csv("customers.csv")
    tax_problems, blank_ids = find_same_tax_id(customers)
    name_problems = find_same_name(customers)
    return {
        "total_customers": len(customers),
        "problems": tax_problems + name_problems,
        "warnings": find_similar_names(customers),
        "skipped": {"rule": "D1", "reason": "tax ID is empty", "records": blank_ids},
    }


@mcp.tool()
def find_missing_fields() -> dict:
    """Find customers with important empty fields: a company with no tax ID (M1), or no group or territory (M2, warning only)."""
    customers = read_csv("customers.csv")
    return {
        "total_customers": len(customers),
        "problems": find_missing_tax_id(customers),
        "warnings": find_missing_group_or_territory(customers),
        "skipped": {"reason": "", "records": []},
    }


@mcp.tool()
def match_modules() -> dict:
    """Compare sales invoices with sales orders: order does not exist (X1), different customers (X2), invoices add up to more than the order (X3), or invoice lines do not add up to the invoice total (X4)."""
    orders = read_csv("orders.csv")
    invoices = read_csv("invoices.csv")
    lines = read_csv("invoice_lines.csv")
    no_order_ids = [invoice["id"] for invoice in invoices if invoice["order_id"] == ""]
    return {
        "total_orders": len(orders),
        "total_invoices": len(invoices),
        "problems": find_missing_orders(orders, invoices)
        + find_different_customers(orders, invoices)
        + find_over_invoiced_orders(orders, invoices)
        + find_wrong_invoice_totals(invoices, lines),
        "warnings": [],
        "skipped": {"rule": "X1, X2, X3", "reason": "invoice has no order ID", "records": no_order_ids},
    }


@mcp.tool()
def go_live_report() -> dict:
    """Run every check and say if the data is READY, NOT READY or INCOMPLETE for go-live. Use this when someone asks if the data is ready."""
    return make_report({
        "find_duplicates": find_duplicates,
        "find_missing_fields": find_missing_fields,
        "match_modules": match_modules,
    })


if __name__ == "__main__":
    mcp.run()