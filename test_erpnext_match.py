from checks import find_same_tax_id
from erpnext_match import find_matches


def make_record(record_id, name, tax_id=""):
    return {"id": record_id, "name": name, "tax_id": tax_id}


def get_rules(new, old, record_type="customer"):
    problems, warnings = find_matches([new], [old], record_type)
    return [finding["rule"] for finding in problems], [finding["rule"] for finding in warnings]


def test_same_tax_id_with_dash_and_space():
    new = make_record("C1", "Chenab Traders", "1000011-1")
    old = make_record("Mountain View Hotel", "Mountain View Hotel", "1000011 1")

    assert get_rules(new, old) == (["D1"], [])


def test_empty_tax_ids_do_not_match():
    new = make_record("C1", "Chenab Traders")
    old = make_record("Everest Gym", "Everest Gym")

    assert get_rules(new, old) == ([], [])


def test_same_name_in_another_style():
    new = make_record("C1", "Jhelum Cement", "1-1")
    old = make_record("Jhelum-Cement Limited", "Jhelum-Cement Limited", "2-2")

    assert get_rules(new, old) == (["D2"], [])


def test_almost_same_name_is_only_a_warning():
    new = make_record("C1", "Pakistan Steel Works", "1-1")
    old = make_record("Pakistan Steel Work", "Pakistan Steel Work", "2-2")

    assert get_rules(new, old) == ([], ["D3"])


def test_item_code_already_used():
    new = {"id": "ITEM-005", "name": "Green Notebook"}
    old = {"id": "item-005", "name": "Office Chair"}

    assert get_rules(new, old, "item") == (["CODE"], [])


def test_same_id_is_ignored_for_customers():
    new = make_record("C1", "Chenab Traders", "1-1")
    old = make_record("C1", "Everest Gym", "2-2")

    assert get_rules(new, old) == ([], [])


def test_empty_erpnext_has_no_matches():
    assert find_matches([make_record("C1", "Chenab Traders")], [], "customer") == ([], [])


def test_d1_ignores_spaces_in_csv_files():
    problems, blank_ids = find_same_tax_id([
        make_record("C1", "Ali Traders", "1234567-1"),
        make_record("C2", "Noor Foods", "1234567 1"),
    ])

    assert len(problems) == 1