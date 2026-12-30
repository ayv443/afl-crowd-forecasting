export PYTHONPATH := src
PYTHON ?= python3

.PHONY: setup matches weather db data test lint

setup:      ## create the virtual environment and install the project
	$(PYTHON) -m venv .venv && .venv/bin/pip install -e ".[dev]"

matches:    ## download and parse AFL Tables season pages
	.venv/bin/python -m afl.scrape

weather:    ## download daily weather for every venue
	.venv/bin/python -m afl.weather

db:         ## create the schema and load everything into PostgreSQL
	.venv/bin/python -m afl.db

data: matches weather db

test:
	.venv/bin/pytest -q

lint:
	.venv/bin/ruff check src tests