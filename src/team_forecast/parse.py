"""Parse saved Basketball Reference HTML into parquet files.

data/raw/html/*.html  ->  data/raw/parquet/*.parquet
"""
from __future__ import annotations

import io
from pathlib import Path

import pandas as pd

from team_forecast.scrape import SEASONS

RAW_HTML = Path("data/raw/html")
RAW_PARQUET = Path("data/raw/parquet")

TEAM_STATS = [
    "fg", "fga", "fg_pct", "3p", "3pa", "3p_pct", "2p", "2pa", "2p_pct",
    "efg_pct", "ft", "fta", "ft_pct", "orb", "drb", "trb", "ast", "stl",
    "blk", "tov", "pf",
]
# Every column the game log must have; anything missing means the page changed.
EXPECTED_GAME_LOG = [
    "season", "game_no", "date", "home_away", "opponent", "result",
    "team_points", "opponent_points", "overtime",
    *[f"team_{s}" for s in TEAM_STATS],
    *[f"opp_{s}" for s in TEAM_STATS],
]

HOME_AWAY = {"@": "away", "N": "neutral"}


def _read_table(path: Path, table_id: str) -> pd.DataFrame:
    html = path.read_text()
    # Basketball Reference hides its tables inside HTML comments.
    html = html.replace("<!--", "").replace("-->", "")
    try:
        tables = pd.read_html(io.StringIO(html), attrs={"id": table_id})
    except ValueError:
        tables = []
    if len(tables) != 1:
        raise ValueError(f"{path}: expected 1 table '{table_id}', found {len(tables)}")
    return tables[0]


def _stat_name(stat: str) -> str:
    return stat.lower().replace("%", "_pct")


def _flatten_game_log(raw: pd.DataFrame) -> pd.DataFrame:
    """Turn the game log's two-row header into plain column names."""

    def rename(col: tuple[str, str]) -> str:
        top, stat = col
        if top == "Team":
            return f"team_{_stat_name(stat)}"
        if top == "Opponent":
            return f"opp_{_stat_name(stat)}"
        if top == "Score":
            return {
                "Rslt": "result",
                "Tm": "team_points",
                "Opp": "opponent_points",
                "OT": "overtime",
            }[stat]
        return {
            "Rk": "rk",
            "Gtm": "game_no",
            "Date": "date",
            "Unnamed: 3_level_1": "home_away",
            "Opp": "opponent",
        }[stat]

    out = raw.copy()
    out.columns = [rename(c) for c in raw.columns]
    return out


def parse_games(season: int, html_dir: Path = RAW_HTML) -> pd.DataFrame:
    raw = _read_table(html_dir / f"warriors_games_{season}.html", "team_game_log_reg")
    df = _flatten_game_log(raw)
    df["season"] = season

    missing = [c for c in EXPECTED_GAME_LOG if c not in df.columns]
    if missing:
        raise ValueError(f"{season}: game log is missing columns: {missing}")

    # The table repeats a header row once a month and ends with a totals row.
    df = df[pd.to_numeric(df["rk"], errors="coerce").notna()].copy()
    if df.empty:
        raise ValueError(f"{season}: game log has no game rows")

    df["game_no"] = df["game_no"].astype(int)
    df["date"] = pd.to_datetime(df["date"])
    df["home_away"] = df["home_away"].fillna("home").replace(HOME_AWAY)
    df["team_points"] = df["team_points"].astype(int)
    df["opponent_points"] = df["opponent_points"].astype(int)
    df["overtime"] = df["overtime"].notna()

    return df[EXPECTED_GAME_LOG].sort_values("game_no").reset_index(drop=True)


def parse_league_avg(season: int, html_dir: Path = RAW_HTML) -> pd.DataFrame:
    raw = _read_table(html_dir / f"league_avg_{season}.html", "per_game-team")
    row = raw[raw["Team"] == "League Average"]
    if len(row) != 1:
        raise ValueError(f"{season}: expected 1 'League Average' row, found {len(row)}")
    row = row.iloc[0].drop(labels=["Rk", "Team"])

    values: dict[str, object] = {"season": season}
    values.update({f"lg_{_stat_name(c)}": v for c, v in row.items()})
    return pd.DataFrame([values])


def main(seasons=SEASONS, html_dir: Path = RAW_HTML, out_dir: Path = RAW_PARQUET) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for season in seasons:
        games = parse_games(season, html_dir)
        league = parse_league_avg(season, html_dir)
        games_path = out_dir / f"warriors_games_{season}.parquet"
        league_path = out_dir / f"league_avg_{season}.parquet"
        games.to_parquet(games_path, index=False)
        league.to_parquet(league_path, index=False)
        print(f"{season}: wrote {len(games)} games -> {games_path} and {league_path}")


if __name__ == "__main__":
    main()
