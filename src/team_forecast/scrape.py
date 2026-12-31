"""Download raw Basketball Reference pages for the Golden State Warriors.

Only fetches and saves HTML. Parsing is a separate step.
"""
from __future__ import annotations

import time
from pathlib import Path

import requests

BASE_URL = "https://www.basketball-reference.com"
USER_AGENT = "team-forecast/0.1 (personal learning project)"
RAW_DIR = Path("data/raw/html")
DELAY_SECONDS = 3.0

# Basketball Reference names seasons by their ending year:
# 2019 == the 2018-19 season.
SEASONS = range(2019, 2026)  # 2018-19 .. 2024-25 (train + test)


def page_urls(season: int) -> dict[str, str]:
    """The two pages needed for one season."""
    return {
        f"warriors_games_{season}.html": f"{BASE_URL}/teams/GSW/{season}/gamelog/",
        f"league_avg_{season}.html": f"{BASE_URL}/leagues/NBA_{season}.html",
    }


def fetch(url: str, session: requests.Session) -> str:
    """Download one page and fail loudly if it is not usable."""
    time.sleep(DELAY_SECONDS)  # stay polite so we don't get rate limited
    response = session.get(url, timeout=30)
    response.raise_for_status()
    if not response.text.strip():
        raise ValueError(f"empty page: {url}")
    return response.text


def fetch_season(season: int, session: requests.Session, out_dir: Path = RAW_DIR) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for filename, url in page_urls(season).items():
        path = out_dir / filename
        if path.exists():
            print(f"skip {path} (already downloaded)")
            continue
        html = fetch(url, session)  # fully downloaded before we write
        path.write_text(html)
        print(f"wrote {path}")


def main(seasons=SEASONS, out_dir: Path = RAW_DIR) -> None:
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT
    for season in seasons:
        fetch_season(season, session, out_dir)


if __name__ == "__main__":
    main()