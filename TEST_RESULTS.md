# TEST RESULTS — news-image-20261129 ("THE SUNDAY ATLAS")

## Fresh rewrite note

This package was rewritten from scratch in a single fix session on 30 Nov 2026.
`draw.py`, `main.py`, `README.md` and this file were typed fresh with the write/edit
tools in that session. The previous package's code and text files were deleted
unread, and the reference package for 20261128 was never opened. The only thing
carried over visually was the earlier `entry.png`, viewed as an image to keep the
same story set and poster design. `fonts/`, `LICENSE` and `.makefun/owner.json`
were not touched. That is why the thinking trace for this package is fully
authored in-session: every line was written here, not retyped from a read file.

## Fix session 2 — card #9 illustration (30 Nov 2026, 15:51 WIB)

Parent's full-size inspection found one visual defect: in picture story #9
("Antonelli wins in Qatar…", LUSAIL · FORMULA 1) the art band carried a
giant black oval that covered the caption, the card meta line and the
headline. Cause: `art_track` drew `d.arc` with a bounding box
`[x - 40, y - 30, x + 200, y + h + 30]` — 30 px above and below the 24 px
band — so the arc spilled out of the band; two of its red "debris" dots
were also placed below the band. Fix, by edit only in this session, in
`art_track` and nowhere else: the circuit is now a rounded-rectangle loop
drawn strictly inside the band (`[x + 8, y + 2, x + 208, y + 13]`; caption
starts at `y + 15`, "GAP 31.4s" label at `x + w - 110`), with a 3×5
checkered start/finish strip, a red leader car and a grey chaser car on
the top straight just before the line, and two small red debris dots on
the lower straight. No other card, text, number or layout line was touched;
`main.py`, `fonts/`, `LICENSE` and `.makefun/owner.json` were not touched.
New `entry.png`: **1024×1024, RGB, 268,859 bytes** (25.6% of the 1 MiB cap),
sha256 `53e1047b37a85dea523f930cbbd1abde2d9c998622405043cdb850e12a915986`.
QA re-run in full after the fix (see sections below): clean-room 2×
byte-identical, grader-sim 2× exit 0 byte-identical, visual full-size +
300×300 inspected — card #9 band is clean, no new overlap anywhere.

## Poster

- `entry.png`: **1024×1024, RGB, 268,859 bytes** (cap 1,048,576 — 25.6% of cap)
- sha256: `53e1047b37a85dea523f930cbbd1abde2d9c998622405043cdb850e12a915986`
- Contents: 37 stories (13 picture stories + 24 briefs), 10 regions, 14 fields
- Regions: EUROPE 12, NORTH AMERICA 10, MIDDLE EAST 5, EAST ASIA 2, GLOBAL 2,
  LATIN AMERICA 2, SOUTHEAST ASIA 1, SOUTH ASIA 1, AFRICA 1, OCEANIA 1
  (largest band 12/37 = 32.4%, under the one-third cap; every region ≥ 1)
- Fields: SPORT 11, POLITICS 6, CONFLICT 4, DIPLOMACY 3, CULTURE 2, FINANCE 2,
  TECH 2, SPACE 1, ENERGY 1, ECONOMY 1, EDUCATION 1, HEALTH 1, JUSTICE 1,
  WEATHER 1 (sums to 37)
- Hero #1: Spain — PP 132, Vox 52, PSOE 116; PP+Vox 184; right bloc 186 with
  2 UPN seats; Sánchez conceded and called Feijóo. Verified against Reuters,
  AP, Le Monde, Xinhua and The Times (final count, not the 134-seat projection
  that circulated while counting was at 99.7%).
- Timeline: 7 UTC beats (06:04Z, 11:39Z, 15:42Z, 18:08Z, 18:49Z, 20:35Z,
  21:21Z), each grounded in a UTC-stamped wire report.
- DATE CHECK: 4 items excluded from 28 Nov, 3 from 30 Nov, 4 "Not yet".

## draw.py — clean-room determinism (2×)

```
env -i PATH=/usr/bin:/bin HOME=/home/hatch python3 draw.py
WROTE .../entry.png 268859 bytes sha256=53e1047b37a85dea523f930cbbd1abde2d9c998622405043cdb850e12a915986
env -i PATH=/usr/bin:/bin HOME=/home/hatch python3 draw.py
WROTE .../entry.png 268859 bytes sha256=53e1047b37a85dea523f930cbbd1abde2d9c998622405043cdb850e12a915986
```

Exit 0 both times, byte-identical (re-run 30 Nov 2026 15:56 WIB after the
card #9 fix; the pre-fix runs produced 269506 bytes /
`f0a18c9f…e1c9434`). `draw.py` also self-checks its counts on every
run (`check_counts`: 13 picture stories, 24 briefs, 37 total, 10 regions,
14 fields, largest region ≤ one third) and asserts them before drawing.

## main.py — grader simulation (2×)

- Import check (AST parse): imports are exactly `os`, `shutil`, `sys` — stdlib only.
- Simulation: read-only package copy (`chmod -R a-w`), `cwd=/`, clean env
  (`TZ=UTC PYTHONHASHSEED=0 LANG=C.UTF-8 MAKEFUN_BOT_DIR/MAKEFUN_OUTPUT_DIR`),
  `python3 -P -s main.py`:
  - Run 1: exit 0 — `copied .../entry.png (268859 bytes) -> .../entry.png (verified)`,
    output sha256 `53e1047b...a915986` (identical to `entry.png`).
  - Run 2: exit 0 — same output, same sha256, byte-identical to run 1.
  (Re-run 30 Nov 2026 15:56 WIB after the card #9 fix; the pre-fix runs
  copied 269506 bytes / `f0a18c9f…e1c9434`.)
- No-Pillow probe: fresh `python3 -m venv` (no system site-packages;
  `import PIL` fails there), `main.py` run with that interpreter: exit 0,
  output sha256 identical. The entrypoint does not need Pillow.
- `main.py` was revised twice meaningfully after its first draft in this
  session: (1) destination-directory creation + writability guard,
  (2) post-copy verification (size match + PNG signature re-check).

## Visual check

- Full-size (1024×1024) inspected: masthead, BY FIELD strip, timeline, all 13
  picture cards, map, DAY IN NUMBERS, 24 briefs in 4 columns, DATE CHECK and
  footer all fit inside the canvas. No text overflow or overlap in any card:
  every headline fits 2 lines, every body 2 lines, every WHY 1 line
  (measured with `fit_lines` before rendering; zero ellipses triggered).
- 300×300 downscale inspected: masthead "THE SUNDAY ATLAS" stays legible, the
  grid, hero card, map and numbers remain readable as a newspaper page.
- Card #9 re-inspected zoomed after the fix (30 Nov 2026 15:56 WIB): the band
  now shows a clean circuit loop with two cars and a checkered finish strip,
  "GAP 31.4s" and "LUSAIL -- 10TH WIN OF THE SEASON" both fully legible, no
  black oval, nothing spilling into the meta line, headline or card #6 above.
  Full poster re-inspected after the fix: no new overlap or overflow in any
  card (only `art_track` changed, so all other pixels are as before).

## SolAPI judge

- Health check 30 Nov 2026: `list-models` returned HTTP 200 with
  `gpt-6.1-sol` available (no 401). No judge score is claimed: the SolAPI
  helper takes text only and cannot see the poster, so a visual judge pass was
  not possible through it. Visual inspection above is the substitute.

## Accuracy fixes vs the previous draft

While re-researching every story from the wires, three items in the old draft
were found wrong or unverifiable and were replaced with verified 29 Nov items
in the same region:

- Brief 36: the Australia–New Zealand women's rugby league final (34–10) was
  played **15 Nov**, not 29 Nov → replaced by Ireland 34–14 Australia
  (Nations Championship finals weekend, 29 Nov, Reuters).
- Brief 27: "Trump Force One" naming could not be verified; the underlying
  Air Force One story dates to June 2026 → replaced by Trump's Sunday remarks
  that Iran may have used Starlink in attacks on US forces, denied by SpaceX (AP).
- Brief 18 ("Starmer £4bn …") and brief 23 ("Vance joins …") were garbled in
  the old render; the verified 29 Nov stories are Scotland 34–26 Argentina
  (Reuters) and Vance joining Trump for a rare golf round in Florida (AP).
- Brief 15 ("Russia's sports comeback") and brief 22 (MSF Gaza) were not
  independently verifiable → replaced by England 8–26 New Zealand (Reuters)
  and the Israeli cabinet clearing an international stabilisation force for
  Gaza (Times Now, 29 Nov live blog).

## Files

```
draw.py          build-time poster generator (Pillow), written fresh here
main.py          grader entrypoint, stdlib-only, revised 2x in this session
entry.png        1024x1024, 268,859 bytes, sha256 53e1047b...a915986
README.md        poster + bounty + how to run, written fresh here
TEST_RESULTS.md  this file, written fresh here
fonts/           4 bundled TTFs (untouched)
LICENSE          MIT (untouched)
.makefun/owner.json  58 bytes (untouched)
```
