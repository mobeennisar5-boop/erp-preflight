from decimal import Decimal


def find_missing_item_fields(items):
    problems = []

    for item in items:
        missing = []

        for field in ["group", "unit"]:
            if item[field].strip() == "":
                missing.append(field)

        if len(missing) > 0:
            problems.append({"rule": "M3", "id": item["id"], "name": item["name"], "missing": missing})

    return problems


def find_items_without_price(items):
    warnings = []

    for item in items:
        price = item["price"].strip()

        if price == "" or Decimal(price) <= 0:
            warnings.append({"rule": "M4", "id": item["id"], "name": item["name"], "missing": ["price"]})

    return warnings