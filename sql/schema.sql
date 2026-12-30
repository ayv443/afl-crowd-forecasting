-- AFL crowd forecasting: raw tables. Features are built in SQL views on top of these.
-- Warning: this drops and rebuilds every table. Run `make db` to rebuild from the CSVs.
DROP TABLE IF EXISTS weather, matches, venues, teams CASCADE;

CREATE TABLE teams (
    team        TEXT PRIMARY KEY,
    state       TEXT NOT NULL,
    home_city   TEXT NOT NULL
);

CREATE TABLE venues (
    venue   TEXT PRIMARY KEY,
    city    TEXT NOT NULL,
    state   TEXT NOT NULL,          -- INT for matches played overseas
    lat     DOUBLE PRECISION NOT NULL,
    lon     DOUBLE PRECISION NOT NULL
);

CREATE TABLE matches (
    match_id     SERIAL PRIMARY KEY,
    season       SMALLINT NOT NULL,
    round        TEXT NOT NULL,
    is_final     BOOLEAN NOT NULL,
    match_date   DATE NOT NULL,
    day_of_week  TEXT NOT NULL,
    local_time   TEXT NOT NULL,
    home_team    TEXT NOT NULL REFERENCES teams(team),
    away_team    TEXT NOT NULL REFERENCES teams(team),
    home_score   SMALLINT NOT NULL,
    away_score   SMALLINT NOT NULL,
    venue        TEXT NOT NULL REFERENCES venues(venue),
    attendance   INTEGER,              -- NULL for some COVID-era matches with no reported crowd
    UNIQUE (match_date, home_team, away_team)
);

CREATE TABLE weather (
    venue         TEXT NOT NULL REFERENCES venues(venue),
    weather_date  DATE NOT NULL,
    rain_mm       REAL,
    max_temp_c    REAL,
    PRIMARY KEY (venue, weather_date)
);

CREATE INDEX ON matches (season);
CREATE INDEX ON matches (venue, match_date);