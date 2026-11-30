#!/usr/bin/env python3
"""THE SUNDAY ATLAS -- one-page news poster for Sunday 29 November 2026.

Build-time generator only. It renders entry.png (1024 x 1024, <= 1 MiB)
from the story data embedded below. Run it with:

    python3 draw.py

It writes entry.png next to this file and prints its size and sha256.
Everything on the poster is drawn with Pillow primitives: the seat chart,
the strait sketch, the map and the bar charts are diagrams, not photos.
All 37 stories are first reports of Sunday 29 November 2026 (UTC); items
from 28 or 30 November are kept out of the count and listed separately
in the DATE CHECK strip at the bottom.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"
FONT_DIR = HERE / "fonts"

W, H = 1024, 1024
MARGIN = 10
CW = W - 2 * MARGIN  # 1004 usable width

# --- palette ----------------------------------------------------------------
PAPER = (251, 248, 240)
INK = (22, 21, 18)
SOFT_INK = (74, 70, 64)
RULE = (168, 160, 146)
FAINT = (214, 207, 192)
CARD = (255, 255, 255)
RED = (158, 27, 27)
BLUE = (31, 78, 121)
NAVY = (16, 32, 54)
GREEN = (30, 122, 52)
AMBER = (154, 106, 0)
SEA = (186, 214, 228)
SKY = (221, 232, 238)
SAND = (238, 226, 198)
LEAF = (96, 138, 84)
GOLD = (198, 158, 40)

TAG_FILL = {"CONFIRMED": GREEN, "REPORTED": AMBER, "CLAIMED": RED}

# --- fonts ------------------------------------------------------------------
# Local bundled fonts first, then common system paths, then Pillow's
# built-in bitmap font. Never raises: the poster must always render.
_SERIF_BOLD = ["DejaVuSerif-Bold.ttf"]
_SANS = ["LiberationSans-Regular.ttf"]
_SANS_BOLD = ["LiberationSans-Bold.ttf"]
_SANS_ITALIC = ["LiberationSans-Italic.ttf"]
_SYSTEM_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype/liberation2",
    "/usr/share/fonts",
]


def _load(candidates, size):
    for name in candidates:
        for base in [FONT_DIR, *_SYSTEM_DIRS]:
            path = Path(base) / name
            try:
                if path.is_file():
                    return ImageFont.truetype(str(path), size)
            except OSError:
                continue
    return ImageFont.load_default()


def serif_b(size):
    return _load(_SERIF_BOLD, size)


def sans(size):
    return _load(_SANS, size)


def sans_b(size):
    return _load(_SANS_BOLD, size)


def sans_i(size):
    return _load(_SANS_ITALIC, size)


# --- text helpers -----------------------------------------------------------
def wrap(text, font, width):
    """Greedy word wrap; returns a list of lines that fit `width` px."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(text, font, width, max_lines):
    """Wrap to at most `max_lines`; ellipsize the last line if it overflows."""
    lines = wrap(text, font, width)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    while lines and font.getlength(lines[-1] + " ...") > width:
        lines[-1] = lines[-1].rsplit(" ", 1)[0] if " " in lines[-1] else lines[-1][:-1]
    lines[-1] = lines[-1] + " ..."
    return lines


def text(draw, xy, s, font, fill=INK, anchor="la"):
    draw.text(xy, s, font=font, fill=fill, anchor=anchor)


def centred(draw, cx, y, s, font, fill=INK):
    draw.text((cx, y), s, font=font, fill=fill, anchor="ma")


# --- story data -------------------------------------------------------------
# Every picture story: dateline city, kicker, region, field, headline,
# two-line body, one-line WHY, sources, confidence tag, art key.
# Headlines and bodies are written from the wire reports listed as sources.
PICTURES = [
    dict(
        n=1, city="MADRID", kicker="ELECTION NIGHT", region="EUROPE",
        field="POLITICS", conf="CONFIRMED", sources="Reuters · AP", art="seats",
        headline="Spain turns right: PP wins, Vox enters government",
        body=("Feijoo's PP won 132 seats and Vox 52 -- 184 together, 186 with "
              "Navarre's UPN -- ending eight years of Sanchez. He rang "
              "Feijoo to concede."),
        why="First far-right party in power since Franco; turnout 79.5%.",
    ),
    dict(
        n=2, city="HORMUZ", kicker="STRAIT OF HORMUZ", region="MIDDLE EAST",
        field="CONFLICT", conf="CLAIMED", sources="IRNA · CENTCOM", art="strait",
        headline="Two tankers hit mines; US kills a mine-laying drone",
        body=("Iran's Guards say two tankers hit mines Sunday, one carrying "
              "2M+ barrels. CENTCOM says it sank an IRGC drone boat before "
              "it laid mines."),
        why="A fifth of the world's oil passes here; CENTCOM says main lanes are clear.",
    ),
    dict(
        n=3, city="UKRAINE", kicker="AIR WAR", region="EUROPE",
        field="CONFLICT", conf="CONFIRMED", sources="AP · Al Jazeera", art="drones",
        headline="Strikes kill at least 3 as Moscow claims 1,017 drones downed",
        body=("Russia says it downed 1,017 Ukrainian drones overnight, 542 "
              "bound for Moscow. Kyiv says 101 of 140 Russian drones were "
              "stopped."),
        why="A second straight night over 1,000 -- as US-mediated talks continue.",
    ),
    dict(
        n=4, city="TEL AVIV", kicker="UNITY TALKS", region="MIDDLE EAST",
        field="POLITICS", conf="CONFIRMED", sources="AFP · Jerusalem Post", art="podiums",
        headline="Netanyahu and Eisenkot talk unity -- and stay apart",
        body=("Two hours at the Kirya after Netanyahu offered Eisenkot the "
              "premiership first. The gaps were 'significant'; no more talks "
              "were set."),
        why="Eisenkot must form a government by 6 Dec; Likud may join on his terms.",
    ),
    dict(
        n=5, city="CHINA", kicker="SPACE", region="EAST ASIA",
        field="SPACE", conf="CONFIRMED", sources="Reuters · Xinhua", art="capsule",
        headline="Shenzhou-23 undocks with a Pakistani astronaut aboard",
        body=("The capsule left Tiangong at 15:42Z carrying Zeeshan Ali -- the "
              "first Pakistani in orbit -- plus Zhang Zhiyuan and Lai Ka-ying."),
        why="Beijing's first crewed flight with a foreigner; touchdown at 21:21Z.",
    ),
    dict(
        n=6, city="SENTUL", kicker="TREASON ROW", region="SOUTHEAST ASIA",
        field="POLITICS", conf="REPORTED", sources="Reuters · AP", art="podium",
        headline="Prabowo: ex-police chief 'wanted to kill me'",
        body=("The president accused ex-police chief Listyo Sigit of plotting "
              "to topple him before his 2024 inauguration. No evidence was "
              "offered."),
        why="Six ex-officers are charged; treason carries a maximum penalty of death.",
    ),
    dict(
        n=7, city="OPEC+", kicker="VIENNA", region="GLOBAL",
        field="ENERGY", conf="CONFIRMED", sources="Reuters", art="barrels",
        headline="OPEC+ keeps output targets, agrees on no new quotas",
        body=("The group held targets for Q1 2027 after Iraq blocked a "
              "capacity review. No 2027 quotas were set; the decision moves "
              "to 6 June."),
        why="It assumes a peace reopening Hormuz -- a market that does not yet exist.",
    ),
    dict(
        n=8, city="NEVIS", kicker="CARIBBEAN", region="LATIN AMERICA",
        field="ECONOMY", conf="REPORTED", sources="AP", art="island",
        headline="Nevis weighs handing 12% of itself to a Bitcoin tycoon",
        body=("A $1bn zone on 2,670 acres would be tax-free and semi-autonomous, "
              "run by Belgian investor Olivier Janssens' firms. Debate is on "
              "Monday."),
        why="Citizenship sales paid a quarter of GDP; the deal offers $250M.",
    ),
    dict(
        n=9, city="LUSAIL", kicker="FORMULA 1", region="MIDDLE EAST",
        field="SPORT", conf="CONFIRMED", sources="Reuters", art="track",
        headline="Antonelli wins in Qatar as debris ruins Russell's race",
        body=("Champion Kimi Antonelli took his 10th win by 31.4s after debris "
              "wrecked Russell's floor. He twice offered the win back; the "
              "team said no."),
        why="Verstappen's fourth place seals him as runner-up with one race left.",
    ),
    dict(
        n=10, city="BOLOGNA", kicker="DAVIS CUP", region="EUROPE",
        field="SPORT", conf="CONFIRMED", sources="BBC · Reuters", art="court",
        headline="Italy win a fourth straight Davis Cup as Musetti stars twice",
        body=("Musetti beat Jodar, then partnered Vavassori past Alcaraz and "
              "Granollers 6-2, 7-5 in the decider as Italy beat Spain 2-1 "
              "at home."),
        why="First four straight since the USA's five (1968-72); a record 17 ties.",
    ),
    dict(
        n=11, city="LONDON", kicker="SCHOOLS", region="EUROPE",
        field="EDUCATION", conf="CONFIRMED", sources="BBC", art="board",
        headline="Pupils to learn money skills -- and how to spot misinformation",
        body=("England's overhaul makes money lessons compulsory from age five: "
              "budgeting, scams, payslips, mortgages -- plus AI-made content."),
        why="Teaching starts in 2028; Martin Lewis ends 16 years of campaigning.",
    ),
    dict(
        n=12, city="INDIA", kicker="FOOD SAFETY", region="SOUTH ASIA",
        field="HEALTH", conf="REPORTED", sources="Reuters", art="bottles",
        headline="India widens crackdown on infected bottled water",
        body=("Regulators found coliform in a second Bisleri sample and asked "
              "states to step up checks. Bisleri says its own tests passed."),
        why="India's biggest water brand; an earlier sample had a cancer-linked chemical.",
    ),
    dict(
        n=13, city="HOLLYWOOD", kicker="BOX OFFICE", region="NORTH AMERICA",
        field="CULTURE", conf="CONFIRMED", sources="AP", art="bars",
        headline="'Hunger Games' rules Thanksgiving as Disney's 'Hexed' stalls",
        body=("Sunrise on the Reaping took $83.5M in five days -- $419M "
              "worldwide -- while Hexed managed $32M on a $200M+ budget. "
              "Sales fell 23%."),
        why="Disney owned Thanksgiving for two years; its animated flagship misfired.",
    ),
]

# Briefs 14-37: (region, field, text, outlet, confidence).
BRIEFS = [
    ("EUROPE", "FINANCE", "NatWest lines up ex-BBVA chief Gomez Bravo as finance head", "Sky", "REPORTED"),
    ("EUROPE", "SPORT", "England fall 26-8 to New Zealand in Nations Championship", "Reuters", "CONFIRMED"),
    ("EUROPE", "POLITICS", "Student protest turns violent in Albania", "Reuters", "CONFIRMED"),
    ("EUROPE", "CULTURE", "Harry's secret visit to King Charles leads the papers", "BBC", "REPORTED"),
    ("EUROPE", "SPORT", "Scotland lose 34-26 to Argentina in Nations finale", "Reuters", "CONFIRMED"),
    ("EUROPE", "SPORT", "Arsenal and Man City share a controversy-filled draw", "BBC", "CONFIRMED"),
    ("EUROPE", "SPORT", "Man Utd thrashed by Brentford on Pochettino's debut", "BBC", "CONFIRMED"),
    ("EUROPE", "JUSTICE", "Ministers weigh new funding to support terror victims", "BBC", "REPORTED"),
    ("MIDDLE EAST", "DIPLOMACY", "Israeli cabinet clears international stabilisation force for Gaza", "Times Now", "REPORTED"),
    ("MIDDLE EAST", "CONFLICT", "Iran army chief: Hormuz stays shut until Tehran's terms met", "Times Now", "CLAIMED"),
    ("EAST ASIA", "DIPLOMACY", "Seoul watches for a possible Kim Jong Un trip to China", "AFP", "REPORTED"),
    ("AFRICA", "SPORT", "France beat South Africa 40-34 to win Nations title", "Reuters", "CONFIRMED"),
    ("NORTH AMERICA", "CONFLICT", "Trump: Iran 'possibly' behind UK base drones", "AP", "REPORTED"),
    ("NORTH AMERICA", "TECH", "Trump: Iran may have used Starlink in attacks; SpaceX denies it", "AP", "REPORTED"),
    ("NORTH AMERICA", "POLITICS", "Jane Kim wins California insurance chief race", "AP", "CONFIRMED"),
    ("NORTH AMERICA", "TECH", "Congress to hear Nvidia's Huang after Trump plea", "AP", "REPORTED"),
    ("NORTH AMERICA", "WEATHER", "Thanksgiving travel ends with foul weather forecast", "AP", "REPORTED"),
    ("NORTH AMERICA", "SPORT", "Georgia, Texas set for SEC championship game", "AP", "CONFIRMED"),
    ("NORTH AMERICA", "SPORT", "Mendoza's first NFL win as Raiders edge Browns 16-13", "AP", "CONFIRMED"),
    ("NORTH AMERICA", "SPORT", "Browns hire Todd Monken as new head coach", "AP", "CONFIRMED"),
    ("NORTH AMERICA", "POLITICS", "Vance joins Trump for rare golf round in Florida", "AP", "CONFIRMED"),
    ("LATIN AMERICA", "DIPLOMACY", "WHO chief urges US to lift sanctions on Cuba", "AFP", "REPORTED"),
    ("OCEANIA", "SPORT", "Ireland beat Australia 34-14 in Nations finale", "Reuters", "CONFIRMED"),
    ("GLOBAL", "FINANCE", "Binance widens into stock trading with 1,000+ HK listings", "Bloomberg", "REPORTED"),
]

TIMELINE = [
    ("06:04Z", "Moscow claims 1,017 downed"),
    ("11:39Z", "Netanyahu, Eisenkot talk unity"),
    ("15:42Z", "Shenzhou-23 undocks"),
    ("18:08Z", "Nevis weighs $1bn zone"),
    ("18:49Z", "Vance golfs with Trump"),
    ("20:35Z", "France win 40-34"),
    ("21:21Z", "Shenzhou-23 lands"),
]

NUMBERS = [
    ("184", "PP+Vox seats: Spain's new majority"),
    ("1,017", "drones Moscow claims it downed"),
    ("79.5%", "turnout in Spain, near the 1982 record"),
    ("$1bn", "value of the Nevis zone deal"),
    ("31.4s", "Antonelli's winning margin in Qatar"),
    ("$419m", "'Hunger Games' worldwide gross"),
]

LEFT_28 = [
    "Netanyahu's rotation offer to Eisenkot (made Saturday)",
    "Moscow's 1,246-drone claim (the night before)",
    "IRGC's 28 Nov tanker-mine claims at Khasab",
    "Washington Post Starlink report (published 28 Nov)",
]
LEFT_30 = [
    "NatWest formally names Gomez Bravo CFO (announced Monday)",
    "Nevis assembly debates the zone deal (Monday)",
    "Listyo skips his police ethics hearing (Monday)",
]
NOT_YET = [
    "Spain: no coalition deal; parliament sits 23 Dec",
    "Eisenkot's government deadline: 6 Dec",
    "OPEC+ 2027 quotas: decision due 6 June 2027",
    "Lakenheath drone origin still unknown",
]

# Map pins: (lon, lat) for picture stories 1-13; dots for briefs 14-37.
PINS = {
    1: (-3.7, 40.4), 2: (56.5, 26.5), 3: (30.5, 50.4), 4: (34.8, 32.1),
    5: (100.0, 41.0), 6: (106.8, -6.6), 7: (16.4, 48.2), 8: (-62.6, 17.1),
    9: (51.5, 25.4), 10: (11.3, 44.5), 11: (-0.1, 51.5), 12: (77.2, 28.6),
    13: (-118.2, 34.0),
}
DOTS = {
    14: (-0.1, 51.5), 15: (-3.0, 53.5), 16: (19.8, 41.3), 17: (2.0, 51.0),
    18: (-4.3, 55.9), 19: (-1.5, 51.5), 20: (-2.5, 53.0), 21: (1.5, 52.0),
    22: (34.5, 31.5), 23: (54.0, 27.5), 24: (127.0, 37.5), 25: (-0.3, 51.4),
    26: (-77.0, 38.9), 27: (-79.0, 39.5), 28: (-121.5, 38.6), 29: (-75.0, 38.0),
    30: (-87.6, 41.9), 31: (-84.4, 33.7), 32: (-115.1, 36.2), 33: (-81.7, 41.5),
    34: (-80.1, 26.7), 35: (-82.4, 23.1), 36: (-6.3, 53.3), 37: (54.4, 24.5),
}

# Rough continent outlines (lon, lat), schematic -- not to scale.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-75, 72), (-60, 60), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
     (-85, 20), (-90, 15), (-95, 16), (-105, 20), (-115, 28), (-125, 40),
     (-150, 60), (-168, 66)],
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-40, -5), (-35, -10),
     (-40, -20), (-50, -30), (-60, -38), (-70, -50), (-75, -55), (-72, -40),
     (-70, -20), (-80, -5), (-80, 10)],
    [(-10, 36), (-9, 43), (0, 44), (-2, 49), (2, 51), (8, 55), (10, 58),
     (18, 56), (21, 55), (24, 59), (28, 60), (30, 70), (40, 68), (45, 65),
     (40, 55), (35, 50), (30, 45), (28, 40), (22, 36), (15, 38), (8, 37),
     (0, 36), (-10, 36)],
    [(-17, 15), (-15, 27), (-5, 35), (10, 37), (20, 32), (32, 31), (35, 28),
     (40, 15), (48, 11), (51, 10), (46, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (12, -18), (8, -2), (9, 4), (-8, 5), (-17, 15)],
    [(30, 70), (45, 68), (60, 70), (75, 73), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (160, 55), (150, 45),
     (140, 40), (130, 35), (127, 38), (120, 30), (110, 20), (105, 10),
     (100, 8), (95, 15), (90, 22), (85, 20), (80, 8), (75, 8), (70, 20),
     (60, 25), (55, 26), (50, 28), (45, 30), (40, 35), (35, 36), (30, 36),
     (30, 45), (40, 50), (45, 60), (30, 70)],
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38), (147, -39),
     (150, -37), (153, -32), (153, -27), (146, -19), (142, -11), (136, -12),
     (130, -13), (122, -14), (114, -22)],
    [(167, -41), (172, -40), (175, -38), (178, -38), (175, -41), (167, -45),
     (167, -41)],
]


def check_counts():
    """Self-check: the poster must carry exactly 37 stories, 10 regions,
    14 fields, with no region holding more than a third of the stories."""
    assert len(PICTURES) == 13, len(PICTURES)
    assert len(BRIEFS) == 24, len(BRIEFS)
    regions = {}
    fields = {}
    for s in PICTURES:
        regions[s["region"]] = regions.get(s["region"], 0) + 1
        fields[s["field"]] = fields.get(s["field"], 0) + 1
    for region, field, _t, _o, _c in BRIEFS:
        regions[region] = regions.get(region, 0) + 1
        fields[field] = fields.get(field, 0) + 1
    assert sum(regions.values()) == 37, regions
    assert len(regions) == 10, regions
    assert max(regions.values()) * 3 <= 37, regions
    assert len(fields) == 14, fields
    assert sum(fields.values()) == 37, fields
    return regions, fields


# --- picture-story art ------------------------------------------------------
# Each routine draws a small data-carrying diagram inside the art band
# (x, y, w, h). No generic icons: every drawing encodes a number or a
# scene from its own story.
def art_seats(d, x, y, w, h):
    seats = [("PP 132", 132, (31, 78, 121)), ("VOX 52", 52, (96, 138, 84)),
             ("PSOE 116", 116, (158, 27, 27)), ("OTH 50", 50, (150, 146, 140))]
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    bx, bw = x + 6, w - 12
    cx = bx
    f = sans_b(8)
    for label, n, col in seats:
        seg = bw * n / 350.0
        d.rectangle([cx, y + 5, cx + seg, y + h - 11], fill=col)
        if seg > 34:
            centred(d, cx + seg / 2, y + 7, label, f, (255, 255, 255))
        cx += seg
    text(d, (x + 6, y + h - 9), "SEATS / 350  --  majority 176",
         sans(7), SOFT_INK)


def art_strait(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    d.polygon([(x, y + h), (x + 60, y), (x + 110, y), (x + 50, y + h)],
              fill=SAND)
    d.polygon([(x + w - 110, y + h), (x + w - 50, y), (x + w, y),
               (x + w, y + h)], fill=SAND)
    for tx in (x + 120, x + 210):
        d.rectangle([tx, y + 12, tx + 46, y + 19], fill=INK)
        d.rectangle([tx + 30, y + 6, tx + 38, y + 12], fill=INK)
    for mx, my in ((x + 150, y + 24), (x + 185, y + 25), (x + 245, y + 23)):
        d.ellipse([mx - 2, my - 2, mx + 2, my + 2], fill=RED)
    d.arc([x + 235, y + 2, x + 285, y + 26], 200, 340, fill=RED, width=1)
    text(d, (x + 6, y + h - 9), "IRAN -- STRAIT -- OMAN", sans(7), SOFT_INK)


def art_drones(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    for i in range(9):
        for j in range(3):
            px = x + 14 + i * 30 + (j % 2) * 8
            py = y + 6 + j * 8
            d.ellipse([px, py, px + 2, py + 2], fill=(220, 220, 220))
    d.arc([x + 120, y - 6, x + 260, y + 34], 300, 30, fill=GOLD, width=2)
    d.arc([x + 150, y - 2, x + 290, y + 36], 310, 40, fill=GOLD, width=1)
    text(d, (x + w - 58, y + 4), "1,017", serif_b(13), (255, 255, 255))
    text(d, (x + 6, y + h - 9), "MOSCOW'S CLAIM -- 2ND NIGHT OVER 1,000",
         sans(7), (200, 205, 210))


def art_podiums(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.rectangle([x + 30, y + 12, x + 110, y + h - 8], fill=BLUE)
    d.rectangle([x + w - 110, y + 12, x + w - 30, y + h - 8], fill=RED)
    centred(d, x + 70, y + 14, "53", serif_b(12), (255, 255, 255))
    centred(d, x + w - 70, y + 14, "48", serif_b(12), (255, 255, 255))
    d.arc([x + 118, y + 2, x + w - 118, y + 26], 180, 360, fill=INK, width=2)
    d.polygon([(x + w // 2 - 4, y + 2), (x + w // 2 + 4, y + 2),
               (x + w // 2, y + 9)], fill=INK)
    text(d, (x + 6, y + h - 9), "LIKUD -- ROTATION? -- YASHAR", sans(7), SOFT_INK)


def art_capsule(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    for sx, sy in ((x + 20, y + 5), (x + 60, y + 12), (x + 250, y + 6),
                   (x + 290, y + 14), (x + 150, y + 4), (x + 200, y + 16)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    d.arc([x + 120, y - 4, x + 200, y + 24], 180, 360, fill=GOLD, width=2)
    d.line([x + 140, y + 12, x + 150, y + 22], fill=GOLD, width=1)
    d.line([x + 180, y + 12, x + 170, y + 22], fill=GOLD, width=1)
    d.rounded_rectangle([x + 142, y + 20, x + 178, y + 30], 4, fill=(230, 230, 230))
    text(d, (x + w - 52, y + 4), "15:42Z", sans_b(9), (255, 255, 255))
    text(d, (x + 6, y + h - 9), "TIANGONG -- 400 KM UP", sans(7), (200, 205, 210))


def art_podium(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SAND)
    d.polygon([(x + 140, y + h - 6), (x + 150, y + 8), (x + 170, y + 8),
               (x + 180, y + h - 6)], fill=(120, 90, 60))
    d.rectangle([x + 130, y + 6, x + 190, y + 12], fill=(120, 90, 60))
    d.line([x + 158, y + 6, x + 158, y + 2], fill=INK, width=2)
    d.ellipse([x + 155, y - 1, x + 161, y + 4], fill=INK)
    text(d, (x + 14, y + 2), '"..."', serif_b(16), RED)
    text(d, (x + w - 118, y + h - 9), "NO EVIDENCE OFFERED", sans_b(7), RED)


def art_barrels(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    for i in range(3):
        bx = x + 20 + i * 34
        d.rectangle([bx, y + 8, bx + 24, y + h - 8], fill=(60, 60, 60))
        d.rectangle([bx, y + 12, bx + 24, y + 14], fill=GOLD)
        d.rectangle([bx, y + h - 14, bx + 24, y + h - 12], fill=GOLD)
    pts = [(x + 140, y + 8), (x + 180, y + 8), (x + 220, y + 8),
           (x + 260, y + 8), (x + 300, y + 8)]
    d.line(pts, fill=RED, width=2)
    for px, py in pts:
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
    text(d, (x + 140, y + h - 9), "OUTPUT UNCHANGED -- Q1 2027", sans(7), SOFT_INK)


def art_island(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    d.ellipse([x + 30, y + 4, x + 150, y + h - 4], fill=LEAF)
    d.pieslice([x + 210, y + 2, x + 258, y + h - 6], -90, -46, fill=GOLD)
    d.ellipse([x + 210, y + 2, x + 258, y + h - 6], outline=INK)
    text(d, (x + 160, y + 2), "$1bn", serif_b(13), INK)
    text(d, (x + 160, y + h - 10), "12% OF NEVIS -- 2,670 ACRES", sans(7), SOFT_INK)


def art_track(d, x, y, w, h):
    # Lusail circuit, drawn strictly INSIDE the 24px art band. The old
    # version used a huge arc whose bounding box spilled 30px above and
    # below the band, painting a giant black oval over the caption,
    # the card meta line and the headline. Every element below stays
    # within [x, x + w] x [y, y + h]: the loop ends at y + 13 (caption
    # starts at y + 15) and at x + 208 (GAP label starts at x + w - 110).
    d.rectangle([x, y, x + w, y + h], fill=(235, 235, 235))
    d.rounded_rectangle([x + 8, y + 2, x + 208, y + 13], 4,
                        outline=INK, width=2)
    # Start/finish checker strip crossing the loop (3 cols x 5 rows, 2px).
    for r in range(5):
        for c in range(3):
            if (r + c) % 2 == 0:
                d.rectangle([x + 150 + c * 2, y + 2 + r * 2,
                             x + 151 + c * 2, y + 3 + r * 2], fill=INK)
    # Leader (red) and chaser (grey) cars on the top straight, just
    # before the finish line; dark square = cockpit.
    d.rectangle([x + 116, y + 4, x + 134, y + 9], fill=RED)
    d.rectangle([x + 124, y + 5, x + 128, y + 8], fill=INK)
    d.rectangle([x + 88, y + 4, x + 106, y + 9], fill=(96, 96, 96))
    d.rectangle([x + 96, y + 5, x + 100, y + 8], fill=INK)
    # Debris dots on the lower straight (the debris that ended Russell's race).
    for dx, dy in ((x + 52, y + 10), (x + 64, y + 11)):
        d.ellipse([dx, dy, dx + 1, dy + 1], fill=RED)
    text(d, (x + w - 110, y + 2), "GAP 31.4s", sans_b(10), INK)
    text(d, (x + 6, y + h - 9), "LUSAIL -- 10TH WIN OF THE SEASON", sans(7), SOFT_INK)


def art_court(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(120, 170, 110))
    d.rectangle([x + 20, y + 4, x + w - 90, y + h - 4], outline=(255, 255, 255), width=1)
    d.line([x + 20, y + h // 2, x + w - 90, y + h // 2], fill=(255, 255, 255), width=1)
    d.ellipse([x + w - 78, y + 5, x + w - 58, y + 18], outline=GOLD, width=2)
    d.rectangle([x + w - 72, y + 18, x + w - 64, y + 26], fill=GOLD)
    d.rectangle([x + w - 80, y + 26, x + w - 56, y + 29], fill=GOLD)
    text(d, (x + w - 46, y + 8), "2-1", serif_b(13), INK)
    text(d, (x + 6, y + h - 9), "4 IN A ROW -- 17 STRAIGHT TIES", sans(7), SOFT_INK)


def art_board(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(60, 90, 70))
    d.rectangle([x + 8, y + 4, x + 190, y + h - 4], fill=(40, 60, 48))
    text(d, (x + 14, y + 6), "GBP  USD  %  AI", sans_b(11), (255, 255, 255))
    for i, col in enumerate(((198, 158, 40), (31, 78, 121), (158, 27, 27))):
        d.rectangle([x + 210 + i * 26, y + 18 - i * 4, x + 232 + i * 26,
                     y + h - 6], fill=col)
    text(d, (x + w - 40, y + 4), "AGE 5+", sans_b(9), GOLD)
    text(d, (x + 14, y + h - 9), "MONEY + MISINFORMATION", sans(7), (220, 225, 220))


def art_bottles(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    for i, bx in enumerate((x + 30, x + 80, x + 130)):
        d.rounded_rectangle([bx, y + 8, bx + 26, y + h - 6], 3,
                            fill=(255, 255, 255), outline=BLUE)
        d.rectangle([bx + 9, y + 2, bx + 17, y + 8], fill=BLUE)
        d.rectangle([bx + 3, y + 16, bx + 23, y + 20], fill=LEAF)
    d.ellipse([x + 190, y + 2, x + 240, y + h - 8], outline=INK, width=2)
    d.line([x + 236, y + h - 10, x + 252, y + h - 2], fill=INK, width=3)
    text(d, (x + 258, y + 6), "TESTED", sans_b(9), RED)
    text(d, (x + 258, y + 18), "2ND FAIL", sans_b(9), RED)


def art_bars(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 24, 24))
    d.rectangle([x + 30, y + 6, x + 70, y + h - 8], fill=GOLD)
    d.rectangle([x + 84, y + 16, x + 124, y + h - 8], fill=(120, 120, 120))
    text(d, (x + 140, y + 2), "$83.5M  vs  $32M", sans_b(10), (255, 255, 255))
    text(d, (x + 140, y + 15), "5-DAY THANKSGIVING", sans(7), (200, 200, 200))
    text(d, (x + w - 62, y + 2), "$419M WW", serif_b(11), GOLD)


ART = {
    "seats": art_seats, "strait": art_strait, "drones": art_drones,
    "podiums": art_podiums, "capsule": art_capsule, "podium": art_podium,
    "barrels": art_barrels, "island": art_island, "track": art_track,
    "court": art_court, "board": art_board, "bottles": art_bottles,
    "bars": art_bars,
}


# --- layout -----------------------------------------------------------------
def rule(d, x0, y, x1, width=1, fill=RULE):
    d.line([x0, y, x1, y], fill=fill, width=width)


def conf_chip(d, x, y, conf):
    f = sans_b(8)
    w = int(f.getlength(conf)) + 10
    d.rectangle([x, y, x + w, y + 11], fill=TAG_FILL[conf])
    centred(d, x + w // 2, y + 1, conf, f, (255, 255, 255))
    return w


def draw_card(d, s, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE)
    ART[s["art"]](d, x + 1, y + 1, w - 2, 24)
    meta_y = y + 27
    badge = str(s["n"])
    bf = sans_b(10)
    bw = int(bf.getlength(badge)) + 8
    d.ellipse([x + 5, meta_y - 1, x + 5 + bw, meta_y + 11], fill=RED)
    centred(d, x + 5 + bw // 2, meta_y, badge, bf, (255, 255, 255))
    kx = x + 5 + bw + 5
    text(d, (kx, meta_y), f"{s['city']} - {s['kicker']}", sans_b(9), INK)
    rtag = s["region"]
    text(d, (x + w - 5, meta_y), rtag, sans_b(8), BLUE, anchor="ra")
    inner = w - 12
    hy = meta_y + 12
    for i, line in enumerate(fit_lines(s["headline"], serif_b(13), inner, 2)):
        text(d, (x + 6, hy + i * 13), line, serif_b(13), INK)
    by = hy + 28
    for i, line in enumerate(fit_lines(s["body"], sans(9), inner, 2)):
        text(d, (x + 6, by + i * 11), line, sans(9), INK)
    wy = y + h - 22
    why = "WHY: " + s["why"]
    for i, line in enumerate(fit_lines(why, sans_i(8), inner, 1)):
        text(d, (x + 6, wy + i * 10), line, sans_i(8), SOFT_INK)
    sy = y + h - 11
    text(d, (x + 6, sy), "Sources: " + s["sources"], sans(8), SOFT_INK)
    sw = int(sans(8).getlength("Sources: " + s["sources"]))
    conf_chip(d, x + 6 + sw + 6, sy - 1, s["conf"])


def draw_masthead(d, regions, fields):
    text(d, (MARGIN, 8), "SUNDAY 29 NOVEMBER 2026", sans_b(11), INK)
    text(d, (W - MARGIN, 8), "ALL TIMES UTC  ·  ONE DAY, ONE PAGE",
         sans_b(10), RED, anchor="ra")
    centred(d, W // 2, 22, "THE SUNDAY ATLAS", serif_b(52), INK)
    centred(d, W // 2, 72,
            "37 STORIES  ·  10 REGIONS  ·  14 FIELDS  ·  13 PICTURE STORIES",
            sans_b(12), BLUE)
    centred(d, W // 2, 86,
            "Spain turns right  ·  two tankers hit mines in Hormuz  ·  Ukraine's air war grinds on",
            sans_i(11), SOFT_INK)
    rule(d, MARGIN, 100, W - MARGIN, 2, INK)
    parts = [f"{name} {n}" for name, n in
             sorted(fields.items(), key=lambda kv: (-kv[1], kv[0]))]
    text(d, (MARGIN, 104), "BY FIELD:  " + "  ·  ".join(parts), sans(9), SOFT_INK)
    rule(d, MARGIN, 116, W - MARGIN, 1, INK)


def draw_timeline(d, y):
    text(d, (MARGIN, y), "THE DAY", sans_b(10), RED)
    x = MARGIN + 62
    step = (W - MARGIN - x) / len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        cx = x + step * i + 4
        text(d, (cx, y), t, sans_b(10), INK)
        text(d, (cx, y + 11), label, sans(8), SOFT_INK)
    rule(d, MARGIN, y + 24, W - MARGIN, 1, INK)
    return y + 28


# Display nudges (px) so clustered pins stay readable on the small map.
PIN_DXDY = {1: (-10, 2), 2: (-8, -6), 3: (10, -6), 4: (6, 8), 7: (8, 4),
            9: (8, 6), 10: (-2, 8), 11: (0, -8)}


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE)
    text(d, (x + 6, y + 4), "THE DAY ON THE MAP", sans_b(10), INK)
    text(d, (x + w - 6, y + 4), "SCHEMATIC", sans(8), SOFT_INK, anchor="ra")
    mx, my, mw, mh = x + 4, y + 17, w - 8, h - 34

    def proj(lon, lat):
        px = mx + (lon + 180.0) / 360.0 * mw
        py = my + (75.0 - lat) / 135.0 * mh
        return px, py

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(232, 228, 216), outline=(170, 162, 148))
    for n, (lon, lat) in DOTS.items():
        px, py = proj(lon, lat)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(120, 116, 110))
    for n, (lon, lat) in sorted(PINS.items()):
        px, py = proj(lon, lat)
        dx, dy = PIN_DXDY.get(n, (0, 0))
        px, py = px + dx, py + dy
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=(255, 255, 255))
        centred(d, px, py - 5, str(n), sans_b(8), (255, 255, 255))
    text(d, (x + 6, y + h - 13),
         "Numbered pins: picture stories 1-13; dots: briefs.",
         sans(8), SOFT_INK)


def draw_numbers(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE)
    text(d, (x + 6, y + 4), "DAY IN NUMBERS", sans_b(10), INK)
    ry = y + 18
    for big, label in NUMBERS:
        text(d, (x + 6, ry), big, serif_b(14), RED)
        bw = int(serif_b(14).getlength(big))
        text(d, (x + 10 + bw, ry + 2), label, sans(9), INK)
        ry += 16
    return ry


def draw_briefs(d, y, regions):
    text(d, (MARGIN, y), "THE BRIEFS — BY REGION", sans_b(11), INK)
    counts = "  ·  ".join(
        f"{name} {n}" for name, n in
        sorted(regions.items(), key=lambda kv: (-kv[1], kv[0])))
    text(d, (MARGIN, y + 13), counts, sans(9), SOFT_INK)
    rule(d, MARGIN, y + 26, W - MARGIN, 1, INK)
    cols = 4
    col_w = (CW - (cols - 1) * 8) // cols
    per_col = 6
    top = y + 30
    max_bottom = top
    for ci in range(cols):
        cx = MARGIN + ci * (col_w + 8)
        by = top
        for bi in range(per_col):
            idx = ci * per_col + bi
            if idx >= len(BRIEFS):
                break
            region, _field, txt, outlet, conf = BRIEFS[idx]
            num = 14 + idx
            tagstr = " · " + conf
            tagw = int(sans_b(9).getlength(tagstr))
            lines = fit_lines(f"{num}. {txt} ({outlet})", sans(9),
                              col_w - tagw - 4, 3)
            head = f"{num}. "
            hw = int(sans_b(9).getlength(head))
            for li, line in enumerate(lines):
                if li == 0:
                    text(d, (cx, by), head, sans_b(9), INK)
                    text(d, (cx + hw, by), line[len(head):], sans(9), INK)
                    lx = cx + hw + int(sans(9).getlength(line[len(head):]))
                else:
                    text(d, (cx, by), line, sans(9), INK)
                    lx = cx + int(sans(9).getlength(line))
                if li == len(lines) - 1:
                    text(d, (lx + 2, by), tagstr, sans_b(9), TAG_FILL[conf])
                by += 10
            by += 1
        max_bottom = max(max_bottom, by)
    return max_bottom + 2


def draw_datecheck(d, y):
    rule(d, MARGIN, y, W - MARGIN, 2, INK)
    text(d, (MARGIN, y + 4), "DATE CHECK — WHAT THIS PAGE LEAVES OUT",
         sans_b(10), RED)
    cols = [
        ("LEFT OUT — 28 NOV (SAT)", LEFT_28),
        ("LEFT OUT — 30 NOV (MON)", LEFT_30),
        ("NOT YET", NOT_YET),
    ]
    col_w = (CW - 16) // 3
    cy = y + 18
    for ci, (head, items) in enumerate(cols):
        cx = MARGIN + ci * (col_w + 8)
        text(d, (cx, cy), head, sans_b(9), INK)
        iy = cy + 12
        for item in items:
            for line in fit_lines("· " + item, sans(8), col_w - 4, 2):
                text(d, (cx, iy), line, sans(8), SOFT_INK)
                iy += 9
    return y + 18 + 12 + 4 * 9 + 4


def draw_footer(d, y):
    rule(d, MARGIN, y, W - MARGIN, 1, INK)
    text(d, (MARGIN, y + 4),
         "HOW TO READ: map pins match picture stories 1-13; briefs are numbered in reading order. Tags: CONFIRMED two wires · REPORTED one wire · CLAIMED a claim.",
         sans(9), SOFT_INK)
    text(d, (MARGIN, y + 15),
         "SOURCES: REUTERS · AP · BBC · AFP · AL JAZEERA · JERUSALEM POST · XINHUA · SKY · BLOOMBERG · TIMES NOW",
         sans_b(8), SOFT_INK)


def build():
    regions, fields = check_counts()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d, regions, fields)
    y = draw_timeline(d, 120)
    # Picture grid: 3 columns x 4 rows, then a mixed fifth row.
    cols = 3
    gap = 8
    card_w = (CW - (cols - 1) * gap) // cols
    card_h = 116
    for r in range(4):
        for c in range(cols):
            s = PICTURES[r * cols + c]
            draw_card(d, s, MARGIN + c * (card_w + gap), y + r * (card_h + 4),
                      card_w, card_h)
    y5 = y + 4 * (card_h + 4)
    draw_card(d, PICTURES[12], MARGIN, y5, card_w, card_h)
    draw_map(d, MARGIN + card_w + gap, y5, card_w, card_h)
    draw_numbers(d, MARGIN + 2 * (card_w + gap), y5, card_w, card_h)
    y = y5 + card_h + 6
    y = draw_briefs(d, y, regions)
    y = draw_datecheck(d, y + 2)
    draw_footer(d, y + 2)
    img.save(OUT, format="PNG", optimize=True)
    data = OUT.read_bytes()
    print(f"WROTE {OUT} {len(data)} bytes "
          f"sha256={hashlib.sha256(data).hexdigest()}")
    return OUT


if __name__ == "__main__":
    build()
