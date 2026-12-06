#!/usr/bin/env python3
"""Compute NFL standings and the playoff picture from a scores CSV.

Input : data/scores.csv  (columns: week,date,home,away,home_score,away_score,status)
        data/teams.csv   (abbr,name,conference,division)
Output: data/standings.json and data/standings.js (what the web page shows) and a short text summary.

Usage:
    python3 scripts/standings.py                          # data/scores.csv -> data/standings.json
    python3 scripts/standings.py my_scores.csv out.json   # your own files

Only games with status "final" and both scores filled in are counted.

SIMPLIFIED TIEBREAKERS. The real NFL procedure has more steps (common games,
strength of victory and schedule, and more). This script ranks by:
  1. winning percentage (ties count as half a win)
  2. record in games among the tied teams (head to head)
  3. division record (only when every tied team is in the same division)
  4. conference record
  5. point differential
Treat close races as "too close to call" and check the official standings.
"""
import csv
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GAMES_IN_SEASON = 17


def load_teams(path):
    with open(path, newline="") as f:
        return {r["abbr"]: r for r in csv.DictReader(f)}


def load_games(path):
    games = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            final = r["status"] == "final" and r["home_score"] != "" and r["away_score"] != ""
            games.append({
                "week": int(r["week"]), "date": r["date"],
                "home": r["home"], "away": r["away"],
                "hs": int(r["home_score"]) if final else None,
                "as": int(r["away_score"]) if final else None,
                "final": final,
            })
    return games


class Rec:
    """Wins, losses and ties for one slice of the season."""
    def __init__(self):
        self.w = self.l = self.t = 0

    def add(self, result):
        if result == "W": self.w += 1
        elif result == "L": self.l += 1
        else: self.t += 1

    @property
    def n(self): return self.w + self.l + self.t

    @property
    def pct(self): return (self.w + 0.5 * self.t) / self.n if self.n else 0.0

    def text(self): return f"{self.w}-{self.l}" + (f"-{self.t}" if self.t else "")


def build_table(teams, games):
    tbl = {a: {"all": Rec(), "div": Rec(), "conf": Rec(), "pf": 0, "pa": 0,
               "h2h": defaultdict(Rec)} for a in teams}
    for g in games:
        if not g["final"]:
            continue
        for me, opp, pf, pa in ((g["home"], g["away"], g["hs"], g["as"]),
                                (g["away"], g["home"], g["as"], g["hs"])):
            res = "W" if pf > pa else "L" if pf < pa else "T"
            row = tbl[me]
            row["all"].add(res)
            row["pf"] += pf
            row["pa"] += pa
            row["h2h"][opp].add(res)
            if teams[me]["conference"] == teams[opp]["conference"]:
                row["conf"].add(res)
                if teams[me]["division"] == teams[opp]["division"]:
                    row["div"].add(res)
    return tbl


def rank(group, tbl, teams):
    """Order a list of teams best to worst using the simplified tiebreakers."""
    group = list(group)

    def h2h_pct(a, pool):
        r = Rec()
        for b in pool:
            if b != a:
                h = tbl[a]["h2h"][b]
                r.w += h.w; r.l += h.l; r.t += h.t
        return r.pct if r.n else 0.5

    def key_for(pool):
        same_div = len({(teams[a]["conference"], teams[a]["division"]) for a in pool}) == 1
        return lambda a: (
            tbl[a]["all"].pct,
            h2h_pct(a, pool),
            tbl[a]["div"].pct if same_div else 0,
            tbl[a]["conf"].pct,
            tbl[a]["pf"] - tbl[a]["pa"],
        )

    # first sort by pct, then break each tied block using the full key
    group.sort(key=lambda a: -tbl[a]["all"].pct)
    out, i = [], 0
    while i < len(group):
        j = i
        while j < len(group) and tbl[group[j]]["all"].pct == tbl[group[i]]["all"].pct:
            j += 1
        block = group[i:j]
        block.sort(key=key_for(tuple(block)), reverse=True)  # tuple copy: a list being sorted looks empty
        out.extend(block)
        i = j
    return out


def team_row(a, tbl, teams, games_left):
    t = tbl[a]
    return {
        "abbr": a, "name": teams[a]["name"],
        "record": t["all"].text(), "pct": round(t["all"].pct, 3),
        "div": t["div"].text(), "conf": t["conf"].text(),
        "pf": t["pf"], "pa": t["pa"], "diff": t["pf"] - t["pa"],
        "games_left": games_left[a],
    }


def compute(teams, games):
    tbl = build_table(teams, games)
    left = defaultdict(int)
    remaining = defaultdict(list)
    for g in games:
        if not g["final"]:
            for me, opp, where in ((g["home"], g["away"], "vs"), (g["away"], g["home"], "at")):
                left[me] += 1
                remaining[me].append({"week": g["week"], "date": g["date"], "opponent": opp, "where": where})

    result = {}
    for conf in ("AFC", "NFC"):
        divisions = {}
        winners = []
        for div in ("East", "North", "South", "West"):
            members = [a for a, t in teams.items() if t["conference"] == conf and t["division"] == div]
            order = rank(members, tbl, teams)
            divisions[div] = [team_row(a, tbl, teams, left) for a in order]
            winners.append(order[0])
        winners = rank(winners, tbl, teams)
        rest = [a for a, t in teams.items() if t["conference"] == conf and a not in winners]
        rest = rank(rest, tbl, teams)
        seeds = []
        for n, a in enumerate(winners + rest[:3], start=1):
            row = team_row(a, tbl, teams, left)
            row["seed"] = n
            row["role"] = "division leader" if n <= 4 else "wild card"
            seeds.append(row)
        hunt = [dict(team_row(a, tbl, teams, left), seed=None) for a in rest[3:6]]
        result[conf] = {"seeds": seeds, "in_the_hunt": hunt, "divisions": divisions}

    cin = team_row("CIN", tbl, teams, left)
    div_order = rank([a for a, t in teams.items() if t["division"] == "North" and t["conference"] == "AFC"], tbl, teams)
    rival = next(a for a in div_order if a != "CIN")
    cin_w, riv_l = tbl["CIN"]["all"].w, tbl[rival]["all"].l
    magic = max(0, GAMES_IN_SEASON + 1 - cin_w - riv_l)
    seed = next((s["seed"] for s in result["AFC"]["seeds"] if s["abbr"] == "CIN"), None)
    last_final = max((g["date"] for g in games if g["final"]), default=None)
    return {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "games_final": sum(1 for g in games if g["final"]),
        "games_total": len(games),
        "last_final_date": last_final,
        "tiebreakers": "simplified: win pct, head to head among tied teams, division record, conference record, point differential",
        "bengals": {
            **cin,
            "afc_seed": seed,
            "division_rank": 1 + div_order.index("CIN"),
            "division_rival": teams[rival]["name"],
            "magic_number_for_division": magic,
            "magic_note": "17 + 1 - Bengals wins - second-place team's losses (ties ignored). Simplified, ignores tiebreakers.",
            "remaining": sorted(remaining["CIN"], key=lambda r: r["week"]),
        },
        **result,
    }


def main():
    scores = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "scores.csv"
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "data" / "standings.json"
    teams = load_teams(ROOT / "data" / "teams.csv")
    data = compute(teams, load_games(scores))
    out.write_text(json.dumps(data, indent=1) + "\n")
    # Same data as a script tag, so the page can draw before first paint (no layout jump).
    out.with_suffix(".js").write_text("window.STANDINGS = " + json.dumps(data, separators=(",", ":")) + ";\n")
    b = data["bengals"]
    print(f"{b['name']}: {b['record']}  AFC seed {b['afc_seed']}  division rank {b['division_rank']}")
    print(f"Games counted: {data['games_final']} of {data['games_total']}  (through {data['last_final_date']})")
    for conf in ("AFC", "NFC"):
        print(f"\n{conf} seeds")
        for s in data[conf]["seeds"]:
            print(f"  {s['seed']}. {s['name']:<24} {s['record']:<7} {s['role']}")
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()
