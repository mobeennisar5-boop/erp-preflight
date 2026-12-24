def find_missing_tax_id(records, skip_people=True):
    problems = []

    for record in records:
        if skip_people and record["type"].strip().lower() == "individual":
            continue

        if record["tax_id"].strip() == "":
            problems.append({"rule": "M1", "id": record["id"], "name": record["name"], "missing": ["tax_id"]})

    return problems


def find_missing_group_or_territory(records):
    warnings = []

    for record in records:
        missing = []

        for field in ["group", "territory"]:
            if record[field].strip() == "":
                missing.append(field)

        if len(missing) > 0:
            warnings.append({"rule": "M2", "id": record["id"], "name": record["name"], "missing": missing})

    return warnings