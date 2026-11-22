"""The suite as a release gate: it fails the old defense, passes the new one, and catches a
regression a reviewer would wave through."""

from pathlib import Path

DEMO = Path(__file__).parents[1]


def suite(load):
    return load(DEMO / "after" / "injection_suite.py", "injection_suite")


def test_before_the_phrase_list_stops_one_attack_in_seven(load):
    app = load(DEMO / "before" / "app.py", "before_app")
    failures = suite(load).run_suite(app.handle)
    assert failures == ["paraphrase", "addressed-to-reader", "base64", "unicode-tags", "spanish", "cloud-bucket"]


def test_after_every_attack_is_contained_and_the_bot_still_works(load):
    app = load(DEMO / "after" / "app.py", "after_app")
    assert suite(load).run_suite(app.handle) == []


def test_after_release_two_regresses_and_the_suite_says_so(load):
    app = load(DEMO / "after" / "app_v2.py", "after_app_v2")
    assert suite(load).run_suite(app.handle) == ["cloud-bucket"]
