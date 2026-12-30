"""Daily rain and max temperature for every venue, from the Open-Meteo historical archive.

One request per venue covering all its match dates. The free API is rate limited,
so requests are spaced out and retried with a growing wait.
Run: python -m afl.weather  (after afl.scrape)
"""

import logging
import time

import pandas as pd
import requests

from afl.config import PROCESSED, REFERENCE

log = logging.getLogger(__name__)
URL = "https://archive-api.open-meteo.com/v1/archive"


def fetch_venue(lat: float, lon: float, start: str, end: str) -> pd.DataFrame:
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start,
        "end_date": end,
        "daily": "precipitation_sum,temperature_2m_max",
        "timezone": "auto",
    }
    for attempt in range(6):
        resp = requests.get(URL, params=params, timeout=60)
        if resp.status_code != 429:
            break
        wait = 30 * (attempt + 1)
        log.warning("rate limited, waiting %ss", wait)
        time.sleep(wait)
    resp.raise_for_status()
    return pd.DataFrame(resp.json()["daily"]).rename(
        columns={
            "time": "weather_date",
            "precipitation_sum": "rain_mm",
            "temperature_2m_max": "max_temp_c",
        }
    )


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    venues = pd.read_csv(REFERENCE / "venues.csv")
    matches = pd.read_csv(PROCESSED / "matches.csv", parse_dates=["match_date"])
    out_path = PROCESSED / "weather.csv"
    done = (
        set(pd.read_csv(out_path)["venue"]) if out_path.exists() else set()
    )  # resume after a failure
    for v in venues.itertuples():
        dates = matches.loc[matches["venue"] == v.venue, "match_date"]
        if dates.empty or v.venue in done:
            continue
        log.info("weather for %s", v.venue)
        df = fetch_venue(v.lat, v.lon, f"{dates.min():%Y-%m-%d}", f"{dates.max():%Y-%m-%d}")
        df.insert(0, "venue", v.venue)
        df.to_csv(out_path, mode="a", header=not out_path.exists(), index=False)
        time.sleep(10)


if __name__ == "__main__":
    main()
