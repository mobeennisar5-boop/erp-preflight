import csv
from pathlib import Path

from erpnext_match import find_matches
from erpnext_source import read_erpnext

FOLDER = Path(__file__).parent / "benchmark"
FILES = {"customer": "customers.csv", "supplier": "suppliers.csv", "item": "items.csv"}


def read_file(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


if __name__ == "__main__":
    key = {(row["rule"], row["csv_id"], row["erpnext_id"]) for row in read_file(FOLDER / "erpnext" / "answer_key.csv")}
    found = set()

    for record_type, file_name in FILES.items():
        csv_records = read_file(FOLDER / "clean" / file_name)
        erpnext_records = read_erpnext(record_type)
        problems, warnings = find_matches(csv_records, erpnext_records, record_type)
        print(f"{record_type}: compared {len(csv_records)} CSV records with {len(erpnext_records)} in ERPNext")

        for finding in problems + warnings:
            found.add((finding["rule"], finding["csv"]["id"], finding["erpnext"]["id"]))
            print(f"   {finding['rule']}: {finding['csv']['id']} {finding['csv']['name']} = {finding['erpnext']['name']}")

    print(f"Found {len(key & found)} of {len(key)} planted matches")
    print("Missed:", sorted(key - found))
    print("Extra:", sorted(found - key))