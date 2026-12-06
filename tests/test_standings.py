"""Small checks for the standings script. Run: python3 -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import standings  # noqa: E402

TEAMS = standings.load_teams(Path(__file__).resolve().parent.parent / "data" / "teams.csv")


def game(week, home, away, hs, as_):
    return {"week": week, "date": "2026-01-01", "home": home, "away": away,
            "hs": hs, "as": as_, "final": hs is not None}


class StandingsTest(unittest.TestCase):
    def test_records_and_division(self):
        games = [game(1, "CIN", "PIT", 20, 10), game(2, "BAL", "CIN", 30, 17)]
        tbl = standings.build_table(TEAMS, games)
        self.assertEqual(tbl["CIN"]["all"].text(), "1-1")
        self.assertEqual(tbl["CIN"]["div"].text(), "1-1")
        self.assertEqual(tbl["PIT"]["all"].text(), "0-1")

    def test_tie_counts_half(self):
        tbl = standings.build_table(TEAMS, [game(1, "CIN", "CLE", 17, 17)])
        self.assertEqual(tbl["CIN"]["all"].pct, 0.5)

    def test_head_to_head_breaks_tie(self):
        # CIN and BAL both finish 1-1, but CIN beat BAL, so CIN ranks first.
        games = [game(1, "CIN", "BAL", 20, 10), game(2, "BAL", "CLE", 20, 10),
                 game(3, "PIT", "CIN", 20, 10)]
        tbl = standings.build_table(TEAMS, games)
        self.assertEqual(tbl["CIN"]["all"].pct, tbl["BAL"]["all"].pct)
        self.assertEqual(standings.rank(["BAL", "CIN"], tbl, TEAMS), ["CIN", "BAL"])

    def test_unplayed_games_ignored(self):
        tbl = standings.build_table(TEAMS, [game(1, "CIN", "CLE", None, None)])
        self.assertEqual(tbl["CIN"]["all"].n, 0)


if __name__ == "__main__":
    unittest.main()
