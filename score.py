import csv
from pathlib import Path

import server

FOLDER = Path(__file__).parent / "benchmark"


def run_all_checks(folder):
    server.DATA_FOLDER = folder
    results = [server.match_modules()]

    for record_type in server.FILES:
        results.append(server.find_duplicates(record_type))
        results.append(server.find_missing_fields(record_type))

    problems = [problem for result in results for problem in result["problems"]]
    warnings = [warning for result in results for warning in result["warnings"]]
    return problems, warnings


def get_main_ids(finding):
    if "records" in finding:
        return {record["id"] for record in finding["records"]}

    if finding["rule"] == "X3":
        return {finding["order"]}

    return {finding.get("id") or finding["invoice"]}


def is_match(error, finding):
    error_ids = {error["first_id"], error["second_id"]} - {""}
    return finding["rule"].startswith(error["rule"]) and error_ids <= get_main_ids(finding)


if __name__ == "__main__":
    with open(FOLDER / "answer_key.csv", encoding="utf-8", newline="") as file:
        key = list(csv.DictReader(file))

    clean_problems, clean_warnings = run_all_checks(FOLDER / "clean")
    problems, warnings = run_all_checks(FOLDER / "errors")
    findings = problems + warnings

    for kind in ["exact", "missing", "mismatch", "tricky"]:
        errors = [error for error in key if error["kind"] == kind]
        found = [error for error in errors if any(is_match(error, finding) for finding in findings)]
        print(f"{kind:10} {len(found)} of {len(errors)} found")

        for error in errors:
            if error not in found:
                print("   missed:", error["first_id"], error["second_id"])

    extra = [finding for finding in findings if not any(is_match(error, finding) for error in key)]
    print("Extra findings that were not planted:", len(extra))

    for finding in extra:
        print("   extra:", finding)

    print("Clean data:", len(clean_problems), "problems,", len(clean_warnings), "warnings")