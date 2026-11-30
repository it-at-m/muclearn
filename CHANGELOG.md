# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.4] - 2026-11-30

### Changed

- Updated dependencies to newer versions.
- Added bavarian holidays until 2028
- Renamed the `adress` parameter of `mvg.get_nearest_stations()` to `address`.
- Switched `mvg.get_stations()` to the MVG station database endpoint
  (`.rest/zdm/stations`) because the former `fahrinfo/location/queryWeb`
  endpoint was retired. The result now contains all 1,100+ Munich stops
  (including pure bus stops), so `mvg.get_nearest_stations()` reports the
  distance to the nearest actual bus stop instead of the nearest combined
  station that also serves buses.

### Fixed

- Corrected four incorrect school holiday periods in the packaged Bavarian school
  holidays data (Allerheiligen 1961, Weihnachten 1969/70, Sommer 1976, Pfingsten
  1985). Dates verified against schulferien.org; a regression test now validates
  every interval in the data file.
- `calculate_datetime_features` no longer raises on rows with missing datetimes
  (NaT). Those rows now get NaN in all derived feature columns, consistent with
  the other features.
- `mvg.get_stations()` now sets a request timeout and raises a clear
  `requests.HTTPError` on API errors instead of failing with a JSON decode error.
  The Nominatim geocoder in `mvg.get_nearest_stations()` also uses a timeout and
  raises a clear `ValueError` if an address cannot be geocoded.

## [0.1.3] and earlier

Historical releases were published to PyPI without a changelog entry. Please
refer to the [PyPI release history](https://pypi.org/project/muclearn/#history)
for details.
