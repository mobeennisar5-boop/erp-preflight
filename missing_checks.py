def find_missing_tax_id(records):
    problems = []

    for record in records:
        is_person = record["type"].strip().lower() == "individual"
        has_no_tax_id = record["tax_id"].strip() == ""

        if has_no_tax_id and not is_person:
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