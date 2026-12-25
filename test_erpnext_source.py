import pytest
import requests

import erpnext_source


class FakeResponse:
    def __init__(self, status_code, data):
        self.status_code = status_code
        self.data = data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"status {self.status_code}")

    def json(self):
        return {"data": self.data}


def make_customer(number, tax_id="1234567-1"):
    return {
        "name": f"Customer {number:03}",
        "customer_name": f"Customer {number:03}",
        "tax_id": tax_id,
        "customer_type": "Company",
        "customer_group": "Commercial",
        "territory": "Pakistan",
    }


@pytest.fixture(autouse=True)
def fake_settings(monkeypatch):
    monkeypatch.setenv("ERPNEXT_URL", "http://fake")
    monkeypatch.setenv("ERPNEXT_TOKEN", "key:secret")


def use_fake_erpnext(monkeypatch, rows, status_code=200):
    calls = []

    def fake_get(url, headers, params, timeout):
        calls.append(params)
        start = params["limit_start"]
        return FakeResponse(status_code, rows[start:start + params["limit_page_length"]])

    monkeypatch.setattr(requests, "get", fake_get)
    return calls


def test_reads_all_pages(monkeypatch):
    calls = use_fake_erpnext(monkeypatch, [make_customer(number) for number in range(45)])

    records = erpnext_source.read_erpnext("customer", page_size=20)

    assert len({record["id"] for record in records}) == 45
    assert len(calls) == 3


def test_full_last_page_is_not_a_problem(monkeypatch):
    use_fake_erpnext(monkeypatch, [make_customer(number) for number in range(40)])

    assert len(erpnext_source.read_erpnext("customer", page_size=20)) == 40


def test_uses_the_same_field_names_as_csv(monkeypatch):
    use_fake_erpnext(monkeypatch, [make_customer(1)])

    records = erpnext_source.read_erpnext("customer")

    assert list(records[0]) == ["id", "name", "tax_id", "type", "group", "territory"]


def test_empty_value_becomes_empty_text(monkeypatch):
    use_fake_erpnext(monkeypatch, [make_customer(1, tax_id=None)])

    assert erpnext_source.read_erpnext("customer")[0]["tax_id"] == ""


def test_empty_erpnext_gives_empty_list(monkeypatch):
    use_fake_erpnext(monkeypatch, [])

    assert erpnext_source.read_erpnext("customer") == []


def test_wrong_key_is_an_error(monkeypatch):
    use_fake_erpnext(monkeypatch, [], status_code=401)

    with pytest.raises(requests.HTTPError):
        erpnext_source.read_erpnext("customer")


def test_erpnext_switched_off_is_an_error(monkeypatch):
    def fake_get(*args, **kwargs):
        raise requests.ConnectionError("no connection")

    monkeypatch.setattr(requests, "get", fake_get)

    with pytest.raises(requests.ConnectionError):
        erpnext_source.read_erpnext("customer")


def test_missing_key_is_an_error(monkeypatch):
    monkeypatch.setenv("ERPNEXT_TOKEN", "")

    with pytest.raises(ValueError):
        erpnext_source.read_erpnext("customer")


def test_hidden_field_is_an_error(monkeypatch):
    customer = make_customer(1)
    del customer["tax_id"]
    use_fake_erpnext(monkeypatch, [customer])

    with pytest.raises(KeyError):
        erpnext_source.read_erpnext("customer")