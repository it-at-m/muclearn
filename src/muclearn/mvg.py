"""Helpers for the Munich public transport network (MVG)."""

import geopy
import geopy.distance
import pandas as pd
import requests
import sklearn.preprocessing

STATIONS_URL = "https://www.mvg.de/.rest/zdm/stations"


def get_stations():
    """Gets all stations in the MVV, including their coordinates and means of transport available there.

    Uses the MVG station database (ZDM). The former Fahrinfo ``location/queryWeb``
    endpoint was retired and only serves error pages, so this now returns all
    stops (including pure bus stops) instead of only combined stations.
    """
    req = requests.get(STATIONS_URL, timeout=30)
    req.raise_for_status()
    data = req.json()
    stations = pd.DataFrame(data)

    stations = stations[stations.place == "München"]
    stations = stations.rename(columns={"latitude": "lat", "longitude": "lon", "products": "types"})
    stations = stations.filter(["name", "lat", "lon", "types"])
    stations = stations.reset_index(drop=True)

    mlb = sklearn.preprocessing.MultiLabelBinarizer()
    types = mlb.fit_transform(stations.types)
    stations_enc = stations.join(pd.DataFrame(types, columns=mlb.classes_)).drop(["types"], axis="columns")
    stations_enc = stations_enc.rename(columns=str.lower)

    return stations_enc


def get_nearest_stations(address, stations):
    """Gets the distance in meters to the nearest station of each type of transport.

    Args:
        address (str): The address to geocode and measure distances from.
        stations (pandas.DataFrame): Stations as returned by `get_stations`.

    Returns:
        dict: Distance in meters to the nearest bus stop, tram stop, S-/U-Bahn
            station and train station.
    """
    geocoder = geopy.geocoders.Nominatim(user_agent="Station Calculator")
    location = geocoder.geocode(address, timeout=10)
    if location is None:
        raise ValueError(f"Could not geocode address: {address!r}")
    nearest_stations = stations.loc[:]
    nearest_stations["distance"] = nearest_stations.apply(
        lambda x: round(geopy.distance.distance((location.latitude, location.longitude), (x.lat, x.lon)).meters),
        axis="columns",
    )
    nearest_stations = nearest_stations.sort_values(by="distance")
    bus = nearest_stations[nearest_stations.bus == 1].iloc[0].distance
    tram = nearest_stations[nearest_stations.tram == 1].iloc[0].distance
    subahn = nearest_stations[(nearest_stations.sbahn == 1) | (nearest_stations.ubahn == 1)].iloc[0].distance
    bahn = nearest_stations[nearest_stations.bahn == 1].iloc[0].distance
    return {"bus": bus, "tram": tram, "s-bahn / u-bahn": subahn, "zug": bahn}
