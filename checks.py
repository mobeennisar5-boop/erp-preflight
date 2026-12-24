def find_same_tax_id(records):
    groups = {}
    blank_ids = []

    for record in records:
        tax_id = record["tax_id"].strip().replace("-", "")

        if tax_id == "":
            blank_ids.append(record["id"])
            continue

        if tax_id not in groups:
            groups[tax_id] = []

        groups[tax_id].append({"id": record["id"], "name": record["name"], "tax_id": record["tax_id"]})

    problems = []

    for tax_id, customers in groups.items():
        if len(customers) > 1:
            problems.append({"rule": "D1", "tax_id": tax_id, "records": customers})

    return problems, blank_ids