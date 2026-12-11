from datetime import date

import pytest

from cost_report import last_month_range, summarise


def test_last_month_range_mid_year():
    assert last_month_range(date(2026, 11, 29)) == ("2026-10-01", "2026-11-01")


def test_last_month_range_january_rolls_back_a_year():
    assert last_month_range(date(2027, 1, 15)) == ("2026-12-01", "2027-01-01")


def test_summarise_drops_zeros_sorts_and_totals():
    costs = {"Config": 0.3, "Glue": 0.0, "Route 53": 0.5}
    summary = summarise(costs)
    assert [s["service"] for s in summary["services"]] == ["Route 53", "Config"]
    assert summary["total"] == pytest.approx(0.8)
