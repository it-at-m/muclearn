# muclearn

[![CI](https://github.com/it-at-m/muclearn/actions/workflows/ci.yml/badge.svg)](https://github.com/it-at-m/muclearn/actions/workflows/ci.yml)
[![PyPI version](https://img.shields.io/pypi/v/muclearn)](https://pypi.org/project/muclearn/)
[![Python versions](https://img.shields.io/pypi/pyversions/muclearn)](https://pypi.org/project/muclearn/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

A small collection of helpers and tools for machine learning in Python.
It currently mainly focuses on Pandas and dates, but will be expanded in the future.

## Features

- **Datetime feature engineering** (`muclearn.date`): derive ML-ready features from a
  Pandas datetime column — hour, weekday, month, season, year offset, Bavarian public
  holidays (including the day before/after) and Bavarian school holidays (data covers
  1946–2028).
- **MVG station helpers** (`muclearn.mvg`): fetch all Munich public transport (MVV)
  stations as a one-hot encoded Pandas DataFrame and find the nearest stations of each
  type for a given address.

## Installation

```bash
pip install muclearn
```

Requires Python 3.11 or later.

## Usage

### Datetime features

```python
import pandas as pd
from muclearn import date

df = pd.DataFrame({"datetime": pd.to_datetime(["2024-05-01 09:30:00", "2024-08-15 14:00:00"])})
features = date.calculate_datetime_features(df)
print(features[["hour", "weekday", "month", "season", "holiday", "ferien_by"]])
```

The returned DataFrame contains the original columns plus:

| Column         | Description                                                        |
| -------------- | ------------------------------------------------------------------ |
| `hour`         | Hour of the day                                                    |
| `weekday`      | Weekday (Monday = 0)                                               |
| `month`        | Month                                                              |
| `season`       | Season (0 = spring, 1 = summer, 2 = fall, 3 = winter)              |
| `year`         | Year offset from the earliest year in the data (or `start_year`)   |
| `pre_holiday`  | 1 if the following day is a Bavarian public holiday                |
| `holiday`      | 1 if the day is a Bavarian public holiday                          |
| `post_holiday` | 1 if the previous day was a Bavarian public holiday                |
| `ferien_by`    | 1 if the day falls into (or bridges into) Bavarian school holidays |

### MVG stations

```python
from muclearn import mvg

stations = mvg.get_stations()
nearest = mvg.get_nearest_stations("Marienplatz, München", stations)
print(nearest)  # {"bus": ..., "tram": ..., "s-bahn / u-bahn": ..., "zug": ...}
```

> **Note:** `mvg.get_nearest_stations()` uses [Nominatim](https://nominatim.org/) for
> geocoding and the public [MVG API](https://www.mvg.de/) for station data. Please be
> mindful of their usage policies.

## Development

This project uses [uv](https://docs.astral.sh/uv/) for dependency management:

```bash
# Create the virtual environment and install all dependencies
uv sync --dev

# Run the linter and the formatter
uv run ruff check .
uv run ruff format .

# Run the tests
uv run pytest
```

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](./CONTRIBUTING.md) for details.

## License

This project is licensed under the [MIT License](./LICENSE).

Copyright (c) 2022 Landeshauptstadt München | it@M

---

Made with 💛 in Munich
