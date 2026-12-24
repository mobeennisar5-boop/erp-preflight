from report import make_report


def make_check(problems=(), warnings=()):
    result = {
        "problems": list(problems),
        "warnings": list(warnings),
        "skipped": {"reason": "", "records": []},
    }
    return lambda: result


def broken_check():
    raise FileNotFoundError("orders.csv")


def test_clean_data_is_ready():
    report = make_report({"a": make_check()})

    assert report["result"] == "READY"


def test_one_problem_is_not_ready():
    report = make_report({"a": make_check(problems=[{"rule": "D1"}])})

    assert report["result"] == "NOT READY"
    assert report["critical_count"] == 1


def test_warning_alone_is_still_ready():
    report = make_report({"a": make_check(warnings=[{"rule": "D3"}])})

    assert report["result"] == "READY"
    assert report["warning_count"] == 1


def test_broken_check_is_never_ready():
    report = make_report({"a": make_check(), "b": broken_check})

    assert report["result"] == "INCOMPLETE"
    assert report["not_checked"][0]["check"] == "b"


def test_long_list_is_cut_but_count_is_full():
    report = make_report({"a": make_check(problems=[{"rule": "D1"}] * 60)})

    assert report["critical_count"] == 60
    assert len(report["problems"]) == 50