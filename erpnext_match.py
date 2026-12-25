from difflib import SequenceMatcher

from checks import SIMILAR_LIMIT, clean_name, clean_tax_id


def is_similar(first_name, second_name):
    matcher = SequenceMatcher(None, first_name, second_name)

    # The quick checks are fast and never too low, so most pairs stop here
    return (
        matcher.real_quick_ratio() >= SIMILAR_LIMIT
        and matcher.quick_ratio() >= SIMILAR_LIMIT
        and matcher.ratio() >= SIMILAR_LIMIT
    )


def prepare(record):
    return {
        "id": record["id"],
        "name": record["name"],
        "clean_id": record["id"].strip().lower(),
        "clean_name": clean_name(record["name"]),
        "clean_tax_id": clean_tax_id(record.get("tax_id", "")),
    }


def find_rule(new, old, record_type):
    if record_type == "item" and new["clean_id"] == old["clean_id"]:
        return "CODE"

    if new["clean_tax_id"] != "" and new["clean_tax_id"] == old["clean_tax_id"]:
        return "D1"

    if new["clean_name"] == "" or old["clean_name"] == "":
        return None

    if new["clean_name"] == old["clean_name"]:
        return "D2"

    if is_similar(new["clean_name"], old["clean_name"]):
        return "D3"

    return None


def find_matches(csv_records, erpnext_records, record_type):
    old_records = [prepare(record) for record in erpnext_records]
    problems = []
    warnings = []

    for new in [prepare(record) for record in csv_records]:
        for old in old_records:
            rule = find_rule(new, old, record_type)

            if rule is None:
                continue

            finding = {
                "rule": rule,
                "csv": {"id": new["id"], "name": new["name"]},
                "erpnext": {"id": old["id"], "name": old["name"]},
            }

            if rule == "D3":
                warnings.append(finding)
            else:
                problems.append(finding)

    return problems, warnings