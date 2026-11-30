"""Tests for the datetime feature engineering helpers."""

import datetime
import json
from importlib import resources

import pandas as pd

from muclearn import date


def test_datetime_features_basic():
    df = pd.DataFrame({"datetime": pd.to_datetime(["2024-01-15 10:30:00"])})
    result = date.calculate_datetime_features(df)

    assert result["hour"].iloc[0] == 10
    assert result["weekday"].iloc[0] == 0  # Monday
    assert result["month"].iloc[0] == 1
    assert result["season"].iloc[0] == 3  # Winter
    assert result["year"].iloc[0] == 0


def test_datetime_features_year_offset():
    df = pd.DataFrame({"datetime": pd.to_datetime(["2024-01-15 10:30:00", "2026-01-15 10:30:00"])})
    result = date.calculate_datetime_features(df)

    assert list(result["year"]) == [0, 2]


def test_datetime_features_explicit_start_year():
    df = pd.DataFrame({"datetime": pd.to_datetime(["2024-01-15 10:30:00"])})
    result = date.calculate_datetime_features(df, start_year=2020)

    assert result["year"].iloc[0] == 4


def test_datetime_features_custom_column():
    df = pd.DataFrame({"ts": pd.to_datetime(["2024-07-15 18:00:00"])})
    result = date.calculate_datetime_features(df, column="ts")

    assert result["hour"].iloc[0] == 18
    assert result["season"].iloc[0] == 1  # Summer


def test_season_boundaries():
    df = pd.DataFrame(
        {
            "datetime": pd.to_datetime(
                [
                    "2024-03-21",  # day of year 81 -> spring
                    "2024-06-21",  # day of year 173 -> summer
                    "2024-09-21",  # day of year 265 -> fall
                    "2024-12-21",  # day of year 356 -> winter
                ]
            )
        }
    )
    result = date.calculate_datetime_features(df)

    assert list(result["season"]) == [0, 1, 2, 3]


def test_bavarian_holidays():
    df = pd.DataFrame(
        {
            "datetime": pd.to_datetime(
                [
                    "2024-01-01",  # New Year's Day (Bavarian holiday)
                    "2024-01-02",  # day after a holiday
                    "2024-01-05",  # day before Epiphany (Bavarian holiday)
                    "2024-07-15",  # regular day
                ]
            )
        }
    )
    result = date.calculate_datetime_features(df)

    assert list(result["holiday"]) == [1, 0, 0, 0]
    assert list(result["pre_holiday"]) == [0, 0, 1, 0]
    assert list(result["post_holiday"]) == [0, 1, 0, 0]


def test_school_holidays():
    df = pd.DataFrame(
        {
            "datetime": pd.to_datetime(
                [
                    "2023-08-15",  # inside summer holidays
                    "2023-05-15",  # regular day
                    "2023-01-02",  # covered by the previous year's Christmas holidays
                ]
            )
        }
    )
    result = date.calculate_datetime_features(df)

    assert list(result["ferien_by"]) == [1, 0, 1]


def test_school_holidays_bridges_weekends():
    df = pd.DataFrame(
        {
            "datetime": pd.to_datetime(
                [
                    "2023-09-10",  # Sunday directly before the last holiday Monday
                    "2023-09-16",  # Saturday after the holidays have ended
                ]
            )
        }
    )
    result = date.calculate_datetime_features(df)

    assert list(result["ferien_by"]) == [1, 0]


def test_dates_outside_holiday_data_range():
    df = pd.DataFrame({"datetime": pd.to_datetime(["2030-08-15 08:00:00"])})
    result = date.calculate_datetime_features(df)

    # School holiday data covers 1946-2028 only.
    assert result["ferien_by"].iloc[0] == 0
    assert result["hour"].iloc[0] == 8


def test_nat_rows_yield_nan_features():
    df = pd.DataFrame({"datetime": pd.to_datetime(["2024-05-01 09:30:00", None])})
    result = date.calculate_datetime_features(df)

    assert result["holiday"].iloc[0] == 1
    assert result.iloc[1].isna().all()


def test_ferien_data_is_valid():
    resource = resources.files("muclearn") / "resources" / "ferien_by.json"
    data = json.loads(resource.read_text(encoding="utf-8"))

    for year, periods in data.items():
        for name, (start, end) in periods.items():
            start_date = datetime.date.fromisoformat(start)
            end_date = datetime.date.fromisoformat(end)
            assert start_date <= end_date, f"{year}.{name}: start {start} is after end {end}"
            # The longest school holiday period is the summer break (~6 weeks).
            assert (end_date - start_date).days <= 100, f"{year}.{name}: implausible duration ({start}..{end})"
