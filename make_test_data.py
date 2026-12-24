import copy
import csv
from pathlib import Path

FOLDER = Path(__file__).parent / "benchmark"

PLACES = ["Rehman", "Chenab", "Neelum", "Margalla", "Karakoram", "Shalimar", "Indus", "Khyber", "Makran", "Thar", "Swat"]
SHOPS = ["Traders", "Foods", "Textiles", "Pharmacy", "Electronics"]
FACTORIES = ["Mills", "Packaging", "Chemicals"]
COLOURS = ["Red", "Blue", "Green", "White", "Black"]
PRODUCTS = ["Notebook", "Water Bottle", "Umbrella", "Helmet", "Curtain", "Pillow"]

SPECIAL_CUSTOMERS = ["Blue Star Electronics", "Khan Brothers Motors", "Shah and Sons", "Pakistan Steel Works", "Jhelum Cement"]
SPECIAL_SUPPLIERS = ["Mirpur Medical Supply", "Ravi Textiles"]
SPECIAL_ITEMS = ["Ceiling Fan 56 Inch", "Cotton Bedsheet Double"]


def make_clean_data():
    customer_names = SPECIAL_CUSTOMERS + [f"{place} {shop}" for place in PLACES for shop in SHOPS]
    supplier_names = SPECIAL_SUPPLIERS + [f"{place} {factory}" for place in PLACES for factory in FACTORIES]
    item_names = SPECIAL_ITEMS + [f"{colour} {product}" for product in PRODUCTS for colour in COLOURS]

    data = {"customers": [], "suppliers": [], "items": [], "orders": [], "invoices": [], "invoice_lines": []}

    for number, name in enumerate(customer_names, start=1):
        data["customers"].append({"id": f"CUST-{number:03}", "name": name, "tax_id": f"{1000000 + number}-1", "type": "Company", "group": "Retail", "territory": "Lahore"})

    for number, name in enumerate(supplier_names, start=1):
        data["suppliers"].append({"id": f"SUPP-{number:03}", "name": name, "tax_id": f"{2000000 + number}-2"})

    for number, name in enumerate(item_names, start=1):
        data["items"].append({"id": f"ITEM-{number:03}", "name": name, "group": "General", "unit": "Piece", "price": str(100 * number)})

    for number in range(1, 61):
        customer_id = f"CUST-{number:03}"
        rate = 100 * number
        data["orders"].append({"id": f"SO-{number:03}", "customer_id": customer_id, "total": str(rate * 10)})
        data["invoices"].append({"id": f"INV-{number:03}", "order_id": f"SO-{number:03}", "customer_id": customer_id, "total": str(rate * 10)})
        data["invoice_lines"].append({"invoice_id": f"INV-{number:03}", "item": "Red Notebook", "qty": "10", "rate": str(rate)})

    return data


def plant_errors(clean):
    data = copy.deepcopy(clean)
    key = []

    def add_to_key(kind, rule, first_id, second_id=""):
        key.append({"kind": kind, "rule": rule, "first_id": first_id, "second_id": second_id})

    def add_copy(kind, rule, table, original_id, new_name=None, same_tax_id=False):
        original = next(row for row in data[table] if row["id"] == original_id)
        number = len(data[table]) + 1
        new_row = dict(original)
        new_row["id"] = f"{original_id[:4]}-{number:03}"
        new_row["name"] = new_name

        if "tax_id" in new_row:
            new_row["tax_id"] = original["tax_id"].replace("-", "") if same_tax_id else f"{9000000 + number}-9"

        data[table].append(new_row)
        add_to_key(kind, rule, original_id, new_row["id"])

    # 10 exact duplicates
    add_copy("exact", "D1", "customers", "CUST-010", "Sunrise Bakers", same_tax_id=True)
    add_copy("exact", "D1", "customers", "CUST-011", "Mountain View Hotel", same_tax_id=True)
    add_copy("exact", "D1", "customers", "CUST-012", "Zam Zam Stationers", same_tax_id=True)
    add_copy("exact", "D1", "suppliers", "SUPP-010", "Falcon Logistics", same_tax_id=True)
    add_copy("exact", "D1", "suppliers", "SUPP-011", "Green Valley Seeds", same_tax_id=True)
    add_copy("exact", "D2", "customers", "CUST-013", data["customers"][12]["name"].upper() + " PVT. LTD.")
    add_copy("exact", "D2", "customers", "CUST-014", data["customers"][13]["name"] + " Private Limited")
    add_copy("exact", "D2", "suppliers", "SUPP-012", data["suppliers"][11]["name"].lower() + " ltd")
    add_copy("exact", "D2", "items", "ITEM-010", data["items"][9]["name"].upper())
    add_copy("exact", "D2", "items", "ITEM-011", data["items"][10]["name"].replace(" ", "-"))

    # 10 tricky duplicates
    add_copy("tricky", "D", "customers", "CUST-006", "Rahman Traders")
    add_copy("tricky", "D", "customers", "CUST-001", "Bluestar Electronics")
    add_copy("tricky", "D", "customers", "CUST-002", "Motors Khan Brothers")
    add_copy("tricky", "D", "customers", "CUST-003", "Shah & Sons")
    add_copy("tricky", "D", "customers", "CUST-004", "PSW")
    add_copy("tricky", "D", "customers", "CUST-005", "Jhelum Cement Company")
    add_copy("tricky", "D", "suppliers", "SUPP-001", "Mirpur Med Supply")
    add_copy("tricky", "D", "suppliers", "SUPP-002", "Ravi Textile")
    add_copy("tricky", "D", "items", "ITEM-001", "Ceiling Fan 56in")
    add_copy("tricky", "D", "items", "ITEM-002", "Cotton Bed Sheet Double")

    # 15 missing fields
    empty_fields = [
        ("M1", "customers", 20, "tax_id"), ("M1", "customers", 21, "tax_id"), ("M1", "customers", 22, "tax_id"),
        ("M1", "suppliers", 20, "tax_id"), ("M1", "suppliers", 21, "tax_id"),
        ("M2", "customers", 23, "group"), ("M2", "customers", 24, "territory"), ("M2", "customers", 25, "group"),
        ("M3", "items", 20, "group"), ("M3", "items", 21, "unit"), ("M3", "items", 22, "group"), ("M3", "items", 23, "unit"),
        ("M4", "items", 24, "price"), ("M4", "items", 25, "price"), ("M4", "items", 26, "price"),
    ]

    for rule, table, position, field in empty_fields:
        data[table][position][field] = ""
        add_to_key("missing", rule, data[table][position]["id"])

    # 15 orders and invoices that do not match
    for position in range(30, 34):
        data["invoices"][position]["order_id"] = f"SO-9{position}"
        add_to_key("mismatch", "X1", data["invoices"][position]["id"])

    for position in range(34, 38):
        data["invoices"][position]["customer_id"] = "CUST-050"
        add_to_key("mismatch", "X2", data["invoices"][position]["id"])

    for position in range(38, 42):
        data["invoices"][position]["total"] = str(int(data["invoices"][position]["total"]) + 500)
        data["invoice_lines"][position]["rate"] = str(int(data["invoice_lines"][position]["rate"]) + 50)
        add_to_key("mismatch", "X3", data["orders"][position]["id"])

    for position in range(42, 45):
        data["invoice_lines"][position]["qty"] = "9"
        add_to_key("mismatch", "X4", data["invoices"][position]["id"])

    return data, key


def save_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    clean = make_clean_data()
    errors, key = plant_errors(clean)

    for table in clean:
        save_csv(FOLDER / "clean" / f"{table}.csv", clean[table])
        save_csv(FOLDER / "errors" / f"{table}.csv", errors[table])

    save_csv(FOLDER / "answer_key.csv", key)
    print("Planted errors:", len(key))