import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

PAGE_SIZE = 100

# For each record type: the name in ERPNext, then our field name -> ERPNext field name
SOURCES = {
    "customer": ("Customer", {
        "id": "name",
        "name": "customer_name",
        "tax_id": "tax_id",
        "type": "customer_type",
        "group": "customer_group",
        "territory": "territory",
    }),
    "supplier": ("Supplier", {
        "id": "name",
        "name": "supplier_name",
        "tax_id": "tax_id",
    }),
    "item": ("Item", {
        "id": "name",
        "name": "item_name",
        "group": "item_group",
        "unit": "stock_uom",
    }),
}


def get_setting(name):
    value = os.environ.get(name, "").strip()

    if value == "":
        raise ValueError(f"{name} is missing in the .env file")

    return value


def clean_value(value):
    if value is None:
        return ""

    return str(value).strip()


def read_page(doctype, erpnext_fields, start, page_size):
    url = get_setting("ERPNEXT_URL").rstrip("/")
    token = get_setting("ERPNEXT_TOKEN")

    response = requests.get(
        f"{url}/api/resource/{doctype}",
        headers={"Authorization": f"token {token}"},
        params={
            "fields": json.dumps(erpnext_fields),
            "order_by": "name asc",
            "limit_start": start,
            "limit_page_length": page_size,
        },
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["data"]


def read_erpnext(record_type, page_size=PAGE_SIZE):
    doctype, fields = SOURCES[record_type]
    records = []

    while True:
        page = read_page(doctype, list(fields.values()), len(records), page_size)

        for row in page:
            records.append({our_name: clean_value(row[erpnext_name]) for our_name, erpnext_name in fields.items()})

        if len(page) < page_size:
            return records


if __name__ == "__main__":
    for record_type in SOURCES:
        records = read_erpnext(record_type, page_size=7)
        different_ids = {record["id"] for record in records}
        print(f"{record_type}: {len(records)} records, {len(different_ids)} different IDs")
        print("   first:", records[0])