<div align="center">

<a href="https://bigo47025.github.io/bengals-playoff-tracker/"><img src="docs/hero.png" alt="Bengals Playoff Picture screenshot" width="100%"></a>

# Bengals Playoff Picture

**A Python script turns public game scores into AFC standings and seeds; a static page shows them.**

<a href="https://bigo47025.github.io/bengals-playoff-tracker/"><img alt="Live demo" src="https://img.shields.io/badge/Live_demo-open-fb4f14?style=for-the-badge&logo=githubpages&logoColor=white"></a>
<img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white">
<img alt="JavaScript" src="https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black">
<a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-3fb950?style=for-the-badge"></a>

### [Open the live site →](https://bigo47025.github.io/bengals-playoff-tracker/)

</div>

**Fan-made. Not affiliated with, or endorsed by, the NFL or the Cincinnati Bengals.**

A small playoff-picture page for the 2026 Cincinnati Bengals. A Python script reads a CSV of game scores, works out the standings, picks the seven AFC and seven NFC playoff teams, and writes a JSON file that a static web page displays.

## Features

- Bengals record, AFC seed, AFC North rank, games left and a simple division magic number
- The Bengals' remaining schedule
- AFC and NFC seeds 1 to 7, the AFC North table, and the next teams in line

## How it works

```
ESPN public scoreboard  ->  data/scores.csv  ->  scripts/standings.py  ->  data/standings.json  ->  index.html
   (fetch_scores.py)         (one row per game)      (does the math)         (what the page reads)
```

| File | What it does |
| --- | --- |
| `scripts/fetch_scores.py` | Downloads the season's games from [ESPN's public scoreboard feed](https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard) and writes `data/scores.csv` |
| `scripts/standings.py` | Reads the scores and `data/teams.csv`, computes records and seeds, writes `data/standings.json` |
| `data/scores.csv` | `week, date, home, away, home_score, away_score, status` |
| `data/teams.csv` | Each team's name, conference and division |
| `tests/test_standings.py` | A few checks on the standings math |
| `index.html`, `assets/js/app.js`, `assets/css/styles.css` | The page. No build step, no framework |

## Tech

- Python
- JavaScript
- No build step, no framework, no server: static files on GitHub Pages

## Run locally

```sh
git clone https://github.com/Bigo47025/bengals-playoff-tracker.git
cd bengals-playoff-tracker
python3 -m http.server 8000   # then open http://localhost:8000
```

### Refresh the numbers

Python 3 only, no packages to install.

```bash
python3 scripts/fetch_scores.py      # pull the latest scores from ESPN
python3 scripts/standings.py         # recompute standings and seeds
python3 -m unittest discover tests   # optional: run the checks
```

Then commit `data/` and push. GitHub Pages will update in a minute or two.

You can also point the script at your own scores file: `python3 scripts/standings.py my_scores.csv out.json`. Games count only when `status` is `final` and both scores are filled in.

## Project structure

```text
bengals-playoff-tracker/
├── assets/
│   ├── css/  # styles
│   │   └── styles.css
│   ├── img/  # icons and images
│   │   ├── banner.svg
│   │   └── icon.svg
│   └── js/  # app code
│       └── app.js
├── data/  # data files the app reads
│   ├── scores.csv
│   ├── standings.json
│   └── teams.csv
├── docs/
│   ├── hero.png  # README hero image
│   └── social-preview.png  # 1280×640 link preview image
├── scripts/
│   ├── fetch_scores.py
│   └── standings.py
├── tests/  # automated tests
│   └── test_standings.py
├── index.html  # the page (GitHub Pages serves it from the repo root)
├── LICENSE  # MIT
└── README.md
```

## Notes and limits

### Tiebreakers are simplified

The real NFL procedure has many steps. This script ranks teams by:

1. Winning percentage (a tie counts as half a win)
2. Record in games among the tied teams
3. Division record (only if all the tied teams share a division)
4. Conference record
5. Point differential

Close races can come out differently under the official rules, so treat them as too close to call. The division magic number is `17 + 1 - Bengals wins - second-place team's losses` and ignores tiebreakers.

## Credits and sources

### Data and attribution

Game scores come from ESPN's public scoreboard feed. This project is unofficial and is not affiliated with ESPN, the NFL or any team. Team names are used only to identify teams. No logos or league artwork are included. Check the [official NFL standings](https://www.nfl.com/standings/) for the real thing.

Data snapshot in this repo: see the date at the top of the live page.

## License

Released under the [MIT License](LICENSE).

Code is MIT. See [LICENSE](LICENSE).
