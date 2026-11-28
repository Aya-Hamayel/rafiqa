import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import analysis, rules, safety


def test_item10_triggers_safety_even_with_low_total():
    answers = [0] * 9 + [1]
    assert safety.epds_safety_check(answers)["safety_mode"] is True


def test_no_flag_when_item10_zero_and_no_cutoff():
    assert safety.epds_safety_check([1] * 9 + [0])["safety_mode"] is False


def test_cutoff_triggers_when_set():
    assert safety.epds_safety_check([1] * 9 + [0], cutoff=9)["safety_mode"] is True


def test_invalid_epds_rejected():
    with pytest.raises(ValueError):
        safety.epds_safety_check([0] * 9)


def test_trend_slope_falling():
    assert analysis.trend_slope([5, 4, 3, 2, 1]) < 0


def _checkins(sleep, energy=3, loneliness=2, stress=2):
    return [dict(mood=3, energy=energy, sleep_hours=s, stress=stress, loneliness=loneliness) for s in sleep]


def test_low_sleep_suggests_rest_with_reason():
    summary = analysis.summarize(_checkins([4, 4.5, 6, 4, 4.8]))
    recs = rules.recommend(summary, rules.load_catalog())
    assert recs and all(r["category"] == "rest" for r in recs)
    assert recs[0]["reason"]


def test_good_days_give_no_recommendations():
    summary = analysis.summarize(_checkins([8, 8, 7, 8, 8]))
    assert rules.recommend(summary, rules.load_catalog()) == []


def test_api_health_and_epds():
    client = TestClient(app)
    assert client.get("/health").json() == {"status": "ok"}
    r = client.post("/screening/epds", json={"answers": [0] * 9 + [2]})
    assert r.json()["safety_mode"] is True
