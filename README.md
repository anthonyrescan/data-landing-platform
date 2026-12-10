# Data Landing Platform

Lands data from pluggable API sources into a local Postgres database, then
transforms it with dbt. MLB's public [Stats API](https://statsapi.mlb.com) is the
first source, included as a worked example — the extract layer is built so adding a
new source means adding a new folder, not touching existing code.

## Architecture

```
<any API> --> extract/sources/<name>/ (Python) --> raw.*  (Postgres, append-only landing)
                                                          |
                                                          v  dbt
                                                   staging.stg_* (dedupe latest-per-key, rename/cast)
                                                          |
                                                          v
                                                   marts.dim_*, marts.fact_*  (analytics-ready)
```

- **`extract/core/`** — shared, source-agnostic machinery:
  - `db.py`: Postgres connection from env vars.
  - `loader.py`: the `Loader` base class. Every loader implements `get_data()`
    (returns a DataFrame) and declares `table_name`; `load()` appends it to
    `raw.<table_name>` with a `_loaded_at` timestamp. Loads are append-only — the
    raw layer is a landing zone, not a current-state table. Dedup/"latest wins"
    logic belongs in dbt staging models, not here.
- **`extract/sources/<name>/`** — one folder per source, each self-contained:
  - `client.py`: thin wrapper around that source's API.
  - `loaders/`: one `Loader` subclass per dataset.
  - `__init__.py`: exports `DATASETS`, a `{name: loader_factory}` dict.
  - Registered in `extract/sources/__init__.py`'s `SOURCES` dict — that's the only
    place a new source needs to be wired in.
- **`extract/run.py`** — generic CLI: `python -m extract.run --source <name> --dataset <name|all>`.
- **`dbt/`** owns all transformation logic, organized the same way:
  - `models/staging/<source>/` — one `stg_*.sql` per raw table, deduped to one row
    per natural key (latest `_loaded_at` wins), renamed/cast.
  - `models/marts/` — the analytics-ready star schema (`dim_team`, `fact_game`, ...)
    built on staging. Marts are organized by business domain, not by source — if a
    second source feeds the same domain, its staging models land in the same marts.

## Setup

```
cp .env.example .env          # defaults are fine for local use
docker compose up -d          # starts Postgres on localhost:5432
python -m venv venv
venv\Scripts\activate         # PowerShell: venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Running

```
# 1. Land raw data (defaults to teams + last 7 days of games)
python -m extract.run --source mlb --dataset all
python -m extract.run --source mlb --dataset schedule --start-date 2026-04-01 --end-date 2026-04-30

# 2. Transform with dbt
cd dbt
dbt run --profiles-dir .
dbt test --profiles-dir .
```

dbt reads its connection from `dbt/profiles.yml`, which pulls `POSTGRES_*` values
from the environment via `env_var()`. Make sure the `.env` variables are exported
into your shell before running dbt (dbt does not auto-load `.env` the way the Python
extractor does via `python-dotenv`).

## Adding a new source

1. Create `extract/sources/<name>/client.py` with functions that call the new API.
2. Create `extract/sources/<name>/loaders/`, one `Loader` subclass per dataset (see
   `sources/mlb/loaders/teams.py` for the simple case, `schedule.py` for one with
   parameters).
3. Add `extract/sources/<name>/__init__.py` exporting a `DATASETS` dict, same shape
   as `sources/mlb/__init__.py`.
4. Register it in `SOURCES` in `extract/sources/__init__.py`.
5. Add `dbt/models/staging/<name>/_<name>__sources.yml` for the new raw tables, plus
   a `stg_*.sql` per table that dedupes on the natural key and renames columns.
6. Extend or add `marts/` models on top of the new staging models.

## Next steps for the MLB source

Good next endpoints: boxscore (`/game/{gamePk}/boxscore`) and play-by-play
(`/game/{gamePk}/playByPlay`) for pitch- and at-bat-level fact tables — both are more
deeply nested than teams/schedule, so `pd.json_normalize` alone won't flatten them;
plan on unpacking the nested lists (e.g. `plays`) before loading.
