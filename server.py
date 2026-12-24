import csv
from pathlib import Path

from mcp.server import MCPServer

from checks import find_same_name, find_same_tax_id, find_similar_names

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
        "checked": len(customers),
        "problems": tax_problems + name_problems,
        "warnings": find_similar_names(customers),
        "not_checked": blank_ids,
    }


if __name__ == "__main__":
    mcp.run()