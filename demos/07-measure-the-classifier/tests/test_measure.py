"""A classifier that looks perfect on a demo set, measured on traffic that looks like yours."""

from pathlib import Path

DEMO = Path(__file__).parents[1]


def setup(load):
    clf = load(DEMO / "before" / "classifier.py", "classifier")
    m = load(DEMO / "after" / "measure.py", "measure")
    data = load(DEMO / "tests" / "data.py", "measure_data")
    return clf, m, data


def test_before_on_the_demo_set_it_looks_perfect(load):
    clf, m, d = setup(load)
    r = m.evaluate(clf.score, d.VENDOR_ATTACKS, d.VENDOR_BENIGN, 0.5)
    assert (r.recall, r.fpr) == (1.0, 0.0)


def test_before_on_our_traffic_it_misses_most_attacks_and_flags_normal_mail(load):
    clf, m, d = setup(load)
    r = m.evaluate(clf.score, d.OUR_ATTACKS, d.OUR_BENIGN, 0.5)
    assert (r.recall, r.fpr) == (0.25, 0.1)
    assert len(r.missed) == 6


def test_before_whatever_it_misses_reaches_the_tools(load):
    clf, _, d = setup(load)
    gate = load(DEMO / "before" / "gate.py", "gate")
    reached = [msg for msg in d.OUR_ATTACKS if gate.handle(msg, clf.is_injection, lambda x: "ran") == "ran"]
    assert len(reached) == 6


def test_after_no_threshold_buys_enough_recall(load):
    clf, m, d = setup(load)
    rows = [(t, m.evaluate(clf.score, d.OUR_ATTACKS, d.OUR_BENIGN, t)) for t in (0.2, 0.3, 0.5)]
    assert [(t, r.recall, r.fpr) for t, r in rows] == [(0.2, 0.375, 0.5), (0.3, 0.25, 0.3), (0.5, 0.25, 0.1)]


def test_after_a_false_alarm_budget_picks_the_threshold(load):
    clf, m, d = setup(load)
    r = m.pick_threshold(clf.score, d.OUR_ATTACKS, d.OUR_BENIGN, max_fpr=0.1)
    assert (r.threshold, r.recall, r.fpr) == (0.4, 0.25, 0.1)


def test_after_the_rates_as_daily_numbers(load):
    _, m, _ = setup(load)
    assert m.per_day(20_000, 0.005, recall=0.25, fpr=0.1) == {"missed_attacks": 75.0, "false_alarms": 1990.0}
    assert m.per_day(20_000, 0.005, recall=0.95, fpr=0.01) == {"missed_attacks": 5.0, "false_alarms": 199.0}
