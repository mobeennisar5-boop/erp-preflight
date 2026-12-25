import requests

from checks import clean_tax_id
from erpnext_match import find_matches
from erpnext_source import read_erpnext


def explain_error(error):
    if isinstance(error, (requests.ConnectionError, requests.Timeout)):
        return "Cannot reach ERPNext. Check that it is running and port 8080 is connected."

    if isinstance(error, requests.HTTPError):
        status = error.response.status_code

        if status == 401:
            return "ERPNext refused the key. Check ERPNEXT_TOKEN in the .env file."

        if status == 403:
            return "The ERPNext user is not allowed to read these records."

        return f"ERPNext answered with error {status}."

    return "ERPNext sent an answer that could not be read."


def compare_with_erpnext(csv_records, record_type):
    try:
        erpnext_records = read_erpnext(record_type)
    except requests.RequestException as error:
        raise RuntimeError(explain_error(error)) from error

    problems, warnings = find_matches(csv_records, erpnext_records, record_type)
    blank_ids = []

    if record_type != "item":
        blank_ids = [record["id"] for record in csv_records if clean_tax_id(record["tax_id"]) == ""]

    return {
        "compared": {"csv_records": len(csv_records), "erpnext_records": len(erpnext_records)},
        "problems": problems,
        "warnings": warnings,
        "skipped": {"rule": "D1", "reason": "tax ID is empty", "records": blank_ids},
    }