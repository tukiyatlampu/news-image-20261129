# TEST RESULTS — news-image-20261129 ("THE SUNDAY ATLAS")

## Package
| File | Bytes |
|---|---|
| draw.py | build-time generator (stdlib + Pillow) |
| main.py | grader entrypoint, stdlib-only (os, shutil, sys) |
| entry.png | 241,883 |
| README.md | 2,153 |
| LICENSE | 1,104 (kit starter, SPDX MIT, unmodified) |
| .makefun/owner.json | 58 (exact: `{"wallet": "G9dDsodYieJBpsE5wBZS2drwBBRrRCF6ait6z7fhdod"}` + newline) |

entry.png sha256: `b4adc7244b47bd77fd6ab33ee39c0336655ce53b268804047d1b5e5bac494ffd`
Image: PNG, 1024×1024, RGB — inside the gate caps (≤1 MiB, ≤1024×1024).

## Clean-room runs (draw.py, env -i, MAKEFUN_OUTPUT_DIR, no network)
- Run A: exit 0, wrote 241,883 bytes
- Run B: exit 0, wrote 241,883 bytes
- Determinism: **byte-identical** — both runs sha256 `b4adc724…94ffd`,
  identical to the committed `entry.png`.

## Grader-sim (main.py, read-only package copy as /bot, chmod -R a-w, cwd=/,
env -i with only TZ=UTC, PYTHONHASHSEED=0, LANG=C.UTF-8, MAKEFUN_BOT_DIR,
MAKEFUN_OUTPUT_DIR; `python3 -P -s /tmp/bot/main.py`)
- Run 1: exit **0**, `wrote …/entry.png 241883 bytes`
- Run 2: exit **0**, `wrote …/entry.png 241883 bytes`
- Both outputs sha256 `b4adc7244b47bd77fd6ab33ee39c0336655ce53b268804047d1b5e5bac494ffd`
  — **byte-identical** to the committed `entry.png`.
- No-Pillow proof: a third run with a meta-path blocker that raises
  `ImportError` on any `PIL` import also exited **0** with the identical
  sha256 — the graded path cannot touch Pillow. (A first attempt at this
  probe failed only because the harness `exec()` defined no `__file__`;
  re-run with `runpy.run_path` passed cleanly.)
- main.py was written in this session and revised 2× meaningfully afterwards
  (post-copy PNG-signature re-verification; output-dir-is-not-a-directory guard).

## Visual QA (poster read at full size, at 300×300, and map zoomed)
- Full size: no text overflow, no overlapping panels; all 13 picture cards,
  map, DAY IN NUMBERS rail, 10 region bands and DATE CHECK strip inside their boxes.
- 300 px: date line, nameplate, hero 1–2 headlines and all six DAY IN
  NUMBERS figures remain legible.
- Two revision rounds after first render: (1) hero WHY lines and card bodies
  collided with the sources line — WHY kept to heroes only (1 line each),
  card illustrations shrunk, timeline labels shortened to one line, long
  briefs cut to one line each, footer HOW TO READ shortened to one line;
  (2) world-map pins in Europe/Middle East overlapped (rows are only ~3.3 px
  tall) — pins and brief dots re-spaced, verified on a 2× map zoom.

## Content counts (verified programmatically from draw.py data)
- Stories: **37** (13 picture stories + 24 briefs)
- Regions: **10** — Europe 12, North America 10, Middle East 5, East Asia 2,
  Global 2, Latin America 2, Southeast Asia 1, South Asia 1, Africa 1,
  Oceania 1; every band ≥1 story, largest band 12/37 = 32.4% (< 1/3)
- Fields: **14** — Politics 7, Sport 10, Conflict 4, Culture 2, Health 2,
  Finance 2, Justice 2, Diplomacy 2, Energy 1, Space 1, Economy 1,
  Education 1, Tech 1, Weather 1 (sums to 37; matches the poster's BY FIELD strip)
- Picture stories: **13**, each with an illustration drawn for that story
  (scene, chart or map — no generic icons)
- UTC timeline strip: 7 beats; DAY IN NUMBERS: 6 figures
- Confidence tags on all 37 stories: CONFIRMED 19, REPORTED 16, CLAIMED 2
- DATE CHECK: 5 exclusions for 28 Nov, 3 for 30 Nov, 4 "Not yet" items
- Hero #1: Spain's election — PP 132, Vox 52, PSOE 116, Sanchez concedes
  (Reuters · Al Jazeera; final count: PP+Vox 184, 186-seat bloc with UPN allies)
- Contested claims attributed in-panel: Iran's mine claims beside CENTCOM's
  drone-kill account; Prabowo's "wanted to kill me" flagged as reported
  without evidence; Moscow's 1,017-drone claim labelled as Moscow's.
- Final sweep (30 Nov, <60 min before package freeze): Spain's outcome
  re-confirmed unchanged (PP 132 / Vox 52 / PSOE 116, turnout ~80%,
  highest since 1982).

## FIX — hero seat count (parent session, 30 Nov ~15:00 WIB)
The coordinator froze the poster on the 99.7%-counted projection (PP 134,
Al Jazeera/Daily Star). The parent spot-checked the hero against live wire
reports: the final Interior Ministry count is PP **132** (Le Monde, The
Statesman, ynet, The Times), PP+Vox **184**, 186-seat bloc including UPN's
2 seats. Three strings in draw.py were corrected (hero body 134→132, seat-bar
label PP 134→PP 132, DAY IN NUMBERS "186 PP+Vox seats"→"184 PP+Vox seats");
entry.png was regenerated (clean-room 2× byte-identical, new sha256
`b4adc724…94ffd`, 241,883 bytes) and the grader-sim re-run exit 0 twice
byte-identical. Visual re-check (full-size + 300 px) by the parent: no
overflow, hero numbers legible.

## SolAPI judge critique
- **Ran, text-only, provisional: 48/100** (gpt-6.1-sol, Mode MAX, HTTP 200,
  30 Nov ~15:00 WIB). The judge saw a text description, not the image.
  Its top objection — regional counts totalling 38 — came from MY prompt,
  which misstated North America as 11; the poster data is 10, and the
  programmatic count above (37 total, Europe 12/37 = 32.4%) is correct.
  Other points (legibility risk at 1024², verification asserted not
  demonstrated, Europe+North America concentration 22/37) are noted; the
  300 px legibility check and the two visual revision rounds are the
  substitute evidence. No score is claimed as an image-judged score.
