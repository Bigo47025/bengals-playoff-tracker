#!/usr/bin/env python3
"""Download the NFL regular-season schedule and scores into data/scores.csv.

Source: ESPN's public scoreboard feed (site.api.espn.com). Standard library only.
Scores are only filled in for games that have finished.

Usage:
    python3 scripts/fetch_scores.py            # season 2026, weeks 1-18
    python3 scripts/fetch_scores.py 2026 18    # season and number of weeks
"""
import csv
import json
import sys
import time
import urllib.request
from pathlib import Path

SEASON = int(sys.argv[1]) if len(sys.argv) > 1 else 2026
WEEKS = int(sys.argv[2]) if len(sys.argv) > 2 else 18
OUT = Path(__file__).resolve().parent.parent / "data" / "scores.csv"
URL = ("https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
       "?dates={season}&seasontype=2&week={week}")
FIELDS = ["week", "date", "home", "away", "home_score", "away_score", "status"]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "bengals-playoff-tracker/1.0"})
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except Exception as err:
            print("retrying:", err)
            time.sleep(2)
    raise RuntimeError("could not fetch " + url)


def main():
    rows = []
    for week in range(1, WEEKS + 1):
        data = get(URL.format(season=SEASON, week=week))
        for ev in data.get("events", []):
            comp = ev["competitions"][0]
            teams = {c["homeAway"]: c for c in comp["competitors"]}
            final = ev["status"]["type"]["completed"]
            rows.append({
                "week": week,
                "date": ev["date"][:10],
                "home": teams["home"]["team"]["abbreviation"],
                "away": teams["away"]["team"]["abbreviation"],
                "home_score": teams["home"].get("score", "") if final else "",
                "away_score": teams["away"].get("score", "") if final else "",
                "status": "final" if final else "scheduled",
            })
        time.sleep(0.3)
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    played = sum(1 for r in rows if r["status"] == "final")
    print(f"wrote {len(rows)} games ({played} final) to {OUT}")


if __name__ == "__main__":
    main()
