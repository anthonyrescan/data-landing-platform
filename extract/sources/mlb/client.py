"""Thin client for the public MLB Stats API (no auth required)."""

import requests

BASE_URL = "https://statsapi.mlb.com/api/v1"


def get_teams(sport_id: int = 1, season: int | None = None) -> list[dict]:
    params = {"sportId": sport_id}
    if season:
        params["season"] = season
    resp = requests.get(f"{BASE_URL}/teams", params=params, timeout=30)
    resp.raise_for_status()
    return resp.json()["teams"]


def get_schedule(start_date: str, end_date: str, sport_id: int = 1) -> list[dict]:
    """Returns one row per game between start_date and end_date (inclusive, YYYY-MM-DD)."""
    params = {"sportId": sport_id, "startDate": start_date, "endDate": end_date}
    resp = requests.get(f"{BASE_URL}/schedule", params=params, timeout=30)
    resp.raise_for_status()
    games = []
    for day in resp.json().get("dates", []):
        games.extend(day.get("games", []))
    return games
