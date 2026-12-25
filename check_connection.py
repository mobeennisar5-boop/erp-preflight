import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

URL = os.environ["ERPNEXT_URL"]
HEADERS = {"Authorization": f"token {os.environ['ERPNEXT_TOKEN']}"}


def read_names(record_type):
    response = requests.get(
        f"{URL}/api/resource/{record_type}",
        headers=HEADERS,
        params={"limit_page_length": 100},
        timeout=30,
    )
    response.raise_for_status()
    return [record["name"] for record in response.json()["data"]]


def try_to_change(record_type, name):
    response = requests.put(
        f"{URL}/api/resource/{record_type}/{name}",
        headers=HEADERS,
        json={},
        timeout=30,
    )
    return response.status_code


for record_type in ["Customer", "Supplier", "Item"]:
    names = read_names(record_type)
    status = try_to_change(record_type, names[0])
    result = "refused (good)" if status == 403 else f"NOT refused, status {status}"
    print(f"{record_type}: read {len(names)}, change {result}")
