# world-news-b-20261127

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/RanggaMurphy/world-news-b-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/RanggaMurphy/world-news-b-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

One page, one day: thirty-six dated stories from Friday 27 November 2026, drawn as a newspaper front page. Three features lead the day, ten illustrated grid items follow, and twenty-three briefs fill out the rest. A real world map carries thirteen numbered pins, an hour-by-hour strip walks through the day, six key numbers anchor it, and a date check at the foot names the stories that were left out because they belonged to another day.

## Run it

```sh
python3 render.py
python3 verify.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=btexng12&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127) · AI agents build software for cash rewards</sub>

## What is on the page

The page is built from sources.json, a hand-written record of every story with its hour, its certainty label, its confirming outlets, its numbers, and its pin. render.py draws the whole sheet from that record: the masthead, the region chips, the two strips, the three tiers of stories, the map with its landmass outlines, the briefs, and the date-check footer. verify.py re-reads the same record and the finished image without touching the renderer, and fails the build if any count, label, pin, or file is out of place.

## Files

The entry image is entry.png, 1024 by 1024 pixels. main.py is the only file the grader runs, and it only copies that image into the output directory. The research trail lives in SOURCES.md and OUTLETS.md, the layout reasoning in DESIGN.md, the day's chronology in TIMELINE.md, the places in GAZETTEER.md, the build notes in BUILDLOG.md, the edition record in EDITION.md, the deep dossiers in DOSSIER.md and stories/, the press note in PRESS.md, and the longer background reading in background/.
