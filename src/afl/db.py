"""Create the schema and load the reference and processed data into PostgreSQL.

Run: python -m afl.db   (set DATABASE_URL in .env if the default doesn't suit you)
"""

import logging

import pandas as pd
from sqlalchemy import create_engine, text

from afl.config import DATABASE_URL, PROCESSED, REFERENCE, ROOT

log = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    engine = create_engine(DATABASE_URL)
    with engine.begin() as conn:
        conn.execute(text((ROOT / "sql" / "schema.sql").read_text()))
        tables = [
            ("teams", pd.read_csv(REFERENCE / "teams.csv")),
            ("venues", pd.read_csv(REFERENCE / "venues.csv")),
            (
                "matches",
                pd.read_csv(
                    PROCESSED / "matches.csv",
                    parse_dates=["match_date"],
                    dtype={"attendance": "Int64"},
                ),
            ),
        ]
        weather_path = PROCESSED / "weather.csv"
        if weather_path.exists():
            tables.append(("weather", pd.read_csv(weather_path, parse_dates=["weather_date"])))
        else:
            log.warning("no weather.csv yet; run `make weather` and then `make db` again")
        for name, df in tables:
            df.to_sql(name, conn, if_exists="append", index=False)
            log.info("loaded %-8s %6d rows", name, len(df))


if __name__ == "__main__":
    main()
