"""Paths and settings shared by every module."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")  # optional local overrides, e.g. a different DATABASE_URL

DATA = ROOT / "data"
RAW = DATA / "raw"
REFERENCE = DATA / "reference"
PROCESSED = DATA / "processed"

FIRST_SEASON = 2012
LAST_SEASON = 2026
COVID_SEASONS = {
    2020,
    2021,
}  # empty or capped stadiums: kept in the database, excluded from modelling

USER_AGENT = "afl-crowd-forecasting (personal research project; github.com/ayv443)"
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://localhost:5432/afl")
