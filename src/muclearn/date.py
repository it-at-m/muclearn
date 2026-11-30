"""Helpers and tools for machine learning in Python.

Currently focuses on Pandas and dates: datetime feature engineering including
Bavarian public holidays and school holidays.
"""

import datetime
import json
from importlib import resources

import holidays
import pandas as pd

__seasons = [
    range(80, 172),  # Spring
    range(172, 264),  # Summer
    range(264, 355),  # Fall
]
__de_by_holidays = holidays.country_holidays("DE", subdiv="BY")


def __load_ferien_by():
    """Loads the Bavarian school holidays data (1946-2028) from the packaged JSON file."""
    resource = resources.files("muclearn") / "resources" / "ferien_by.json"
    with resource.open("r", encoding="utf-8") as file:
        return json.load(file)


__ferien_by = __load_ferien_by()


def calculate_datetime_features(df, column="datetime", start_year=None):
    """Calculates features which can be derived from standard datetime on a dataframe and return it.

    Current features are:
    - hour
    - weekday
    - month
    - season
    - year
    - Bavarian holidays (german: "Bayerische Feiertage") including days before (pre_) and after (post_)
    - Bavarian school holidays (german: "Bayerische Schulferien", data covers 1946-2028)

    Rows with missing datetimes (NaT) get NaN in all derived feature columns.

    Args:
        df (pandas.DataFrame): Dataframe containing the datetime column.
        column (str): The datetime column in the passed dataframe. Defaults to "datetime".
        start_year (int, optional): Year the `year` feature counts up from.
            Defaults to the earliest year found in the data.
    """
    datetime_column = df[column]
    if start_year is None:
        start_year = datetime_column.dt.year.min()
    df = df.assign(
        hour=datetime_column.dt.hour,
        weekday=datetime_column.dt.day_of_week,
        month=datetime_column.dt.month,
        season=datetime_column.dt.day_of_year.apply(__calculate_season),
        year=datetime_column.dt.year - start_year,
        pre_holiday=datetime_column.dt.date.apply(__calculate_holiday, offset=-1),
        holiday=datetime_column.dt.date.apply(__calculate_holiday),
        post_holiday=datetime_column.dt.date.apply(__calculate_holiday, offset=1),
        ferien_by=datetime_column.dt.date.apply(__calculate_ferien),
    )
    return df


def __calculate_season(dayofyear):
    if pd.isna(dayofyear):
        return float("nan")
    for season, i in zip(__seasons, range(len(__seasons))):
        if dayofyear in season:
            return i
    return 3  # Winter


def __calculate_holiday(date, offset=0):
    if pd.isna(date):
        return float("nan")
    return int(date - datetime.timedelta(days=offset) in __de_by_holidays)


def __calculate_ferien(date):
    if pd.isna(date):
        return float("nan")
    year_index = date.year
    if date.month == 1:
        year_index -= 1
    if str(year_index) not in __ferien_by:
        return 0
    for start, end in __ferien_by[str(year_index)].values():
        if date >= datetime.date.fromisoformat(start) and date <= datetime.date.fromisoformat(end):
            return 1
    if date.weekday() == 5:
        before = __calculate_ferien(date + datetime.timedelta(days=2))
        after = __calculate_ferien(date - datetime.timedelta(days=1))
        if before or after:
            return 1
    if date.weekday() == 6:
        before = __calculate_ferien(date + datetime.timedelta(days=1))
        after = __calculate_ferien(date - datetime.timedelta(days=2))
        if before or after:
            return 1
    return 0
