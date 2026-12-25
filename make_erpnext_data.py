from pathlib import Path

from make_test_data import save_csv

FOLDER = Path(__file__).parent / "benchmark" / "erpnext"

# Planted matches: rule, ID in our CSV, name in ERPNext, tax ID in ERPNext
CUSTOMER_MATCHES = [
    ("D1", "CUST-010", "Sunrise Bakers", "10000101"),
    ("D1", "CUST-011", "Mountain View Hotel", "1000011 1"),
    ("D2", "CUST-002", "KHAN BROTHERS MOTORS Pvt. Ltd.", "5000001-5"),
    ("D2", "CUST-005", "Jhelum-Cement Limited", "5000002-5"),
    ("D3", "CUST-004", "Pakistan Steel Work", "5000003-5"),
]

SUPPLIER_MATCHES = [
    ("D1", "SUPP-010", "Falcon Logistics", "20000102"),
    ("D2", "SUPP-012", "MARGALLA MILLS Pvt. Ltd.", "5000004-5"),
]

# Planted matches: rule, ID in our CSV, item code in ERPNext, name in ERPNext
ITEM_MATCHES = [
    ("D2", "ITEM-002", "OLD-001", "COTTON BEDSHEET-DOUBLE"),
    ("D3", "ITEM-001", "OLD-002", "Ceiling Fans 56 Inch"),
    ("CODE", "ITEM-005", "ITEM-005", "Office Chair"),
]

# Old records that match nothing
OTHER_CUSTOMERS = [
    "Bolan Cold Storage", "Crescent Printers", "Dewan Marble House", "Everest Gym", "Fatima Dental Clinic",
    "Galaxy Travel Agency", "Hunza Dry Fruits", "Iqbal Book Centre", "Jinnah Auto Parts", "Kohinoor Jewellers",
    "Lasani Furniture", "Mehran Poultry Farm", "Nishat Tailors", "Olympia Sports Club", "Parwaz Courier",
]
OTHER_SUPPLIERS = [
    "Quetta Coal Company", "Rawal Paper Suppliers", "Sialkot Leather Works", "Tarbela Pipes", "Umar Glass House",
    "Victory Paints", "Wazirabad Cutlery", "Zenith Office Supplies",
]
OTHER_ITEMS = [
    "Steel Almirah", "Laser Printer", "Garden Hose 20 Metre", "Wall Clock",
    "Extension Lead", "Tea Set", "Floor Mat",
]


def make_customer(name, tax_id):
    return {"Customer Name": name, "Customer Type": "Company", "Customer Group": "Commercial", "Territory": "Pakistan", "Tax ID": tax_id}


def make_supplier(name, tax_id):
    return {"Supplier Name": name, "Supplier Type": "Company", "Supplier Group": "Local", "Tax ID": tax_id}


def make_item(code, name):
    return {"Item Code": code, "Item Name": name, "Item Group": "Products", "Default Unit of Measure": "Nos"}


def make_old_records():
    customers = [make_customer(name, tax_id) for rule, csv_id, name, tax_id in CUSTOMER_MATCHES]
    suppliers = [make_supplier(name, tax_id) for rule, csv_id, name, tax_id in SUPPLIER_MATCHES]
    items = [make_item(code, name) for rule, csv_id, code, name in ITEM_MATCHES]

    for number, name in enumerate(OTHER_CUSTOMERS, start=1):
        customers.append(make_customer(name, f"{6000000 + number}-6"))

    for number, name in enumerate(OTHER_SUPPLIERS, start=1):
        suppliers.append(make_supplier(name, f"{7000000 + number}-7"))

    for number, name in enumerate(OTHER_ITEMS, start=101):
        items.append(make_item(f"OLD-{number}", name))

    return customers, suppliers, items


def make_answer_key():
    key = []

    for rule, csv_id, name, tax_id in CUSTOMER_MATCHES + SUPPLIER_MATCHES:
        key.append({"rule": rule, "csv_id": csv_id, "erpnext_id": name})

    for rule, csv_id, code, name in ITEM_MATCHES:
        key.append({"rule": rule, "csv_id": csv_id, "erpnext_id": code})

    return key


if __name__ == "__main__":
    customers, suppliers, items = make_old_records()
    key = make_answer_key()

    save_csv(FOLDER / "old_customers.csv", customers)
    save_csv(FOLDER / "old_suppliers.csv", suppliers)
    save_csv(FOLDER / "old_items.csv", items)
    save_csv(FOLDER / "answer_key.csv", key)

    print("Customers:", len(customers))
    print("Suppliers:", len(suppliers))
    print("Items:", len(items))
    print("Planted matches:", len(key))