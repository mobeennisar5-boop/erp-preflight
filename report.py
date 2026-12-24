MAX_SHOWN = 50


def make_report(checks):
    problems = []
    warnings = []
    skipped = []
    not_checked = []

    for name, check in checks.items():
        try:
            result = check()
        except Exception as error:
            not_checked.append({"check": name, "reason": f"{type(error).__name__}: {error}"})
            continue

        problems.extend(result["problems"])
        warnings.extend(result["warnings"])

        if len(result["skipped"]["records"]) > 0:
            skipped.append(result["skipped"])

    if len(not_checked) > 0:
        status = "INCOMPLETE"
    elif len(problems) > 0:
        status = "NOT READY"
    else:
        status = "READY"

    return {
        "result": status,
        "scope": "customers, suppliers, items, sales orders and sales invoices only",
        "critical_count": len(problems),
        "warning_count": len(warnings),
        "problems": problems[:MAX_SHOWN],
        "warnings": warnings[:MAX_SHOWN],
        "skipped": skipped,
        "not_checked": not_checked,
    }