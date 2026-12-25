import pytest
import requests

import erpnext_report
import server

CSV_RECORDS = {
    "customers.csv": [{"id": "CUST-001", "name": "Ali Traders", "tax_id": "1234567-1"}],
    "suppliers.csv": [{"id": "SUPP-001", "name": "Punjab Rice Mills", "tax_id": ""}],
    "items.csv": [{"id": "ITEM-001", "name": "Rice Bag"}],
}


@pytest.fixture(autouse=True)
def fake_csv(monkeypatch):
    monkeypatch.setattr(server, "read_csv", lambda file_name: CSV_RECORDS[file_name])


def use_erpnext(monkeypatch, records=None, errors=None):
    def fake_read(record_type):
        if errors and record_type in errors:
            raise errors[record_type]

        return (records or {}).get(record_type, [])

    monkeypatch.setattr(erpnext_report, "read_erpnext", fake_read)


def make_http_error(status_code):
    response = requests.Response()
    response.status_code = status_code
    return requests.HTTPError("error", response=response)


def test_no_match_is_ready(monkeypatch):
    use_erpnext(monkeypatch, {"customer": [{"id": "Everest Gym", "name": "Everest Gym", "tax_id": "9-9"}]})

    report = server.check_against_erpnext()

    assert report["result"] == "READY"
    assert report["compared"]["customer"] == {"csv_records": 1, "erpnext_records": 1}
    assert report["skipped"][0]["records"] == ["SUPP-001"]


def test_match_is_not_ready(monkeypatch):
    use_erpnext(monkeypatch, {"item": [{"id": "ITEM-001", "name": "Office Chair"}]})

    report = server.check_against_erpnext()

    assert report["result"] == "NOT READY"
    assert report["problems"][0]["rule"] == "CODE"


def test_erpnext_switched_off_is_incomplete(monkeypatch):
    error = requests.ConnectionError("no connection")
    use_erpnext(monkeypatch, errors={"customer": error, "supplier": error, "item": error})

    report = server.check_against_erpnext()

    assert report["result"] == "INCOMPLETE"
    assert len(report["not_checked"]) == 3
    assert "Cannot reach ERPNext" in report["not_checked"][0]["reason"]


def test_one_failed_part_is_incomplete(monkeypatch):
    use_erpnext(monkeypatch, errors={"supplier": make_http_error(403)})

    report = server.check_against_erpnext()

    assert report["result"] == "INCOMPLETE"
    assert "not allowed" in report["not_checked"][0]["reason"]


def test_wrong_key_is_incomplete(monkeypatch):
    use_erpnext(monkeypatch, errors={"customer": make_http_error(401)})

    report = server.check_against_erpnext()

    assert report["result"] == "INCOMPLETE"
    assert "refused the key" in report["not_checked"][0]["reason"]


def test_csv_report_still_has_full_scope():
    assert "sales orders" in server.make_report({})["scope"]
