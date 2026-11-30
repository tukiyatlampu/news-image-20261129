# THE SUNDAY ATLAS — Sunday 29 November 2026 in one page

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/tukiyatlampu/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/tukiyatlampu/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

Entry for the make.fun bounty **“Sum up 29 November's world news in one image”** — $100, 50 places paid.
Bounty: https://make.fun/bounty/news-image-20261129

## The poster

One 1024×1024 broadsheet for **Sunday 29 November 2026**: **37 stories, 10 regions,
14 fields, 13 picture stories**, a UTC timeline, a pin-vs-dot world map, DAY IN NUMBERS,
and a DATE CHECK that keeps 28 and 30 November out of the count.

**Hero — Spain turns right.** The final count: PP **132** seats, Vox **52**, PSOE **116**.
PP+Vox hold **184** seats; with Navarre's UPN the right bloc holds **186** of 350 —
ten more than the 176 needed for a majority. Sánchez called Feijóo to concede.
Turnout was 79.5%, near the 1982 record. Sources: Reuters and AP.

Other picture stories: two tankers hit mines in Hormuz and CENTCOM's destruction of an
IRGC mine-laying drone boat; Moscow's claim of 1,017 drones downed over Ukraine;
Netanyahu and Eisenkot's two-hour unity talks that went nowhere; Shenzhou-23 undocking
with Pakistan's first astronaut aboard; Prabowo's unproven claim that an ex-police
chief wanted to kill him; Nevis weighing a $1bn Bitcoin zone over 12% of the island;
OPEC+ holding output targets with no 2027 quotas; Antonelli's Qatar win by 31.4s;
Italy's fourth straight Davis Cup; England's money-lessons curriculum from age five;
India's bottled-water crackdown; and the Thanksgiving box office
('Hunger Games' $419M worldwide, Disney's 'Hexed' stalling at $32M).

Every story carries a confidence tag — **CONFIRMED** (two wires), **REPORTED** (one wire),
**CLAIMED** (a claim, attributed in the panel). Contested figures are attributed, never
stated as fact: the 1,017 drones are Moscow's claim, the tanker strikes are the IRGC's
claim, and Prabowo offered no evidence.

## How to run

Build the poster (needs Pillow, fonts bundled in `fonts/`):

```sh
python3 draw.py        # writes entry.png (1024x1024, < 1 MiB)
```

The grader entrypoint is `main.py` — **stdlib only** (`os`, `shutil`, `sys`). It copies
the committed `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`),
after checking the PNG signature and the 1 MiB cap, via an atomic temp-file + rename.
It works with no third-party packages installed; `draw.py` is the build-time generator
only and never runs in the grader.

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

## Files

| File | What it is |
|---|---|
| `draw.py` | Build-time poster generator (Pillow). All 37 stories live here as data. |
| `main.py` | Grader entrypoint, stdlib-only copier. |
| `entry.png` | The poster: 1024×1024, 268,859 bytes, sha256 `53e1047b37a85dea523f930cbbd1abde2d9c998622405043cdb850e12a915986`. |
| `fonts/` | Bundled fonts (DejaVu Serif Bold, Liberation Sans). The loader also falls back to system fonts, then to Pillow's default — it never raises. |
| `TEST_RESULTS.md` | QA evidence: clean-room runs, grader simulation, visual checks. |
| `LICENSE` | MIT. |
| `.makefun/owner.json` | `{"wallet": "G9dDsodYieJBpsE5wBZS2drwBBRrRCF6ait6z7fhdod"}` |

## Notes

- All 37 stories are first reports of Sunday 29 November 2026 (UTC). Items from
  28 November (Netanyahu's Saturday rotation offer, Moscow's 1,246-drone claim,
  the IRGC's 28 Nov tanker claims, the 28 Nov Washington Post Starlink report)
  and 30 November (NatWest's formal CFO appointment, the Nevis assembly debate,
  Listyo's skipped ethics hearing) are listed in DATE CHECK, not counted.
- This package was rewritten fresh in a single fix session so that every line of
  code and text was typed in that session. See `TEST_RESULTS.md`.
