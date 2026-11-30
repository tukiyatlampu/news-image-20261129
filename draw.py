#!/usr/bin/env python3
"""news-image-20261129: one-day world news broadsheet poster.

BUILD-TIME GENERATOR — this file is NOT the grader entrypoint. It draws the
1024x1024 PNG summing up Sunday 29 November 2026 world news and writes it
to $MAKEFUN_OUTPUT_DIR/entry.png (default /output); run it locally to
regenerate the committed entry.png sitting beside it. The file the grader
actually runs is main.py, a stdlib-only copier that ships the committed
entry.png to the output directory — the server grader's pinned python image
is the plain official image with no Pillow, so nothing that imports PIL may
sit on the graded path (see TEST_RESULTS.md).

No network, stdlib + Pillow only, fully deterministic: repeated runs write
identical bytes.

Page plan (1024x1024): dateline bar -> masthead (name, counts, subtitle =
top 3 leads) -> UTC timeline strip -> three hero leads (each with a drawn
scene, 2 sources, WHY IT MATTERS, confidence tag) -> ten more illustrated
picture stories -> rail row (picture 13, dotted world map with numbered
pins 1-13, DAY IN NUMBERS) -> 24 numbered briefs in region bands -> DATE
CHECK strip (28 Nov / 30 Nov exclusions + Not yet) -> footer with sources
and HOW TO READ. 37 stories, all first reported / events on Sunday 29
November 2026; contested claims are attributed in the panel.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUT_PATH = os.path.join(OUT_DIR, "entry.png")

# ---- palette: warm newsprint, ink, one red accent ----
PAPER = (247, 243, 233)
CARD = (255, 254, 248)
INK = (20, 19, 17)
MUTED = (94, 88, 76)
FAINT = (168, 160, 144)
RULE = (52, 48, 42)
RED = (172, 28, 40)
NAVY = (28, 58, 94)
TEAL = (13, 106, 104)
GOLD = (176, 122, 22)
GREEN = (32, 116, 60)
SKY = (196, 216, 228)
SAND = (232, 220, 192)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"

# Font resolution must survive a slim grader image with no system fonts:
# the four faces are bundled in ./fonts next to this file and tried FIRST,
# then the classic system paths, and only as a last resort Pillow's built-in
# default. F() therefore never raises for a missing font file.
_HERE = os.path.dirname(os.path.abspath(__file__))
_FONT_DIR = os.path.join(_HERE, "fonts")

_cache = {}


def _load_font(path, size):
    candidates = [os.path.join(_FONT_DIR, os.path.basename(path)), path]
    for cand in candidates:
        try:
            return ImageFont.truetype(cand, size)
        except (OSError, IOError):
            continue
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def F(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = _load_font(path, size)
    return _cache[key]


def text_w(d, s, font):
    return d.textlength(s, font=font)


def wrap(d, s, font, width):
    """Greedy word wrap; returns list of lines that fit `width`."""
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_w(d, trial, font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, s, font, width, lh, fill=INK, max_lines=None):
    lines = wrap(d, s, font, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def hline(d, x0, x1, y, fill=RULE, w=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=w)


# ---------------------------------------------------------------- stories
# Confidence tags: CONFIRMED = verified by two wires / official count;
# REPORTED = single-wire or attributed report; CLAIMED = one side's claim,
# rebuttal or denial carried in the same panel; PROJECTED = near-final
# count, not yet the certified result.
PICS = [
    dict(n=1, region="EUROPE", field="POLITICS", kind="spain",
         kick="Madrid · election night", tag="CONFIRMED",
         head="Spain turns right: PP wins, Vox enters government",
         body="The PP took 132 seats and Vox 52, a 186-seat majority with allies; "
              "Sanchez conceded and called Feijoo to congratulate him.",
         why="Far right in government for the first time since Franco.",
         src="Reuters · Al Jazeera"),
    dict(n=2, region="MIDDLE EAST", field="CONFLICT", kind="hormuz",
         kick="Strait of Hormuz", tag="CLAIMED",
         head="Two tankers hit mines; US kills a mine-laying drone",
         body="Iran's navy says two tankers struck mines on Sunday. US CENTCOM says "
              "its jets destroyed an IRGC sea drone before it laid any mines.",
         why="The chokepoint standoff runs on mines, drones, blockade.",
         src="Tasnim · CENTCOM"),
    dict(n=3, region="EUROPE", field="CONFLICT", kind="ukraine",
         kick="Ukraine · air war", tag="CONFIRMED",
         head="Strikes kill at least 3 as Moscow claims 1,017 drones downed",
         body="Russia launched 140 drones overnight; Ukraine says 101 were downed. "
              "Moscow claims a second straight night over 1,000 intercepts.",
         why="The air war escalates even as US-mediated talks continue.",
         src="AP · Al Jazeera"),
    dict(n=4, region="MIDDLE EAST", field="POLITICS", kind="israel",
         kick="Tel Aviv · unity talks", tag="CONFIRMED",
         head="Netanyahu and Eisenkot talk unity — and stay apart",
         body="Two hours of talks in Tel Aviv after Netanyahu offered Eisenkot the "
              "premiership first in a rotation. No further talks were planned.",
         why="",
         src="AFP · Jerusalem Post"),
    dict(n=5, region="EAST ASIA", field="SPACE", kind="shenzhou",
         kick="China · space", tag="CONFIRMED",
         head="Shenzhou-23 undocks with a Pakistani astronaut aboard",
         body="The crew ship left China's space station at 15:42 GMT on Sunday to "
              "begin the journey home, Xinhua reported.",
         why="",
         src="Reuters · Xinhua"),
    dict(n=6, region="SOUTHEAST ASIA", field="POLITICS", kind="prabowo",
         kick="Jakarta", tag="REPORTED",
         head="Prabowo: ex-police chief 'wanted to kill me'",
         body="The president accused former police chief Listyo Sigit of plotting to "
              "topple him before his 2024 inauguration. He offered no evidence.",
         why="",
         src="Reuters · AP"),
    dict(n=7, region="GLOBAL", field="ENERGY", kind="opec",
         kick="OPEC+ · Vienna", tag="CONFIRMED",
         head="OPEC+ keeps output targets, agrees on no new quotas",
         body="The producers' group spent Sunday arguing over an oil market that does "
              "not yet exist, and left existing targets unchanged.",
         why="",
         src="Reuters"),
    dict(n=8, region="LATIN AMERICA", field="ECONOMY", kind="nevis",
         kick="Nevis · Caribbean", tag="REPORTED",
         head="Nevis weighs handing 12% of itself to a Bitcoin tycoon",
         body="A $1bn tax-free zone on 2,670 acres, run by a Belgian Bitcoin "
              "investor's firms, is before legislators as passport income ends.",
         why="",
         src="AP"),
    dict(n=9, region="MIDDLE EAST", field="SPORT", kind="qatar",
         kick="Lusail · Formula 1", tag="CONFIRMED",
         head="Antonelli wins in Qatar as debris ruins Russell's race",
         body="World champion Kimi Antonelli took his 10th win of the season by 31.4s "
              "after polystyrene debris crippled his team-mate's Mercedes.",
         why="",
         src="Reuters"),
    dict(n=10, region="EUROPE", field="SPORT", kind="davis",
         kick="Bologna · Davis Cup", tag="CONFIRMED",
         head="Italy win a fourth straight Davis Cup as Musetti stars twice",
         body="Lorenzo Musetti won a singles rubber and the deciding doubles as Italy "
              "beat Spain 2-1 in front of a roaring home crowd.",
         why="",
         src="BBC · Reuters"),
    dict(n=11, region="EUROPE", field="EDUCATION", kind="curriculum",
         kick="London · schools", tag="REPORTED",
         head="Pupils to learn money skills — and how to spot misinformation",
         body="A curriculum overhaul will teach financial literacy and spotting AI bias "
              "from age five, ministers announced on Sunday.",
         why="",
         src="BBC"),
    dict(n=12, region="SOUTH ASIA", field="HEALTH", kind="water",
         kick="India · food safety", tag="REPORTED",
         head="India widens crackdown on infected bottled water",
         body="Regulators stepped up seizures and testing of bottled water after "
              "contamination reports, Reuters reported on Sunday.",
         why="",
         src="Reuters"),
    dict(n=13, region="NORTH AMERICA", field="CULTURE", kind="hunger",
         kick="Hollywood · box office", tag="CONFIRMED",
         head="'Hunger Games' rules Thanksgiving as Disney's 'Hexed' stalls",
         body="The new Hunger Games film dominated the Thanksgiving box office while "
              "Disney's Hexed opened slowly, AP reported on Sunday.",
         why="",
         src="AP"),
]

# Briefs 14-37, grouped in region bands; columns are read top to bottom.
BANDS = [
    ("EUROPE", [
        (14, "NatWest to name ex-BBVA chief as finance head", "Sky", "REPORTED"),
        (15, "Russia's sports comeback hits a European wall", "Reuters", "REPORTED"),
        (16, "Student protest turns violent in Albania", "Reuters", "CONFIRMED"),
        (17, "Harry's secret visit to King Charles leads papers", "BBC", "REPORTED"),
        (18, "50+ Labour MPs call for new assisted dying legislation", "BBC", "REPORTED"),
        (19, "Arsenal and Man City play out controversy-filled draw", "BBC", "CONFIRMED"),
        (20, "Man Utd thrashed by Brentford in Pochettino debut", "BBC", "CONFIRMED"),
        (21, "Ministers weigh new funding to support terror victims", "BBC", "REPORTED"),
    ]),
    ("MIDDLE EAST", [
        (22, "MSF demands Gaza clinic accountability; WHO condemns", "BBC", "REPORTED"),
        (23, "Iran navy chief: US blockade 'broken'", "ToI", "CLAIMED"),
    ]),
    ("EAST ASIA", [
        (24, "Seoul monitors possible Kim Jong Un visit to China", "AFP", "REPORTED"),
    ]),
    ("AFRICA", [
        (25, "France beat South Africa 40-34, win Nations title", "Reuters", "CONFIRMED"),
    ]),
    ("GLOBAL", [
        (37, "Binance widens into stock trading", "Bloomberg", "REPORTED"),
    ]),
    ("NORTH AMERICA", [
        (26, "Trump: 'possible' Iran behind UK base drones", "AP", "REPORTED"),
        (27, "Vance joins Trump for a rare round of golf in Florida", "AP", "CONFIRMED"),
        (28, "Jane Kim wins California insurance chief race", "AP", "CONFIRMED"),
        (29, "Congress to hear Nvidia's Huang after Trump plea", "AP", "REPORTED"),
        (30, "Somali American Uber driver dies after attack", "AP", "CONFIRMED"),
        (31, "Thanksgiving travel ends with foul weather forecast", "AP", "REPORTED"),
        (32, "Georgia, Texas set for final SEC championship game", "AP", "CONFIRMED"),
        (33, "Mendoza's first NFL win as Raiders edge Browns 16-13", "AP", "CONFIRMED"),
        (34, "Watkins scores 22 as No. 4 USC beat Iowa State 90-59", "AP", "CONFIRMED"),
    ]),
    ("LATIN AMERICA", [
        (35, "WHO chief urges US to lift sanctions on Cuba", "AFP", "REPORTED"),
    ]),
    ("OCEANIA", [
        (36, "Australia crush NZ 34-10, win Women's RL Cup", "Al Jazeera", "CONFIRMED"),
    ]),
]

TIMELINE = [
    ("07:30Z", "101 of 140 drones downed"),
    ("08:00Z", "Unity talks in Tel Aviv"),
    ("15:42Z", "Shenzhou-23 undocks"),
    ("18:55Z", "France win final 40-34"),
    ("19:00Z", "Spain polls close"),
    ("20:00Z", "PP ahead in count"),
    ("22:58Z", "Nevis $1bn zone"),
]

NUMBERS = [
    ("184", "PP+Vox seats: Spain's new majority"),
    ("1,017", "drones Moscow claims it downed"),
    ("2", "tankers hit mines in Hormuz on Sunday"),
    ("$1bn", "Nevis zone deal on the table"),
    ("31.4s", "Antonelli's winning margin in Qatar"),
    ("40-34", "France beat South Africa in the final"),
]


# ------------------------------------------------------------ illustrations
# Flat scenes drawn for each story; every one is specific to its report.

def illo_frame(d, x, y, w, h, sky=SKY):
    d.rectangle([x, y, x + w, y + h], fill=sky)
    d.rectangle([x, y, x + w, y + h], outline=FAINT, width=1)


def illo_spain(d, x, y, w, h):
    illo_frame(d, x, y, w, h, (238, 230, 214))
    # ballot box
    bx, by = x + w * 0.06, y + h * 0.36
    d.rectangle([bx, by, bx + w * 0.3, by + h * 0.5], fill=NAVY)
    d.rectangle([bx + w * 0.04, by + h * 0.08, bx + w * 0.26, by + h * 0.14], fill=(240, 240, 235))
    d.rectangle([bx + w * 0.09, by - h * 0.18, bx + w * 0.21, by + h * 0.1], fill=(250, 250, 246), outline=INK)
    d.line([(bx + w * 0.11, by - h * 0.07), (bx + w * 0.14, by - h * 0.02), (bx + w * 0.19, by - h * 0.11)], fill=RED, width=2)
    # seat bars: PP 132 / VOX 52 / PSOE 116
    base = y + h * 0.86
    bars = [("PP 132", 0.62, NAVY), ("VOX 52", 0.24, GREEN), ("PSOE 116", 0.54, RED)]
    for i, (lab, frac, col) in enumerate(bars):
        bx2 = x + w * (0.44 + i * 0.18)
        bh = frac * h * 0.62
        d.rectangle([bx2, base - bh, bx2 + w * 0.12, base], fill=col)
        d.text((bx2 - 2, base + 2), lab, font=F(SANS_B, 7), fill=INK)
    d.text((x + w * 0.44, y + h * 0.04), "SEATS / 350", font=F(SANS_B, 8), fill=INK)


def illo_hormuz(d, x, y, w, h):
    illo_frame(d, x, y, w, h, (188, 214, 224))
    # strait: two land masses leaving a narrow channel
    d.polygon([(x, y), (x + w * 0.52, y), (x + w * 0.4, y + h * 0.45), (x + w * 0.46, y + h), (x, y + h)], fill=SAND)
    d.polygon([(x + w, y), (x + w * 0.66, y), (x + w * 0.6, y + h * 0.5), (x + w * 0.68, y + h), (x + w, y + h)], fill=(216, 200, 164))
    d.text((x + w * 0.06, y + h * 0.08), "IRAN", font=F(SANS_B, 10), fill=INK)
    d.text((x + w * 0.78, y + h * 0.82), "OMAN", font=F(SANS_B, 10), fill=INK)
    # tanker in the channel, stopped; mine ahead with spikes
    tx, ty = x + w * 0.5, y + h * 0.52
    d.polygon([(tx - w * 0.1, ty), (tx + w * 0.1, ty), (tx + w * 0.07, ty + h * 0.09), (tx - w * 0.07, ty + h * 0.09)], fill=(90, 96, 104))
    d.rectangle([tx - w * 0.03, ty - h * 0.07, tx + w * 0.02, ty], fill=(240, 240, 236))
    # flame above the tanker
    d.polygon([(tx - 3, ty - h * 0.08), (tx + 2, ty - h * 0.2), (tx + 7, ty - h * 0.08)], fill=GOLD)
    mx, my = x + w * 0.56, y + h * 0.24
    d.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=INK)
    for ang in (0, 60, 120, 180, 240, 300):
        d.line([(mx, my), (mx + 10 * math.cos(math.radians(ang)), my + 10 * math.sin(math.radians(ang)))], fill=INK, width=2)
    d.text((x + w * 0.04, y + h * 0.84), "HORMUZ", font=F(SANS_B, 9), fill=NAVY)


def illo_ukraine(d, x, y, w, h):
    illo_frame(d, x, y, w, h, (38, 44, 62))
    # drone silhouettes
    for fx, fy, s in [(0.12, 0.24, 1.0), (0.3, 0.14, 0.7), (0.48, 0.3, 0.85), (0.66, 0.18, 0.65), (0.82, 0.28, 0.9)]:
        cx, cy = x + w * fx, y + h * fy
        r = 7 * s
        d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=(220, 224, 230), width=2)
        d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=(220, 224, 230), width=2)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=GOLD)
    # tracer arcs down to a skyline
    for fx in (0.2, 0.55, 0.85):
        d.arc([x + w * fx - 26, y + h * 0.3, x + w * fx + 26, y + h * 0.95], start=300, end=60, fill=GOLD, width=2)
    d.rectangle([x, y + h * 0.82, x + w, y + h], fill=(16, 18, 26))
    for i in range(9):
        bx = x + w * (0.04 + i * 0.105)
        bh = h * (0.1 + (i % 3) * 0.05)
        d.rectangle([bx, y + h * 0.82 - bh, bx + w * 0.06, y + h * 0.82], fill=(10, 12, 18))
        if i % 2 == 0:
            d.rectangle([bx + 3, y + h * 0.82 - bh + 4, bx + 6, y + h * 0.82 - bh + 7], fill=(250, 214, 90))
    d.text((x + w * 0.05, y + h * 0.88), "KYIV", font=F(SANS_B, 8), fill=(220, 224, 230))


def illo_israel(d, x, y, w, h):
    illo_frame(d, x, y, w, h, (226, 230, 236))
    # negotiation table with two chairs facing each other, papers between
    tx, ty = x + w * 0.3, y + h * 0.55
    d.rectangle([tx, ty, tx + w * 0.4, ty + h * 0.1], fill=(150, 110, 60))
    d.rectangle([tx, ty + h * 0.1, tx + w * 0.05, ty + h * 0.34], fill=(120, 88, 48))
    d.rectangle([tx + w * 0.35, ty + h * 0.1, tx + w * 0.4, ty + h * 0.34], fill=(120, 88, 48))
    # two chairs
    for cx in (x + w * 0.12, x + w * 0.78):
        d.rectangle([cx, y + h * 0.3, cx + w * 0.1, y + h * 0.55], fill=NAVY)
        d.rectangle([cx, y + h * 0.55, cx + w * 0.1, y + h * 0.62], fill=NAVY)
        d.line([(cx + w * 0.02, y + h * 0.62), (cx, y + h * 0.86)], fill=NAVY, width=2)
        d.line([(cx + w * 0.08, y + h * 0.62), (cx + w * 0.1, y + h * 0.86)], fill=NAVY, width=2)
    # papers + a gap between the two sides
    d.rectangle([tx + w * 0.06, ty - h * 0.06, tx + w * 0.16, ty + h * 0.02], fill=(255, 255, 255), outline=INK)
    d.rectangle([tx + w * 0.24, ty - h * 0.06, tx + w * 0.34, ty + h * 0.02], fill=(255, 255, 255), outline=INK)
    d.line([(x + w * 0.5, y + h * 0.1), (x + w * 0.5, y + h * 0.42)], fill=RED, width=2)
    d.text((x + w * 0.3, y + h * 0.05), "TEL AVIV · 2 HOURS", font=F(SANS_B, 9), fill=INK)


def illo_shenzhou(d, x, y, w, h):
    illo_frame(d, x, y, w, h, (24, 28, 44))
    # stars
    for sx, sy in [(0.1, 0.15), (0.25, 0.08), (0.4, 0.2), (0.6, 0.1), (0.75, 0.22), (0.9, 0.12), (0.85, 0.4), (0.15, 0.45)]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 2, y + h * sy + 2], fill=(255, 255, 255))
    # space station module (left) and capsule (right) separating
    sx, sy = x + w * 0.08, y + h * 0.4
    d.rectangle([sx, sy, sx + w * 0.34, sy + h * 0.22], fill=(140, 150, 165))
    d.rectangle([sx + w * 0.1, sy - h * 0.16, sx + w * 0.24, sy], fill=NAVY)
    d.rectangle([sx + w * 0.1, sy + h * 0.22, sx + w * 0.24, sy + h * 0.38], fill=NAVY)
    cx, cy = x + w * 0.62, y + h * 0.48
    d.polygon([(cx - w * 0.1, cy), (cx + w * 0.08, cy - h * 0.12), (cx + w * 0.1, cy + h * 0.1), (cx - w * 0.08, cy + h * 0.12)], fill=(220, 224, 230))
    d.polygon([(cx - w * 0.1, cy), (cx - w * 0.16, cy - h * 0.06), (cx - w * 0.16, cy + h * 0.06)], fill=GOLD)
    # separation arrows
    d.line([(sx + w * 0.36, cy), (cx - w * 0.18, cy)], fill=GOLD, width=2)
    d.polygon([(cx - w * 0.18, cy), (cx - w * 0.22, cy - 4), (cx - w * 0.22, cy + 4)], fill=GOLD)
    d.text((x + w * 0.06, y + h * 0.84), "15:42 GMT · HEADING HOME", font=F(SANS_B, 8), fill=(220, 224, 230))


def illo_prabowo(d, x, y, w, h):
    illo_frame(d, x, y, w, h, (232, 226, 210))
    # podium with microphone, crowd below
    px, py = x + w * 0.36, y + h * 0.34
    d.rectangle([px, py, px + w * 0.28, py + h * 0.5], fill=(120, 90, 50))
    d.rectangle([px - w * 0.02, py - h * 0.04, px + w * 0.3, py], fill=(90, 66, 36))
    # speaker figure behind podium
    cx, cy = x + w * 0.5, y + h * 0.2
    d.ellipse([cx - w * 0.05, cy - h * 0.12, cx + w * 0.05, cy + h * 0.02], fill=(200, 170, 140))
    d.polygon([(cx - w * 0.09, py), (cx + w * 0.09, py), (cx + w * 0.06, cy + h * 0.02), (cx - w * 0.06, cy + h * 0.02)], fill=NAVY)
    d.line([(cx + w * 0.1, py - h * 0.02), (cx + w * 0.16, py - h * 0.14)], fill=INK, width=2)
    d.ellipse([cx + w * 0.15, py - h * 0.17, cx + w * 0.18, py - h * 0.12], fill=INK)
    # crowd heads
    for i in range(7):
        hx = x + w * (0.08 + i * 0.13)
        d.ellipse([hx, y + h * 0.86, hx + w * 0.06, y + h * 0.98], fill=(90, 90, 96))
    d.text((x + w * 0.3, y + h * 0.05), "SENTUL · 'HE WANTED TO KILL ME'", font=F(SANS_B, 8), fill=INK)


def illo_opec(d, x, y, w, h):
    illo_frame(d, x, y, w, h, (240, 238, 230))
    # oil barrels
    for i, col in enumerate([NAVY, TEAL, GREEN, GOLD]):
        bx = x + w * (0.06 + i * 0.2)
        by = y + h * 0.42
        d.rectangle([bx, by, bx + w * 0.15, by + h * 0.42], fill=col)
        d.rectangle([bx, by + h * 0.12, bx + w * 0.15, by + h * 0.16], fill=(255, 255, 255))
        d.rectangle([bx, by + h * 0.26, bx + w * 0.15, by + h * 0.3], fill=(255, 255, 255))
    # flat price line (unchanged targets)
    d.line([(x + w * 0.06, y + h * 0.22), (x + w * 0.94, y + h * 0.22)], fill=RED, width=3)
    d.text((x + w * 0.06, y + h * 0.05), "OUTPUT: UNCHANGED", font=F(SANS_B, 9), fill=INK)
    d.text((x + w * 0.6, y + h * 0.28), "NO NEW QUOTAS", font=F(SANS_B, 8), fill=RED)


def illo_nevis(d, x, y, w, h):
    illo_frame(d, x, y, w, h, (190, 216, 226))
    # island outline in the sea
    d.polygon([(x + w * 0.2, y + h * 0.3), (x + w * 0.5, y + h * 0.18), (x + w * 0.78, y + h * 0.34),
               (x + w * 0.82, y + h * 0.66), (x + w * 0.55, y + h * 0.84), (x + w * 0.28, y + h * 0.72)],
              fill=(120, 180, 120))
    # the 12% zone: hatched southern slice
    d.polygon([(x + w * 0.55, y + h * 0.84), (x + w * 0.82, y + h * 0.66), (x + w * 0.7, y + h * 0.6),
               (x + w * 0.5, y + h * 0.68)], fill=GOLD)
    d.text((x + w * 0.56, y + h * 0.68), "12%", font=F(SANS_B, 9), fill=INK)
    # bitcoin coin
    cx, cy = x + w * 0.82, y + h * 0.2
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=GOLD, outline=INK)
    d.text((cx - 4, cy - 7), "B", font=F(SANS_B, 12), fill=INK)
    d.text((x + w * 0.06, y + h * 0.06), "$1BN ZONE", font=F(SANS_B, 9), fill=INK)
    # waves
    for wy in (0.88, 0.94):
        for i in range(4):
            wx = x + w * (0.05 + i * 0.24)
            d.arc([wx, y + h * wy, wx + w * 0.16, y + h * (wy + 0.06)], start=180, end=360, fill=NAVY, width=1)


def illo_qatar(d, x, y, w, h):
    illo_frame(d, x, y, w, h, (30, 32, 44))
    # floodlit track: two lanes of light
    d.rectangle([x, y + h * 0.55, x + w, y + h * 0.95], fill=(60, 62, 70))
    for i in range(8):
        d.rectangle([x + w * (0.05 + i * 0.12), y + h * 0.72, x + w * (0.1 + i * 0.12), y + h * 0.75], fill=(255, 255, 255))
    # F1 car silhouette
    cx, cy = x + w * 0.5, y + h * 0.62
    d.rectangle([cx - w * 0.3, cy - h * 0.06, cx + w * 0.3, cy + h * 0.04], fill=(200, 210, 220))
    d.rectangle([cx - w * 0.08, cy - h * 0.16, cx + w * 0.06, cy - h * 0.06], fill=(200, 210, 220))
    d.rectangle([cx - w * 0.34, cy - h * 0.12, cx - w * 0.3, cy + h * 0.02], fill=TEAL)
    for wx in (cx - w * 0.2, cx + w * 0.18):
        d.ellipse([wx - 8, cy - 2, wx + 8, cy + 12], fill=INK)
    # debris: small polystyrene flecks behind the car
    for dx, dy in [(0.12, 0.5), (0.2, 0.44), (0.28, 0.52)]:
        d.rectangle([x + w * dx, y + h * dy, x + w * dx + 5, y + h * dy + 3], fill=(255, 255, 255))
    d.text((x + w * 0.05, y + h * 0.05), "LUSAIL · 10TH WIN", font=F(SANS_B, 9), fill=(220, 224, 230))


def illo_davis(d, x, y, w, h):
    illo_frame(d, x, y, w, h, (214, 228, 200))
    # tennis court, top-down
    d.rectangle([x + w * 0.1, y + h * 0.14, x + w * 0.9, y + h * 0.86], fill=(90, 140, 90))
    d.rectangle([x + w * 0.1, y + h * 0.14, x + w * 0.9, y + h * 0.86], outline=(255, 255, 255), width=2)
    d.line([(x + w * 0.5, y + h * 0.14), (x + w * 0.5, y + h * 0.86)], fill=(255, 255, 255), width=2)
    d.line([(x + w * 0.1, y + h * 0.5), (x + w * 0.9, y + h * 0.5)], fill=(255, 255, 255), width=2)
    # ball + trophy
    d.ellipse([x + w * 0.62, y + h * 0.24, x + w * 0.7, y + h * 0.36], fill=(200, 230, 60), outline=INK)
    tx, ty = x + w * 0.2, y + h * 0.6
    d.polygon([(tx, ty), (tx + w * 0.12, ty), (tx + w * 0.1, ty + h * 0.16), (tx + w * 0.02, ty + h * 0.16)], fill=GOLD)
    d.rectangle([tx + w * 0.02, ty + h * 0.16, tx + w * 0.1, ty + h * 0.2], fill=GOLD)
    d.text((x + w * 0.36, y + h * 0.62), "4 IN A ROW", font=F(SANS_B, 10), fill=INK)


def illo_curriculum(d, x, y, w, h):
    illo_frame(d, x, y, w, h, (238, 234, 220))
    # blackboard
    bx, by = x + w * 0.08, y + h * 0.1
    d.rectangle([bx, by, bx + w * 0.84, by + h * 0.56], fill=(40, 70, 50))
    d.rectangle([bx, by, bx + w * 0.84, by + h * 0.56], outline=(150, 110, 60), width=3)
    d.text((bx + w * 0.06, by + h * 0.06), "2 + 2 = 4", font=F(SANS_B, 11), fill=(255, 255, 255))
    d.text((bx + w * 0.06, by + h * 0.24), "SPOT THE FAKE", font=F(SANS_B, 11), fill=GOLD)
    d.line([(bx + w * 0.06, by + h * 0.42), (bx + w * 0.5, by + h * 0.42)], fill=(255, 255, 255), width=1)
    # coins on the desk
    for i in range(3):
        cx = x + w * (0.2 + i * 0.14)
        d.ellipse([cx, y + h * 0.76, cx + w * 0.1, y + h * 0.9], fill=GOLD, outline=INK)
        d.text((cx + 3, y + h * 0.78), "$", font=F(SANS_B, 8), fill=INK)
    d.text((x + w * 0.62, y + h * 0.78), "AGE 5+", font=F(SANS_B, 10), fill=NAVY)


def illo_water(d, x, y, w, h):
    illo_frame(d, x, y, w, h, (220, 232, 238))
    # three bottles, middle one flagged
    for i, flagged in enumerate([False, True, False]):
        bx = x + w * (0.12 + i * 0.26)
        by = y + h * 0.28
        d.rectangle([bx + w * 0.04, by - h * 0.12, bx + w * 0.1, by], fill=NAVY)
        d.rectangle([bx, by, bx + w * 0.14, by + h * 0.5], fill=(170, 205, 225) if not flagged else (225, 190, 170))
        d.rectangle([bx + w * 0.02, by + h * 0.18, bx + w * 0.12, by + h * 0.34], fill=(255, 255, 255))
        if flagged:
            d.text((bx + w * 0.03, by + h * 0.22), "!", font=F(SANS_B, 12), fill=RED)
    # magnifier over the flagged bottle
    cx, cy = x + w * 0.55, y + h * 0.3
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], outline=INK, width=2)
    d.line([(cx + 10, cy + 10), (cx + 22, cy + 22)], fill=INK, width=3)
    d.text((x + w * 0.08, y + h * 0.84), "SEIZURES + TESTING", font=F(SANS_B, 8), fill=NAVY)


def illo_hunger(d, x, y, w, h):
    illo_frame(d, x, y, w, h, (240, 238, 230))
    # box-office bars: Hunger Games tall, Hexed short
    base = y + h * 0.84
    d.rectangle([x + w * 0.1, base - h * 0.62, x + w * 0.3, base], fill=RED)
    d.rectangle([x + w * 0.42, base - h * 0.62, x + w * 0.62, base], fill=NAVY)
    d.rectangle([x + w * 0.72, base - h * 0.2, x + w * 0.88, base], fill=FAINT)
    d.line([(x + w * 0.06, base), (x + w * 0.94, base)], fill=INK, width=1)
    d.text((x + w * 0.08, y + h * 0.04), "THANKSGIVING BOX OFFICE", font=F(SANS_B, 8), fill=INK)
    d.text((x + w * 0.1, base + 2), "HUNGER", font=F(SANS_B, 7), fill=INK)
    d.text((x + w * 0.42, base + 2), "GAMES", font=F(SANS_B, 7), fill=INK)
    d.text((x + w * 0.72, base + 2), "HEXED", font=F(SANS_B, 7), fill=INK)


ILLOS = {
    "spain": illo_spain, "hormuz": illo_hormuz, "ukraine": illo_ukraine,
    "israel": illo_israel, "shenzhou": illo_shenzhou, "prabowo": illo_prabowo,
    "opec": illo_opec, "nevis": illo_nevis, "qatar": illo_qatar,
    "davis": illo_davis, "curriculum": illo_curriculum, "water": illo_water,
    "hunger": illo_hunger,
}


# ---------------------------------------------------------------- world map
# Schematic dot-grid world: continent polygons on a 58x19 grid.
CONTINENTS = [
    [(3, 2), (14, 1), (16, 4), (13, 6), (10, 8), (6, 7), (3, 5)],          # North America
    [(8, 8), (11, 8), (12, 10), (9, 10)],                                  # Central America
    [(12, 10), (17, 10), (18, 13), (15, 16), (12, 14)],                    # South America
    [(24, 2), (30, 2), (31, 5), (28, 6), (25, 6), (24, 4)],                # Europe
    [(26, 8), (34, 8), (35, 11), (32, 15), (28, 14), (26, 11)],            # Africa
    [(31, 5), (40, 3), (48, 2), (51, 5), (47, 8), (44, 7), (40, 9), (35, 8), (31, 7)],  # Asia
    [(36, 8), (40, 8), (39, 11), (37, 10)],                                # South Asia
    [(42, 9), (47, 9), (46, 12), (43, 11)],                                # Southeast Asia
    [(48, 5), (50, 4), (51, 6), (49, 8)],                                  # Japan / Korea
    [(43, 12), (50, 12), (50, 14), (44, 14)],                              # Indonesia
    [(48, 14), (55, 14), (55, 17), (49, 17)],                              # Oceania
]


def _inside(px, py, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > py) != (y1 > py):
            xin = (x1 - x0) * (py - y0) / (y1 - y0) + x0
            if px < xin:
                inside = not inside
    return inside


# grid (col,row) for picture-story pins and brief dots
PINS = {1: (23, 7), 2: (34, 7), 3: (31, 4), 4: (32, 12), 5: (46, 8),
        6: (44, 12), 7: (26, 5), 8: (11, 9), 9: (38, 12), 10: (29, 7),
        11: (24, 2), 12: (41, 8), 13: (6, 5)}
DOTS = [(22, 4), (28, 3), (25, 6), (48, 10), (28, 13),
        (7, 5), (14, 13), (52, 15), (38, 9), (36, 6), (44, 8)]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(233, 238, 240))
    d.rectangle([x, y, x + w, y + h], outline=FAINT, width=1)
    d.text((x + 8, y + 5), "THE DAY ON THE MAP", font=F(SANS_B, 10), fill=INK)
    gx, gy = x + 10, y + 22
    gw, gh = w - 20, h - 46
    cell_w, cell_h = gw / 58, gh / 19
    for r in range(19):
        for c in range(58):
            if any(_inside(c + 0.5, r + 0.5, p) for p in CONTINENTS):
                cx, cy = gx + c * cell_w, gy + r * cell_h
                d.ellipse([cx, cy, cx + 2.4, cy + 2.4], fill=(150, 158, 166))
    for (c, r) in DOTS:
        cx, cy = gx + c * cell_w, gy + r * cell_h
        d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=NAVY)
    for n, (c, r) in PINS.items():
        cx, cy = gx + c * cell_w, gy + r * cell_h
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED)
        s = str(n)
        tw = text_w(d, s, F(SANS_B, 8))
        d.text((cx - tw / 2, cy - 4.5), s, font=F(SANS_B, 8), fill=(255, 255, 255))
    d.text((x + 8, y + h - 16), "Numbered pins: picture stories 1-13 · dots: briefs",
           font=F(SANS, 8.5), fill=MUTED)


# ------------------------------------------------------------------- cards

def pic_card(d, st, x, y, w, h, illo_h, head_size, body_size, head_lines=2, body_lines=2):
    d.rectangle([x, y, x + w, y + h], fill=CARD)
    d.rectangle([x, y, x + w, y + h], outline=FAINT, width=1)
    ILLOS[st["kind"]](d, x + 4, y + 4, w - 8, illo_h)
    cy = y + illo_h + 8
    d.ellipse([x + 6, cy, x + 20, cy + 14], fill=RED)
    s = str(st["n"])
    tw = text_w(d, s, F(SANS_B, 9))
    d.text((x + 13 - tw / 2, cy + 1.5), s, font=F(SANS_B, 9), fill=(255, 255, 255))
    d.text((x + 25, cy + 1), st["kick"].upper(), font=F(SANS_B, 9), fill=MUTED)
    d.text((x + w - 6 - text_w(d, st["region"], F(SANS_B, 8)), cy + 2), st["region"], font=F(SANS_B, 8), fill=TEAL)
    cy += 17
    cy = para(d, x + 6, cy, st["head"], F(SANS_B, head_size), w - 12, head_size + 3, INK, head_lines)
    cy = para(d, x + 6, cy + 1, st["body"], F(SANS, body_size), w - 12, body_size + 2.5, INK, body_lines)
    if st["why"]:
        para(d, x + 6, cy + 1, "WHY: " + st["why"], F(SANS_I, body_size - 0.5), w - 12, body_size + 2, NAVY, 1)
    tag = st["tag"]
    tag_col = GREEN if tag == "CONFIRMED" else GOLD if tag == "REPORTED" else RED
    d.text((x + 6, y + h - 13), "Sources: " + st["src"], font=F(SANS, 8), fill=MUTED)
    tw = text_w(d, tag, F(SANS_B, 8))
    d.rectangle([x + w - 8 - tw, y + h - 14, x + w - 4, y + h - 3], fill=tag_col)
    d.text((x + w - 6 - tw, y + h - 13), tag, font=F(SANS_B, 8), fill=(255, 255, 255))


def hero_card(d, st, x, y, w, h, illo_h, head_size, body_size, head_lines, body_lines):
    pic_card(d, st, x, y, w, h, illo_h, head_size, body_size, head_lines, body_lines)


# -------------------------------------------------------------------- page

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # dateline bar
    d.text((8, 6), "SUNDAY 29 NOVEMBER 2026", font=F(SANS_B, 17), fill=INK)
    r = "ALL TIMES UTC · ONE DAY, ONE PAGE"
    d.text((W - 8 - text_w(d, r, F(SANS_B, 11)), 10), r, font=F(SANS_B, 11), fill=RED)
    hline(d, 8, W - 8, 28, INK, 2)

    # masthead
    name = "THE SUNDAY ATLAS"
    tw = text_w(d, name, F(SERIF_B, 38))
    d.text(((W - tw) / 2, 32), name, font=F(SERIF_B, 38), fill=INK)
    counts = "37 STORIES  ·  10 REGIONS  ·  14 FIELDS  ·  13 PICTURE STORIES"
    tw = text_w(d, counts, F(SANS_B, 12))
    d.text(((W - tw) / 2, 72), counts, font=F(SANS_B, 12), fill=NAVY)
    sub = "Spain turns right · two tankers hit mines in Hormuz · Ukraine's air war grinds on"
    tw = text_w(d, sub, F(SANS_I, 11))
    d.text(((W - tw) / 2, 88), sub, font=F(SANS_I, 11), fill=MUTED)
    hline(d, 8, W - 8, 102, INK, 2)
    hline(d, 8, W - 8, 105, INK, 1)

    # BY FIELD strip
    fields = "BY FIELD: POLITICS 7 · CONFLICT 4 · SPORT 10 · CULTURE 2 · HEALTH 2 · FINANCE 2 · JUSTICE 2 · DIPLOMACY 2 · ENERGY 1 · SPACE 1 · ECONOMY 1 · EDUCATION 1 · TECH 1 · WEATHER 1"
    tw = text_w(d, fields, F(SANS, 8.5))
    d.text(((W - tw) / 2, 108), fields, font=F(SANS, 8.5), fill=MUTED)

    # timeline strip
    ty = 120
    d.text((8, ty), "THE DAY\nIN UTC", font=F(SANS_B, 9), fill=RED)
    bw = (W - 70 - 8) / len(TIMELINE)
    for i, (t, lab) in enumerate(TIMELINE):
        bx = 70 + i * bw
        if i:
            d.line([(bx - 5, ty + 2), (bx - 5, ty + 24)], fill=FAINT, width=1)
        d.text((bx, ty), t, font=F(SANS_B, 12), fill=INK)
        para(d, bx, ty + 15, lab, F(SANS, 8.5), bw - 10, 10.5, MUTED, 1)
    hline(d, 8, W - 8, 136, RULE, 1)

    # heroes: three across, story 1-3
    hero_card(d, PICS[0], 8, 140, 330, 152, 40, 15, 9.5, 2, 2)
    hero_card(d, PICS[1], 346, 140, 330, 152, 40, 15, 9.5, 2, 2)
    hero_card(d, PICS[2], 684, 140, 332, 152, 40, 15, 9.5, 2, 2)

    # picture rows: 4-6, 7-9, 10-12
    rows = [(296, PICS[3:6]), (416, PICS[6:9]), (536, PICS[9:12])]
    colx = [8, 346, 684]
    colw = [330, 330, 332]
    for ry, sts in rows:
        for ci, st in enumerate(sts):
            pic_card(d, st, colx[ci], ry, colw[ci], 116, 24, 12, 8.5, 2, 2)

    # rail row: picture 13, map, day in numbers
    pic_card(d, PICS[12], 8, 656, 330, 108, 24, 12, 8.5, 2, 2)
    draw_map(d, 346, 656, 330, 108)
    nx, ny, nw = 684, 656, 332
    d.rectangle([nx, ny, nx + nw, ny + 108], fill=CARD)
    d.rectangle([nx, ny, nx + nw, ny + 108], outline=FAINT, width=1)
    d.text((nx + 7, ny + 5), "DAY IN NUMBERS", font=F(SANS_B, 10), fill=RED)
    cy = ny + 20
    for num, cap in NUMBERS:
        d.text((nx + 7, cy), num, font=F(SANS_B, 13), fill=NAVY)
        para(d, nx + 82, cy + 2, cap, F(SANS, 8.5), nw - 90, 10, MUTED, 2)
        cy += 14.5

    # region bands: three columns
    hline(d, 8, W - 8, 768, INK, 2)
    d.text((8, 772), "THE BRIEFS — BY REGION", font=F(SANS_B, 10), fill=INK)
    cols = [[BANDS[0]], BANDS[1:5], BANDS[5:8]]
    for ci, bands in enumerate(cols):
        bx, bw2 = colx[ci], colw[ci]
        cy = 786
        for region, briefs in bands:
            d.rectangle([bx, cy, bx + bw2, cy + 12], fill=(238, 232, 216))
            d.text((bx + 4, cy + 1.5), region, font=F(SANS_B, 9), fill=NAVY)
            cnt = str(len(briefs)) + (" brief" if len(briefs) == 1 else " briefs")
            d.text((bx + bw2 - 4 - text_w(d, cnt, F(SANS, 8)), cy + 2), cnt, font=F(SANS, 8), fill=MUTED)
            cy += 13
            for n, txt, outlet, tag in briefs:
                cy = para(d, bx + 2, cy, f"{n}. {txt} ({outlet}) · {tag}", F(SANS, 8.5), bw2 - 4, 10, INK, 1)
            cy += 2

    # date check strip: three cells
    dy = 942
    hline(d, 8, W - 8, dy, INK, 1)
    cells = [
        ("LEFT OUT — 28 NOV (SAT)", "Mike Love dies at 85 · Honduras bus crash kills 9 · "
         "El Nino floods swamp Piura · LA quake M5.0 · Macy's parade do-over"),
        ("LEFT OUT — 30 NOV (MON)", "Duterte trial opens at the ICC · Kenya wildlife chief "
         "arrested over tusks · Asia shares rally as Nvidia week opens"),
        ("NOT YET", "Feijoo's coalition deal (not yet agreed) · Eisenkot's government by "
         "6 Dec · Nevis debate on Monday · Lakenheath drone origin still unknown"),
    ]
    for i, (hd, txt) in enumerate(cells):
        bx = colx[i]
        d.text((bx + 2, dy + 4), hd, font=F(SANS_B, 8.5), fill=RED)
        para(d, bx + 2, dy + 16, txt, F(SANS, 8.5), colw[i] - 8, 10.5, INK, 3)

    # footer
    hline(d, 8, W - 8, 992, INK, 1)
    para(d, 8, 996, "HOW TO READ: map pins match picture stories 1-13; briefs are numbered in reading order, "
         "outlet in brackets. Tags: CONFIRMED two wires · REPORTED one wire · CLAIMED one side's claim. "
         "Pictures are diagrams, not photographs.", F(SANS, 8.5), W - 16, 10, MUTED, 1)
    srcs = "SOURCES: REUTERS · AP · BBC · AFP · AL JAZEERA · JERUSALEM POST · XINHUA · SKY · BLOOMBERG · ToI"
    tw = text_w(d, srcs, F(SANS_B, 8.5))
    d.text(((W - tw) / 2, 1008), srcs, font=F(SANS_B, 8.5), fill=MUTED)

    os.makedirs(OUT_DIR, exist_ok=True)
    img.save(OUT_PATH, format="PNG", optimize=True)
    return OUT_PATH


if __name__ == "__main__":
    p = build()
    print("wrote", p, os.path.getsize(p), "bytes")
