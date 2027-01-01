# team_forecast Database

A data pipeline that scrapes Golden State Warriors game logs from Basketball Reference, parses them into Parquet, and models them with dbt in DuckDB. The result is a game-level table with rest and recent-form features, ready for forecasting work.

## Architecture

```mermaid
flowchart TD
    BBR["Basketball Reference"] -->|"scrape.py: requests, 3s delay"| HTML[("data/raw/html<br/>warriors_games_*.html<br/>league_avg_*.html")]
    HTML -->|"parse.py: pd.read_html, strip comments, validate columns"| PQ[("data/raw/parquet<br/>warriors_games_*.parquet<br/>league_avg_*.parquet")]
    PQ -->|"dbt staging: read_parquet"| STG["stg_warriors_games<br/>stg_league_avg"]
    STG -->|"dbt marts: join league on season,<br/>days_rest, causal rolling 5/10 games"| MART["fct_warriors_games"]
    MART --> DB[("team_forecast/dev.duckdb")]
    MART -.->|"not built yet"| ML["MLflow training"]
    ML -.-> API["FastAPI prediction"]
```

## Quickstart

Requires [uv](https://docs.astral.sh/uv/). Seasons are named by their ending year, so `2019` means 2018-19.

```bash
# Install dependencies
uv sync

# 1. Download raw HTML (existing files are skipped)
uv run python -c "from team_forecast.scrape import main; main(seasons=range(2019, 2026))"

# 2. Parse HTML to Parquet
uv run python -c "from team_forecast.parse import main; main(seasons=range(2019, 2026))"

# 3. Build and test the dbt models (must run from team_forecast/)
cd team_forecast
uv run dbt build
```

The database is written to `team_forecast/dev.duckdb`.

## Components

| Path | Purpose |
|---|---|
| `src/team_forecast/scrape.py` | Downloads the Warriors game log and league season summary for each season |
| `src/team_forecast/parse.py` | Converts the saved HTML into two typed Parquet files per season |
| `team_forecast/models/staging/` | `stg_warriors_games` and `stg_league_avg`, read straight from Parquet |
| `team_forecast/models/marts/` | `fct_warriors_games` and its schema tests |
| `team_forecast/tests/` | Custom dbt tests |
| `team_forecast/profiles.yml` | DuckDB connection settings |
| `tests/test_scrape.py` | Offline scraper unit tests |

## Output: `fct_warriors_games`

One row per game, joined to that season's league averages (prefixed `lg_`), with:

- `days_rest`: date difference from the previous game in the same season
- Rolling averages over the previous 5 and 10 games for `team_points`, `opponent_points` and `team_fg_pct`

The rolling features are causal: they exclude the current game and reset each season. The first game of a season has no value, and early games average whatever history exists.

## Testing

```bash
# Scraper unit tests (from the project root, no network needed)
uv run pytest

# Data tests (from team_forecast/)
cd team_forecast
uv run dbt test
```

The 11 dbt tests cover nulls, accepted values, relationships, uniqueness of season and game number, row counts and rolling-feature causality.

## Design decisions

| Area | Decision | Tradeoff |
|---|---|---|
| Ingestion | Web scraper | Subject to the site's rate limits |
| Storage and quality | DuckDB with dbt tests | Speed |

## Status

**Working:** seasons 2019–2025 are fetched, parsed and loaded (547 games), and all 11 dbt tests pass.

**Not built yet:**
- Parser tests
- Model training and tracking (MLflow)
- Prediction API (FastAPI)
- Champion/challenger evaluation
- Scheduling (Prefect, dropped for now)

## Data

Data comes from [Basketball Reference](https://www.basketball-reference.com/). The scraper waits 3 seconds before each request. Downloaded data and database files are gitignored.
