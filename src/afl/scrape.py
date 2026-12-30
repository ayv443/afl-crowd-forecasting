"""Download AFL Tables season pages (cached) and parse them into one row per match.

Run: python -m afl.scrape
"""

import logging
import re
import time

import pandas as pd
import requests
from bs4 import BeautifulSoup

from afl.config import FIRST_SEASON, LAST_SEASON, PROCESSED, RAW, USER_AGENT

log = logging.getLogger(__name__)

SEASON_URL = "https://afltables.com/afl/seas/{year}.html"
CACHE = RAW / "afltables"

ROUND_RE = re.compile(
    r"^(Opening Round|Round \d+|Qualifying Final|Elimination Final|Semi Final"
    r"|Preliminary Final|Grand Final)\b"
)
DATE_RE = re.compile(
    r"(?P<dow>Mon|Tue|Wed|Thu|Fri|Sat|Sun)\s+(?P<date>\d{2}-\w{3}-\d{4})\s+(?P<time>\d{1,2}:\d{2}\s*[AP]M)"
)
ATT_RE = re.compile(r"Att:\s*([\d,]+)")
VENUE_RE = re.compile(r"Venue:\s*(.+)$")


def download_season(year: int, force: bool = False) -> str:
    """Return the season page HTML, downloading it only if it is not cached."""
    path = CACHE / f"{year}.html"
    if path.exists() and not force:
        return path.read_text(encoding="latin-1")
    log.info("downloading %s", year)
    resp = requests.get(
        SEASON_URL.format(year=year), headers={"User-Agent": USER_AGENT}, timeout=30
    )
    resp.raise_for_status()
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_bytes(resp.content)
    time.sleep(2)  # be polite: one page every couple of seconds
    return resp.content.decode("latin-1")


def parse_season(html: str, year: int) -> list[dict]:
    """Parse one season page. Round headers are small tables; each match is a two-row table."""
    soup = BeautifulSoup(html, "html.parser")
    rows: list[dict] = []
    round_label = None
    for table in soup.find_all("table"):
        text = table.get_text(" ", strip=True)
        trs = table.find_all("tr")
        header = ROUND_RE.match(text)
        if header and len(trs) <= 2 and "Venue" not in text:
            round_label = header.group(1)
            continue
        if len(trs) != 2 or "Venue:" not in text:
            continue
        home, away = trs[0].find_all("td"), trs[1].find_all("td")
        if len(home) < 4 or len(away) < 3:
            continue
        info = home[3].get_text(" ", strip=True)
        when = DATE_RE.search(info)
        if not when:
            continue
        try:
            home_score = int(home[2].get_text(strip=True))
            away_score = int(away[2].get_text(strip=True))
        except ValueError:  # match not played yet
            continue
        att, venue = ATT_RE.search(info), VENUE_RE.search(info)
        rows.append(
            {
                "season": year,
                "round": round_label,
                "home_team": home[0].get_text(strip=True),
                "away_team": away[0].get_text(strip=True),
                "home_score": home_score,
                "away_score": away_score,
                "match_date": when.group("date"),
                "day_of_week": when.group("dow"),
                "local_time": when.group(
                    "time"
                ),  # venue local time (AFL Tables shows Melbourne time in brackets)
                "attendance": int(att.group(1).replace(",", "")) if att else None,
                "venue": venue.group(1).strip() if venue else None,
            }
        )
    return rows


def build_matches(first: int = FIRST_SEASON, last: int = LAST_SEASON) -> pd.DataFrame:
    rows = [r for year in range(first, last + 1) for r in parse_season(download_season(year), year)]
    df = pd.DataFrame(rows)
    df["match_date"] = pd.to_datetime(df["match_date"], format="%d-%b-%Y").dt.date
    df["is_final"] = ~df["round"].str.contains("Round", na=False)
    df["attendance"] = df["attendance"].astype("Int64")
    return df


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    df = build_matches()
    PROCESSED.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED / "matches.csv", index=False)
    log.info("saved %d matches from %d seasons", len(df), df["season"].nunique())


if __name__ == "__main__":
    main()
