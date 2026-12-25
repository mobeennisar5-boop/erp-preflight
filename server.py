import csv
from pathlib import Path
from typing import Literal

from mcp.server import MCPServer

from checks import find_same_name, find_same_tax_id, find_similar_names
from erpnext_report import compare_with_erpnext
from item_checks import find_items_without_price, find_missing_item_fields
from line_checks import find_wrong_invoice_totals
from match_checks import find_different_customers, find_missing_orders, find_over_invoiced_orders
from missing_checks import find_missing_group_or_territory, find_missing_tax_id
from report import make_report

DATA_FOLDER = Path(__file__).parent / "data"

FILES = {
    "customer": "customers.csv",
    "supplier": "suppliers.csv",
    "item": "items.csv",
}

RecordType = Literal["customer", "supplier", "item"]

mcp = MCPServer("ERP Preflight")


def read_csv(file_name):
    with open(DATA_FOLDER / file_name, encoding="utf-8-sig", newline="") as file:
        records = list(csv.DictReader(file))

    if len(records) == 0:
        raise ValueError(f"{file_name} has no records")

    return records


@mcp.tool()
def find_duplicates(record_type: RecordType) -> dict:
    """Find records that may be entered twice: same tax ID (D1, not for items), same name after cleaning (D2), or almost the same name (D3, warning only)."""
    records = read_csv(FILES[record_type])
    tax_problems = []
    blank_ids = []

    if record_type != "item":
        tax_problems, blank_ids = find_same_tax_id(records)

    return {
        "record_type": record_type,
        "total_records": len(records),
        "problems": tax_problems + find_same_name(records),
        "warnings": find_similar_names(records),
        "skipped": {"rule": "D1", "reason": "tax ID is empty", "records": blank_ids},
    }


@mcp.tool()
def find_missing_fields(record_type: RecordType) -> dict:
    """Find records with important empty fields: supplier or company customer with no tax ID (M1), customer with no group or territory (M2, warning only), item with no group or unit (M3), item with no price (M4, warning only)."""
    records = read_csv(FILES[record_type])

    if record_type == "customer":
        problems = find_missing_tax_id(records)
        warnings = find_missing_group_or_territory(records)
    elif record_type == "supplier":
        problems = find_missing_tax_id(records, skip_people=False)
        warnings = []
    else:
        problems = find_missing_item_fields(records)
        warnings = find_items_without_price(records)

    return {
        "record_type": record_type,
        "total_records": len(records),
        "problems": problems,
        "warnings": warnings,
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
        "customer duplicates": lambda: find_duplicates("customer"),
        "supplier duplicates": lambda: find_duplicates("supplier"),
        "item duplicates": lambda: find_duplicates("item"),
        "customer missing fields": lambda: find_missing_fields("customer"),
        "supplier missing fields": lambda: find_missing_fields("supplier"),
        "item missing fields": lambda: find_missing_fields("item"),
        "orders and invoices": match_modules,
    })


@mcp.tool()
def check_against_erpnext() -> dict:
    """Before import, find customers, suppliers and items in the CSV files that already exist in live ERPNext: item code already used (CODE), same tax ID (D1), same name (D2) or almost the same name (D3, warning only). Always tell the user how many ERPNext records were compared. READY here does not cover the other checks in go_live_report."""
    compared = {}

    def check(record_type):
        csv_records = read_csv(FILES[record_type])
        result = compare_with_erpnext(csv_records, record_type)
        compared[record_type] = result["compared"]
        return result

    report = make_report({
        "customers in ERPNext": lambda: check("customer"),
        "suppliers in ERPNext": lambda: check("supplier"),
        "items in ERPNext": lambda: check("item"),
    }, scope="customers, suppliers and items that already exist in ERPNext only")

    return {**report, "compared": compared}


if __name__ == "__main__":
    mcp.run()