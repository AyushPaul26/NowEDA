import pandas as pd
import pytest

from noweda.temporal_utils import infer_frequency


@pytest.mark.parametrize("minutes,expected", [
    (1, "minutely"), (15, "sub-hourly"), (60, "hourly"), (90, "90 minutes"),
    (360, "6 hours"), (720, "12 hours"), (1440, "daily"),
])
def test_time_intervals(minutes, expected):
    times = pd.Series(pd.date_range("2020-01-01", periods=5, freq=pd.Timedelta(minutes=minutes)))
    assert infer_frequency(times.repeat(2)) == expected


def test_repeated_single_timestamp_has_no_measurable_frequency():
    dates = pd.Series(pd.to_datetime(["2026-01-01"] * 3))
    assert infer_frequency(dates) == "unknown"


@pytest.mark.parametrize("hours,expected", [
    (36, "36 hours"), (168, "weekly"), (180, "180 hours"),
    (684, "684 hours"), (672, "monthly"), (48, "~2d"),
])
def test_long_intervals_keep_fractional_days(hours, expected, capsys):
    times = pd.date_range("2024-01-01", periods=5, freq=pd.Timedelta(hours=hours))
    assert infer_frequency(pd.Series(times)) == expected
    pd.DataFrame({"time": times}).stats_eda()
    assert f"Frequency   : {expected}" in capsys.readouterr().out
