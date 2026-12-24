import csv
from pathlib import Path

from mcp.server import MCPServer

from checks import find_same_name, find_same_tax_id, find_similar_names
from missing_checks import find_missing_group_or_territory, find_missing_tax_id

DATA_FOLDER = Path(__file__).parent / "data"

mcp = MCPServer("ERP Preflight")


def read_csv(file_name):
    with open(DATA_FOLDER / file_name, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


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
    }


if __name__ == "__main__":
    mcp.run()