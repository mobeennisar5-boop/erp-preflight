from difflib import SequenceMatcher


def clean_tax_id(tax_id):
    return tax_id.replace("-", "").replace(" ", "")


def find_same_tax_id(records):
    groups = {}
    blank_ids = []

    for record in records:
        tax_id = clean_tax_id(record["tax_id"])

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


WORDS_TO_REMOVE = ["pvt", "ltd", "private", "limited"]


def clean_name(name):
    words = name.lower().replace(".", " ").replace("-", " ").split()
    kept = []

    for word in words:
        if word not in WORDS_TO_REMOVE:
            kept.append(word)

    return " ".join(kept)


def find_same_name(records):
    groups = {}

    for record in records:
        name = clean_name(record["name"])

        if name == "":
            continue

        if name not in groups:
            groups[name] = []

        groups[name].append({"id": record["id"], "name": record["name"]})

    problems = []

    for name, customers in groups.items():
        if len(customers) > 1:
            problems.append({"rule": "D2", "name": name, "records": customers})

    return problems


SIMILAR_LIMIT = 0.90


def find_similar_names(records):
    warnings = []

    for position, first in enumerate(records):
        for second in records[position + 1:]:
            first_name = clean_name(first["name"])
            second_name = clean_name(second["name"])

            if first_name == "" or second_name == "" or first_name == second_name:
                continue

            score = SequenceMatcher(None, first_name, second_name).ratio()

            if score >= SIMILAR_LIMIT:
                warnings.append({
                    "rule": "D3",
                    "similar_percent": round(score * 100),
                    "records": [
                        {"id": first["id"], "name": first["name"]},
                        {"id": second["id"], "name": second["name"]},
                    ],
                })

    return warnings