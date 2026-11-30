# THE SUNDAY ATLAS — news-image-20261129

One image that sums up the world's news of **Sunday 29 November 2026**:
a 1024×1024 broadsheet poster drawn entirely by `draw.py` (Python 3, stdlib + Pillow),
shipped by the stdlib-only `main.py` copier.

[![make.fun bounty](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/c/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/tukiyatlampu/news-image-20261129/rank.svg)](https://make.fun/c/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/tukiyatlampu/news-image-20261129/reward.svg)](https://make.fun/c/news-image-20261129)

## What's on the page

- **37 stories, 10 regions, 14 fields, 13 picture stories** — every story first
  reported on Sunday 29 November 2026 (any time zone).
- Hero leads: Spain's election (PP 132, Vox 52, Sanchez concedes), two tankers
  hitting mines in the Strait of Hormuz, and Ukraine's air war with Moscow
  claiming 1,017 drones downed — each with two sources and a WHY line.
- A UTC timeline strip, a DAY IN NUMBERS rail, a dotted world map (numbered
  pins 1–13 for the picture stories, dots for the briefs), 24 numbered briefs
  in ten region bands with outlets in brackets, and a DATE CHECK strip that
  lists what was left out (28 Nov and 30 Nov items) and what had not happened yet.
- Every story carries a confidence tag (CONFIRMED / REPORTED / CLAIMED).
  Contested claims are attributed in the panel: Iran's mine claims run beside
  CENTCOM's account, and Prabowo's "wanted to kill me" charge is flagged as
  reported without evidence.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024×1024 PNG, 241,883 bytes)
```

`main.py` only copies the committed `entry.png` (see TEST_RESULTS.md for the
grader-sim proof). To regenerate the poster from scratch:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 draw.py
```

No network. Both programs are deterministic: repeated runs write
byte-identical output (verified, see TEST_RESULTS.md). `entry.png` in this
repository is the exact image the program writes.

## License

MIT — see LICENSE.
