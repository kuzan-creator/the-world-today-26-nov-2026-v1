#!/usr/bin/env python3
"""The World Today - Thursday 26 November 2026.

Renders one 1024x1024 newspaper front page that sums up the day's world
news in a single image: a masthead, three lead pictures, twelve small
picture cards, a world map with numbered pins, a numbered list of the
remaining stories, and a date-check strip that proves every story belongs
to 26 November 2026.

Layout is computed from one grid description, and every story is drawn by
the same small set of generic painters, driven by the tables below.  There
is no network access, no clock, and no randomness, so two runs of this
program always write byte-identical PNG files.

Usage:  python3 draw.py [output-path]
If no output path is given, the program writes entry.png next to itself,
or to $MAKEFUN_OUTPUT_DIR/entry.png when that variable is set.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Page geometry.  Everything is derived from these numbers.
# ---------------------------------------------------------------------------
PAGE_W, PAGE_H = 1024, 1024
MARGIN = 24                      # outer margin on the left and right
CONTENT_W = PAGE_W - 2 * MARGIN  # 976
RIGHT_EDGE = MARGIN + CONTENT_W  # 1000

# ---------------------------------------------------------------------------
# Palette.  Sampled from a classic broadsheet: cream paper, navy masthead,
# brick red for kickers and badges, muted region colours.
# ---------------------------------------------------------------------------
CREAM = (247, 240, 221)
PAPER = (255, 252, 242)
NAVY = (18, 38, 74)
INK = (22, 22, 22)
SOFT_INK = (68, 68, 68)
FAINT = (150, 148, 138)
RED = (176, 30, 30)
RULE = (196, 190, 172)
OCEAN = (127, 179, 213)
LAND = (233, 221, 181)
LAND_EDGE = (178, 164, 128)
SKY = (159, 205, 235)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

REGION_FILL = {
    "EUROPE": (46, 95, 163),
    "MIDDLE EAST": (176, 32, 28),
    "AFRICA": (122, 96, 48),
    "ASIA": (81, 160, 160),
    "AMERICAS": (53, 129, 56),
    "TECH": (108, 79, 161),
    "WORLD": (110, 110, 110),
}

# ---------------------------------------------------------------------------
# Fonts.  Liberation is preferred (Times-like serif for the masthead, clean
# sans for everything else); DejaVu is the fallback.  The order is fixed,
# so the same machine always picks the same files.
# ---------------------------------------------------------------------------
FONT_DIRS = [
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype/dejavu",
]

SERIF_BOLD = ["LiberationSerif-Bold.ttf", "DejaVuSerif-Bold.ttf"]
SERIF_ITALIC = ["LiberationSerif-Italic.ttf", "DejaVuSerif.ttf"]
SERIF = ["LiberationSerif-Regular.ttf", "DejaVuSerif.ttf"]
SANS = ["LiberationSans-Regular.ttf", "DejaVuSans.ttf"]
SANS_BOLD = ["LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"]


def pick_font(names, size):
    """Return the first usable font file from the candidate list."""
    for folder in FONT_DIRS:
        for name in names:
            path = os.path.join(folder, name)
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)


class Fonts:
    """One shared set of fonts, built once and reused by every painter."""

    def __init__(self):
        self.title = pick_font(SERIF_BOLD, 62)
        self.subtitle = pick_font(SERIF_ITALIC, 21)
        self.masthead = pick_font(SANS_BOLD, 15)
        self.masthead_small = pick_font(SANS_BOLD, 13)
        self.stat_num = pick_font(SANS_BOLD, 22)
        self.stat_label = pick_font(SANS, 12)
        self.region = pick_font(SANS_BOLD, 12)
        self.kicker = pick_font(SANS_BOLD, 12)
        self.hero_head = pick_font(SANS_BOLD, 22)
        self.deck = pick_font(SANS, 12)
        self.dateline = pick_font(SANS_BOLD, 13)
        self.card_head = pick_font(SANS_BOLD, 12)
        self.card_place = pick_font(SANS_BOLD, 10)
        self.tag = pick_font(SANS_BOLD, 11)
        self.badge = pick_font(SANS_BOLD, 12)
        self.badge_small = pick_font(SANS_BOLD, 10)
        self.section = pick_font(SANS_BOLD, 16)
        self.section_note = pick_font(SANS, 10)
        self.list_num = pick_font(SANS_BOLD, 13)
        self.list_text = pick_font(SANS, 12)
        self.date_label = pick_font(SANS_BOLD, 14)
        self.date_text = pick_font(SANS, 11)
        self.footer = pick_font(SANS, 11)
        self.footer_bold = pick_font(SANS_BOLD, 11)
        self.pin = pick_font(SANS_BOLD, 10)


FONTS = Fonts()

# ---------------------------------------------------------------------------
# The news.  One table drives the whole page.  Fields:
#   n       story number, also the pin number on the map (1-15)
#   region  one of the seven region keys above
#   tag     short red label stamped on the picture (cards only)
#   kicker  red section line above the headline (heroes only)
#   head    headline
#   deck    one-sentence summary with its source (heroes only)
#   place   dateline printed under the picture
#   art     key of the little scene painted above the headline
# ---------------------------------------------------------------------------
LEAD_STORIES = [
    {
        "n": 1, "region": "AMERICAS", "tag": "TOP STORY",
        "kicker": "TRADE \u00b7 AMERICAS",
        "head": "US proposes tariffs on 14 partners",
        "deck": "USTR seeks 15-35% duties on China, the EU, Japan and "
                "India; Brussels and Beijing hit back. (Reuters)",
        "place": "WASHINGTON, US", "art": "ship",
    },
    {
        "n": 2, "region": "MIDDLE EAST", "tag": None,
        "kicker": "DISASTER \u00b7 MIDDLE EAST",
        "head": "Tanker fire kills 31 on Cairo ring road",
        "deck": "Fuel tanker overturns and explodes; 31 dead, 21 hurt in "
                "one of Egypt's worst road crashes. (BBC)",
        "place": "CAIRO, EGYPT", "art": "tanker",
    },
    {
        "n": 3, "region": "AMERICAS", "tag": None,
        "kicker": "THANKSGIVING \u00b7 AMERICAS",
        "head": "Macy's 100th parade postponed by storm",
        "deck": "First weather postponement in its history; the centenary "
                "parade moves to Saturday. (BBC)",
        "place": "NEW YORK, US", "art": "parade",
    },
]

CARD_STORIES = [
    {"n": 4, "region": "MIDDLE EAST", "tag": "REFINERY HIT",
     "head": "Houthis claim strike on Ras Tanura refinery",
     "place": "RIYADH, SAUDI ARABIA", "art": "refinery"},
    {"n": 5, "region": "ASIA", "tag": "18 YEARS ON",
     "head": "India marks 18 years since the 26/11 Mumbai attacks",
     "place": "MUMBAI, INDIA", "art": "candles"},
    {"n": 6, "region": "MIDDLE EAST", "tag": "BRIBERY CASE",
     "head": "Judges suggest dropping Netanyahu bribery charge",
     "place": "JERUSALEM, ISRAEL", "art": "court"},
    {"n": 7, "region": "EUROPE", "tag": "AIRBASE HIT",
     "head": "Ukraine strikes Russian airbase; Kyiv hit in reply",
     "place": "KYIV, UKRAINE", "art": "jet"},
    {"n": 8, "region": "MIDDLE EAST", "tag": "LEAVE IRAN",
     "head": "US tells its citizens to leave Iran at once",
     "place": "TEHRAN, IRAN", "art": "plane"},
    {"n": 9, "region": "ASIA", "tag": "FIRST ABOARD",
     "head": "First Pakistani astronaut reaches Tiangong station",
     "place": "TIANGONG STATION", "art": "rocket"},
    {"n": 10, "region": "TECH", "tag": "NEAR BEAR",
     "head": "AI sell-off pushes Nasdaq near bear market",
     "place": "NEW YORK, US", "art": "chart"},
    {"n": 11, "region": "TECH", "tag": "1M SATELLITES",
     "head": "FCC approves SpaceX plan for a million satellites",
     "place": "WASHINGTON, US", "art": "satellite"},
    {"n": 12, "region": "AFRICA", "tag": "12,021 CASES",
     "head": "Ebola cases in Congo pass 12,000 as war stalls response",
     "place": "BUNIA, CONGO", "art": "tent"},
    {"n": 13, "region": "ASIA", "tag": "DEPOT BLAST",
     "head": "Bangkok oil depot blast injures seven",
     "place": "BANGKOK, THAILAND", "art": "depot"},
    {"n": 14, "region": "ASIA", "tag": "MINE FLOOD",
     "head": "Indonesia gold mine flood kills 13, more trapped",
     "place": "WEST JAVA, INDONESIA", "art": "mine"},
    {"n": 15, "region": "EUROPE", "tag": "10-YEAR CLAUSE",
     "head": "New UK-EU treaty carries a 10-year exit clause",
     "place": "LONDON, UK", "art": "flags"},
]

# The rest of the day, as numbered one-liners.  The number is printed in
# the story's region colour; the source sits in brackets at the end.
MORE_STORIES = [
    (16, "ASIA", "Gukesh holds Sindarov in Game 3 of final (Hindu)"),
    (17, "ASIA", "Bank of Korea raises rate to 3.25% (Yonhap)"),
    (18, "EUROPE", "EU leaders meet over \u20ac2 trillion budget (Tagesschau)"),
    (19, "EUROPE", "Spain votes Sunday, right favoured (BBC)"),
    (20, "EUROPE", "UK energy bills to rise 26% (BBC)"),
    (21, "ASIA", "China probes Shanghai party chief Chen (BBC)"),
    (22, "EUROPE", "Leaked data: Russia lost 500,000 troops (BBC)"),
    (23, "AMERICAS", "King tides flood California coast (Guardian)"),
    (24, "AMERICAS", "Abrego Garcia leaves US for Spain (AP)"),
    (25, "EUROPE", "Poundland collapses, 11,000 jobs at risk (BBC)"),
    (26, "EUROPE", "US-backed group buys Lukoil foreign assets (AP)"),
    (27, "EUROPE", "Nearly 2,000 migrants reach Canary Islands (AP)"),
    (28, "ASIA", "Bangladesh raises garment minimum wage (AFP)"),
    (29, "AMERICAS", "Colombian police free 76 supermarket hostages (BBC)"),
    (30, "AFRICA", "Congo demands answers over Uganda threats (BBC)"),
    (31, "AFRICA", "Drone attacks kill 15 in Sudan (AllAfrica)"),
    (32, "WORLD", "Hong Kong marks year since fire killed 168 (BBC)"),
    (33, "ASIA", "Nepal: 213 Indians missing presumed dead (Hindu)"),
    (34, "EUROPE", "Greek workers strike over living costs (AFP)"),
    (35, "AMERICAS", "Brazil pulls ambassador to Argentina (MercoPress)"),
    (36, "MIDDLE EAST", "ISIL suicide attack kills two in Syria (Al Jazeera)"),
    (37, "MIDDLE EAST", "Iraq court backs control of Kurdistan oil (Al Jazeera)"),
    (38, "AFRICA", "Ramaphosa impeachment report quashed (France 24)"),
    (39, "EUROPE", "French Navy seizes drug narco-submarine (Al Jazeera)"),
    (40, "WORLD", "Duran Duran guitarist Andy Taylor dies, 65 (Guardian)"),
]

# Six numbers that tell the day at a glance, across the stats strip.
STAT_CELLS = [
    ("14", "partners face new US tariffs"),
    ("31", "killed in Cairo tanker fire"),
    ("100th", "Macy's parade, postponed"),
    ("18", "years since Mumbai 26/11"),
    ("12,021", "Ebola cases in Congo"),
    ("76", "hostages freed in Cartagena"),
]

# Region totals printed in the coloured bar.  They add up to 40.
REGION_TOTALS = [
    ("EUROPE", 11), ("MIDDLE EAST", 6), ("AFRICA", 4), ("ASIA", 9),
    ("AMERICAS", 6), ("TECH", 2), ("WORLD", 2),
]

# Where each numbered pin sits on the little world map, as fractions of the
# map box (x from the left edge, y from the top edge).
PIN_SPOTS = {
    1: (0.27, 0.42), 3: (0.31, 0.30), 10: (0.29, 0.47), 11: (0.26, 0.52),
    15: (0.47, 0.17), 7: (0.56, 0.21), 2: (0.53, 0.38), 6: (0.56, 0.44),
    8: (0.62, 0.35), 4: (0.60, 0.41), 5: (0.71, 0.50), 9: (0.80, 0.26),
    13: (0.77, 0.50), 14: (0.83, 0.61), 12: (0.57, 0.67),
}

# The proof strip at the bottom: three lines, each stretched to the full
# text width so no empty space is left at the right edge.
DATE_CHECK_LINES = [
    "Wires read up to 02:00 UTC, Thursday 26 November 2026. Every story "
    "here happened, or was first reported, on 26 November 2026 \u2014 in "
    "any time zone worldwide.",
    "Announced Tue 25 Nov, lead news today \u2014 US tariffs on 14 "
    "partners; Cairo tanker fire, 31 killed; Houthi claim on Ras Tanura; "
    "Sudan drone strikes reported 25 Nov;",
    "Left out \u2014 Miss Universe crowned (24 Nov); Huawei verdict "
    "(24 Nov); Huang returns to Nvidia (23 Nov); N. Korea expels "
    "diplomat (25 Nov); Senegal AFCON (24 Nov);",
]

FOOTER_LEFT = ("Sources: Reuters, AP, BBC, Al Jazeera, The Hindu, Yonhap, "
               "AFP, Guardian \u2014 26 Nov 2026")
FOOTER_RIGHT = ("THE WORLD IN ONE DAY \u2014 THURSDAY 26 NOVEMBER 2026 "
                "\u00b7 ONE PAGE")

# ---------------------------------------------------------------------------
# Small drawing helpers.  Every section below is built from these.
# ---------------------------------------------------------------------------

def text_width(font, text):
    return font.getlength(text)


def centred(draw, cx, y, text, font, fill):
    """Draw text centred on cx, with its top at y."""
    draw.text((cx - text_width(font, text) / 2, y), text, font=font, fill=fill)


def wrap_words(draw, text, font, max_width):
    """Greedy word wrap.  Returns a list of lines, each fitting max_width."""
    lines = []
    current = ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if text_width(font, trial) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_justified(draw, x, y, text, font, fill, target_width):
    """Draw one line stretched to exactly target_width by widening the
    spaces between words.  Used for the date-check strip so every line
    runs full to the right edge."""
    words = text.split(" ")
    if len(words) == 1:
        draw.text((x, y), text, font=font, fill=fill)
        return
    natural = sum(text_width(font, w) for w in words)
    gaps = len(words) - 1
    space = font.getlength(" ")
    # Never squeeze: if the line is already wider than the target, draw
    # it with normal spacing instead of overlapping the words.
    extra = max(0.0, (target_width - natural - gaps * space) / gaps)
    cursor = x
    for i, word in enumerate(words):
        draw.text((cursor, y), word, font=font, fill=fill)
        cursor += text_width(font, word)
        if i < gaps:
            cursor += space + extra


def number_badge(draw, cx, cy, number, radius, font):
    """A solid red disc with a white number, as used on heroes and cards."""
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                 fill=RED)
    label = str(number)
    w = text_width(font, label)
    h = font.getbbox(label)[3] - font.getbbox(label)[1]
    draw.text((cx - w / 2, cy - h / 2 - 1), label, font=font, fill=WHITE)


def red_tag(draw, x, y, label):
    """A small red label stamped on the top-left corner of a picture."""
    font = FONTS.tag
    pad_x, pad_y = 7, 3
    w = text_width(font, label) + 2 * pad_x
    h = 17
    draw.rectangle([x, y, x + w, y + h], fill=RED)
    draw.text((x + pad_x, y + pad_y), label, font=font, fill=WHITE)


def split_row(total, count, gap):
    """Split `total` pixels into `count` columns with `gap` between them.
    Returns a list of (x, width) pairs; the last column absorbs rounding."""
    width = (total - gap * (count - 1)) // count
    cells = []
    x = 0
    for i in range(count):
        w = width if i < count - 1 else total - x
        cells.append((x, w))
        x += width + gap
    return cells


# ---------------------------------------------------------------------------
# Little scenes.  Each painter draws one flat, geometric illustration
# inside the box (x, y, w, h).  They share a tiny vocabulary: sky bands,
# suns, clouds, crowds, flames and smoke, all drawn from the same helpers.
# ---------------------------------------------------------------------------

def _sky_bands(draw, x, y, w, h, colours):
    step = h / len(colours)
    for i, colour in enumerate(colours):
        draw.rectangle([x, y + i * step, x + w, y + (i + 1) * step],
                       fill=colour)


def _sun(draw, cx, cy, r, colour=(253, 224, 130)):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)


def _cloud(draw, cx, cy, rx, ry, colour=(88, 92, 102)):
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=colour)


def _smoke(draw, cx, cy, colour=(70, 70, 78)):
    # A compact puff that stays inside its picture: it rises at most
    # 21 pixels above its centre, so callers keep cy low enough.
    for dx, dy, r in [(-11, 0, 8), (0, -8, 9), (11, -1, 8), (2, -14, 7)]:
        draw.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r],
                     fill=colour)


def _flame(draw, cx, base, w, h):
    draw.polygon([(cx - w / 2, base), (cx, base - h), (cx + w / 2, base)],
                 fill=(240, 110, 20))
    draw.polygon([(cx - w / 4, base), (cx, base - h * 0.62),
                  (cx + w / 4, base)], fill=(250, 200, 40))


def _person(draw, cx, ground, shirt):
    draw.ellipse([cx - 4, ground - 22, cx + 4, ground - 14], fill=(245, 214, 180))
    draw.rectangle([cx - 5, ground - 14, cx + 5, ground], fill=shirt)


def _crowd(draw, x, ground, w, count=9):
    shirts = [(200, 40, 40), (50, 90, 180), (60, 160, 80)]
    step = w / count
    for i in range(count):
        _person(draw, x + step * (i + 0.5), ground, shirts[i % len(shirts)])


def paint_ship(draw, x, y, w, h):
    _sky_bands(draw, x, y, w, h, [SKY, (140, 195, 230)])
    sea_y = y + h * 0.52
    draw.rectangle([x, sea_y, x + w, y + h], fill=(16, 74, 130))
    hull_top = sea_y + h * 0.06
    draw.polygon([(x + 6, hull_top), (x + w - 6, hull_top),
                  (x + w - 26, hull_top + h * 0.30),
                  (x + 22, hull_top + h * 0.30)], fill=(20, 20, 20))
    box_y = hull_top - h * 0.24
    for i, colour in enumerate([(214, 48, 36), (52, 96, 170), (232, 190, 60)]):
        bx = x + w * 0.16 + i * w * 0.17
        draw.rectangle([bx, box_y, bx + w * 0.13, hull_top - 2], fill=colour)
    draw.rectangle([x + w * 0.82, box_y + 4, x + w * 0.90, hull_top - 2],
                   fill=WHITE)


def paint_tanker(draw, x, y, w, h):
    _sky_bands(draw, x, y, w, h,
               [(250, 196, 120), (244, 160, 90), (232, 120, 70)])
    _sun(draw, x + w * 0.82, y + h * 0.24, 13)
    _smoke(draw, x + w * 0.52, y + h * 0.26)
    road_y = y + h * 0.78
    draw.rectangle([x, road_y, x + w, y + h], fill=(52, 52, 58))
    draw.rectangle([x, road_y, x + w, road_y + 3], fill=(232, 190, 60))
    body_y = road_y - h * 0.30
    draw.rounded_rectangle([x + w * 0.30, body_y, x + w * 0.78, road_y - 4],
                           radius=8, fill=(214, 214, 208))
    draw.rectangle([x + w * 0.30, body_y + h * 0.14, x + w * 0.78,
                    body_y + h * 0.24], fill=RED)
    for wx in (0.38, 0.70):
        draw.ellipse([x + w * wx - 6, road_y - 8, x + w * wx + 6, road_y + 4],
                     fill=BLACK)
    _flame(draw, x + w * 0.54, body_y + 2, w * 0.34, h * 0.34)
    draw.rectangle([x + w * 0.06, road_y - h * 0.22, x + w * 0.16, road_y],
                   fill=(120, 60, 70))
    draw.rectangle([x + w * 0.84, road_y - h * 0.30, x + w * 0.96, road_y],
                   fill=(96, 92, 108))


def paint_parade(draw, x, y, w, h):
    _sky_bands(draw, x, y, w, h, [SKY, (170, 210, 235)])
    for cx, cy in [(0.12, 0.18), (0.34, 0.13), (0.68, 0.16), (0.90, 0.13)]:
        _cloud(draw, x + w * cx, y + h * cy, 26, 11)
    for bx, bh in [(0.03, 0.42), (0.88, 0.46)]:
        draw.rectangle([x + w * bx, y + h * (0.78 - bh), x + w * (bx + 0.10),
                        y + h * 0.78], fill=(110, 112, 120))
    star_cx, star_cy = x + w * 0.76, y + h * 0.30
    star = []
    for i in range(10):
        ang = -90 + i * 36
        r = 26 if i % 2 == 0 else 11
        star.append((star_cx + r * 0.94 * _cos(ang),
                     star_cy + r * _sin(ang)))
    draw.polygon(star, fill=(250, 205, 30))
    draw.ellipse([x + w * 0.30, y + h * 0.12, x + w * 0.58, y + h * 0.62],
                 fill=(214, 48, 48))
    draw.ellipse([x + w * 0.44, y + h * 0.10, x + w * 0.56, y + h * 0.26],
                 fill=(240, 130, 130))
    for dx, dy, colour in [(0.08, 0.42, (240, 200, 40)),
                           (0.20, 0.36, (220, 60, 60)),
                           (0.66, 0.48, (250, 220, 80)),
                           (0.92, 0.40, (80, 180, 90))]:
        draw.ellipse([x + w * dx - 3, y + h * dy - 3, x + w * dx + 3,
                      y + h * dy + 3], fill=colour)
    ground = y + h * 0.78
    draw.rectangle([x, ground, x + w, y + h], fill=(64, 64, 72))
    _crowd(draw, x + 4, y + h, w - 8)


def _cos(deg):
    import math
    return math.cos(math.radians(deg))


def _sin(deg):
    import math
    return math.sin(math.radians(deg))


def paint_refinery(draw, x, y, w, h):
    _sky_bands(draw, x, y, w, h,
               [(250, 200, 140), (240, 160, 100), (220, 120, 90)])
    _sun(draw, x + w * 0.78, y + h * 0.26, 12)
    draw.rectangle([x, y + h * 0.72, x + w, y + h], fill=(90, 80, 88))
    for bx, bw, bh in [(0.04, 0.10, 0.30), (0.16, 0.08, 0.42),
                       (0.82, 0.10, 0.34)]:
        draw.rectangle([x + w * bx, y + h * (0.72 - bh), x + w * (bx + bw),
                        y + h * 0.72], fill=(70, 66, 76))
    draw.rectangle([x + w * 0.34, y + h * 0.30, x + w * 0.62,
                    y + h * 0.72], fill=(200, 196, 188))
    draw.ellipse([x + w * 0.40, y + h * 0.34, x + w * 0.56, y + h * 0.52],
                 fill=(250, 140, 20))
    draw.ellipse([x + w * 0.44, y + h * 0.38, x + w * 0.52, y + h * 0.48],
                 fill=(250, 210, 60))
    _smoke(draw, x + w * 0.48, y + h * 0.40)


def paint_candles(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(16, 22, 52))
    for bx, bh in [(0.06, 0.34), (0.22, 0.42), (0.40, 0.30), (0.58, 0.44),
                   (0.78, 0.32)]:
        draw.rectangle([x + w * bx, y + h * 0.62, x + w * (bx + 0.09),
                        y + h * 0.62 + bh], fill=(240, 236, 224))
    for i in range(5):
        cx = x + w * (0.10 + i * 0.19)
        draw.ellipse([cx - 4, y + h * 0.46, cx + 4, y + h * 0.56],
                     fill=(250, 200, 60))
    for bx, bw, bh in [(0.55, 0.16, 0.50), (0.74, 0.12, 0.62)]:
        draw.rectangle([x + w * bx, y + h * (0.72 - bh), x + w * (bx + bw),
                        y + h * 0.72], fill=(10, 14, 34))
    draw.rectangle([x, y + h * 0.72, x + w, y + h], fill=(30, 30, 44))


def paint_court(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(232, 224, 200))
    base = y + h * 0.78
    draw.polygon([(x + w * 0.08, y + h * 0.30), (x + w * 0.50, y + h * 0.10),
                  (x + w * 0.92, y + h * 0.30)], fill=(210, 200, 172))
    draw.rectangle([x + w * 0.10, y + h * 0.30, x + w * 0.90, base],
                   fill=(226, 216, 190))
    for i in range(4):
        cx = x + w * (0.20 + i * 0.20)
        draw.rectangle([cx - 6, y + h * 0.32, cx + 6, base], fill=(250, 246, 232))
    draw.rectangle([x + w * 0.42, base - h * 0.26, x + w * 0.58, base],
                   fill=(120, 100, 80))
    draw.rectangle([x, base, x + w, y + h], fill=(180, 170, 148))


def paint_jet(draw, x, y, w, h):
    _sky_bands(draw, x, y, w, h, [SKY, (150, 200, 235)])
    draw.ellipse([x + w * 0.30, y + h * 0.42, x + w * 0.52, y + h * 0.70],
                 fill=(250, 130, 20))
    draw.ellipse([x + w * 0.36, y + h * 0.48, x + w * 0.46, y + h * 0.62],
                 fill=(250, 205, 60))
    jet_y = y + h * 0.34
    draw.polygon([(x + w * 0.42, jet_y), (x + w * 0.86, jet_y + 6),
                  (x + w * 0.42, jet_y + 14)], fill=(52, 56, 66))
    draw.polygon([(x + w * 0.56, jet_y - 8), (x + w * 0.62, jet_y + 4),
                  (x + w * 0.52, jet_y + 4)], fill=(52, 56, 66))
    _cloud(draw, x + w * 0.84, y + h * 0.22, 18, 8, colour=(255, 255, 255))
    draw.rectangle([x, y + h * 0.80, x + w, y + h], fill=(120, 120, 118))


def paint_plane(draw, x, y, w, h):
    _sky_bands(draw, x, y, w, h, [SKY, (170, 210, 235)])
    _sun(draw, x + w * 0.84, y + h * 0.26, 13)
    _cloud(draw, x + w * 0.76, y + h * 0.18, 18, 8, colour=(255, 255, 255))
    cx, cy = x + w * 0.44, y + h * 0.48
    draw.ellipse([cx - 42, cy - 12, cx + 42, cy + 12], fill=WHITE)
    draw.polygon([(cx - 8, cy), (cx + 26, cy - 26), (cx + 34, cy - 18),
                  (cx + 10, cy + 6)], fill=(226, 226, 226))
    draw.polygon([(cx - 30, cy + 4), (cx - 44, cy + 22), (cx - 34, cy + 22),
                  (cx - 18, cy + 8)], fill=(226, 226, 226))
    for dx in (-24, -8, 8, 24):
        draw.polygon([(cx + dx - 4, cy - 4), (cx + dx, cy - 9),
                      (cx + dx + 4, cy - 4), (cx + dx, cy + 1)],
                     fill=(60, 90, 170))
    draw.rectangle([x, y + h * 0.82, x + w, y + h], fill=(140, 140, 138))


def paint_rocket(draw, x, y, w, h):
    _sky_bands(draw, x, y, w, h, [SKY, (170, 210, 235)])
    _cloud(draw, x + w * 0.82, y + h * 0.16, 16, 7, colour=(255, 255, 255))
    ground = y + h * 0.80
    draw.rectangle([x, ground, x + w, y + h], fill=(90, 160, 90))
    draw.rectangle([x + w * 0.08, y + h * 0.34, x + w * 0.16, ground],
                   fill=(120, 120, 122))
    cx = x + w * 0.58
    draw.polygon([(cx - 13, y + h * 0.26), (cx, y + h * 0.08),
                  (cx + 13, y + h * 0.26)], fill=(214, 48, 48))
    draw.rectangle([cx - 13, y + h * 0.26, cx + 13, y + h * 0.58],
                   fill=WHITE)
    draw.rectangle([cx - 13, y + h * 0.38, cx + 13, y + h * 0.48],
                   fill=(214, 48, 48))
    _flame(draw, cx, y + h * 0.60, 22, 22)
    for sx, sy, r in [(0.42, 0.68, 10), (0.74, 0.72, 12), (0.66, 0.78, 8)]:
        draw.ellipse([x + w * sx - r, y + h * sy - r, x + w * sx + r,
                      y + h * sy + r], fill=(240, 240, 238))


def paint_chart(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=WHITE)
    for gy in (0.25, 0.50, 0.75):
        draw.line([x + 6, y + h * gy, x + w - 6, y + h * gy],
                  fill=(226, 226, 226), width=1)
    pts = [(0.06, 0.30), (0.22, 0.38), (0.34, 0.34), (0.48, 0.52),
           (0.62, 0.56), (0.76, 0.72), (0.92, 0.86)]
    line = [(x + w * px, y + h * py) for px, py in pts]
    draw.line(line, fill=(200, 30, 30), width=3, joint="curve")
    draw.ellipse([line[-1][0] - 4, line[-1][1] - 4, line[-1][0] + 4,
                  line[-1][1] + 4], fill=(200, 30, 30))


def paint_satellite(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(14, 20, 48))
    for sx, sy in [(0.12, 0.18), (0.30, 0.10), (0.52, 0.22), (0.70, 0.12),
                   (0.88, 0.26), (0.22, 0.82), (0.64, 0.86), (0.92, 0.72)]:
        draw.ellipse([x + w * sx - 1, y + h * sy - 1, x + w * sx + 1,
                      y + h * sy + 1], fill=WHITE)
    cx, cy = x + w * 0.50, y + h * 0.52
    draw.rectangle([cx - 34, cy - 8, cx - 8, cy + 8], fill=(70, 110, 200))
    draw.rectangle([cx + 8, cy - 8, cx + 34, cy + 8], fill=(70, 110, 200))
    draw.rectangle([cx - 9, cy - 11, cx + 9, cy + 11], fill=(200, 200, 198))
    draw.ellipse([cx + 12, cy - 16, cx + 24, cy - 4], fill=(230, 230, 228))


def paint_tent(draw, x, y, w, h):
    _sky_bands(draw, x, y, w, h, [SKY, (170, 210, 235)])
    draw.rectangle([x, y + h * 0.70, x + w, y + h], fill=(120, 170, 100))
    draw.polygon([(x + w * 0.10, y + h * 0.70), (x + w * 0.50, y + h * 0.16),
                  (x + w * 0.90, y + h * 0.70)], fill=(245, 242, 230))
    draw.rectangle([x + w * 0.46, y + h * 0.34, x + w * 0.54, y + h * 0.54],
                   fill=RED)
    draw.rectangle([x + w * 0.40, y + h * 0.41, x + w * 0.60, y + h * 0.47],
                   fill=RED)


def paint_depot(draw, x, y, w, h):
    _sky_bands(draw, x, y, w, h, [SKY, (170, 210, 235)])
    _smoke(draw, x + w * 0.62, y + h * 0.40)
    ground = y + h * 0.74
    for tx in (0.10, 0.40, 0.70):
        draw.rounded_rectangle(
            [x + w * tx, ground - h * 0.34, x + w * (tx + 0.20), ground],
            radius=6, fill=(226, 226, 222))
        draw.ellipse([x + w * tx, ground - h * 0.40,
                      x + w * (tx + 0.20), ground - h * 0.28],
                     fill=(240, 240, 236))
    _flame(draw, x + w * 0.55, ground - h * 0.32, w * 0.30, h * 0.30)
    draw.rectangle([x, ground, x + w, y + h], fill=(110, 108, 106))


def paint_mine(draw, x, y, w, h):
    _sky_bands(draw, x, y, w, h, [SKY, (170, 210, 235)])
    draw.polygon([(x, y + h * 0.72), (x + w * 0.34, y + h * 0.18),
                  (x + w * 0.68, y + h * 0.72)], fill=(146, 110, 62))
    draw.polygon([(x + w * 0.52, y + h * 0.72), (x + w * 0.78, y + h * 0.34),
                  (x + w, y + h * 0.72)], fill=(120, 88, 50))
    draw.ellipse([x + w * 0.34, y + h * 0.44, x + w * 0.50, y + h * 0.66],
                 fill=(20, 16, 12))
    draw.ellipse([x + w * 0.76, y + h * 0.58, x + w * 0.88, y + h * 0.68],
                 fill=(232, 190, 60))
    draw.rectangle([x, y + h * 0.72, x + w, y + h], fill=(52, 110, 180))
    draw.line([x + w * 0.06, y + h * 0.82, x + w * 0.30, y + h * 0.82],
              fill=WHITE, width=2)


def paint_flags(draw, x, y, w, h):
    _sky_bands(draw, x, y, w, h, [SKY, (170, 210, 235)])
    draw.rectangle([x, y + h * 0.72, x + w, y + h], fill=(110, 165, 95))
    # Union Jack, simplified: blue field, white diagonals, red cross.
    ux, uy, uw, uh = x + w * 0.04, y + h * 0.14, w * 0.42, h * 0.52
    draw.rectangle([ux, uy, ux + uw, uy + uh], fill=(30, 60, 140))
    draw.line([ux, uy, ux + uw, uy + uh], fill=WHITE, width=6)
    draw.line([ux + uw, uy, ux, uy + uh], fill=WHITE, width=6)
    draw.line([ux + uw / 2, uy, ux + uw / 2, uy + uh], fill=(200, 30, 40),
              width=7)
    draw.line([ux, uy + uh / 2, ux + uw, uy + uh / 2], fill=(200, 30, 40),
              width=7)
    # EU flag: blue field with a ring of gold stars.
    ex, ey, ew, eh = x + w * 0.54, y + h * 0.14, w * 0.42, h * 0.52
    draw.rectangle([ex, ey, ex + ew, ey + eh], fill=(30, 50, 150))
    for i in range(8):
        ang = i * 45
        sx = ex + ew / 2 + (ew / 2 - 8) * 0.72 * _cos(ang)
        sy = ey + eh / 2 + (eh / 2 - 7) * 0.72 * _sin(ang)
        draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(250, 205, 30))


SCENE_PAINTERS = {
    "ship": paint_ship, "tanker": paint_tanker, "parade": paint_parade,
    "refinery": paint_refinery, "candles": paint_candles, "court": paint_court,
    "jet": paint_jet, "plane": paint_plane, "rocket": paint_rocket,
    "chart": paint_chart, "satellite": paint_satellite, "tent": paint_tent,
    "depot": paint_depot, "mine": paint_mine, "flags": paint_flags,
}

# ---------------------------------------------------------------------------
# Page sections.  Each function paints one band of the page, top to bottom.
# ---------------------------------------------------------------------------

def paint_masthead(draw):
    draw.rectangle([0, 0, PAGE_W, 28], fill=NAVY)
    draw.text((MARGIN + 4, 7), "THE WORLD IN ONE DAY", font=FONTS.masthead,
              fill=WHITE)
    right = ("40 STORIES \u00b7 7 REGIONS \u00b7 EVERY ONE DATED "
             "THURSDAY 26 NOVEMBER 2026")
    draw.text((RIGHT_EDGE - text_width(FONTS.masthead_small, right), 8),
              right, font=FONTS.masthead_small, fill=WHITE)


def paint_title_block(draw):
    centred(draw, PAGE_W // 2, 34, "Thursday 26 November 2026",
            FONTS.title, INK)
    centred(draw, PAGE_W // 2, 102,
            "US tariffs hit 14 partners \u00b7 Cairo tanker fire kills 31 "
            "\u00b7 Macy's 100th parade postponed",
            FONTS.subtitle, RED)
    draw.line([MARGIN, 128, RIGHT_EDGE, 128], fill=RULE, width=1)
    draw.line([MARGIN, 164, RIGHT_EDGE, 164], fill=RULE, width=1)


def paint_stats(draw):
    cells = split_row(CONTENT_W, len(STAT_CELLS), 0)
    for i, ((cx0, cw), (number, label)) in enumerate(zip(cells, STAT_CELLS)):
        if i:
            draw.line([MARGIN + cx0, 132, MARGIN + cx0, 160],
                      fill=RULE, width=1)
        mid = MARGIN + cx0 + cw // 2
        centred(draw, mid, 130, number, FONTS.stat_num, RED)
        centred(draw, mid, 152, label, FONTS.stat_label, SOFT_INK)


def paint_region_bar(draw):
    total = sum(count for _, count in REGION_TOTALS)
    widths = [CONTENT_W * count // total for _, count in REGION_TOTALS]
    # The two smallest segments need room for "TECH 2" / "WORLD 2", so
    # they get a minimum width taken from the two largest segments.
    for small in (len(widths) - 1, len(widths) - 2):
        if widths[small] < 56:
            need = 56 - widths[small]
            widths[small] = 56
            widths[0] -= need // 2 + need % 2
            widths[3] -= need // 2
    widths[-1] += CONTENT_W - sum(widths)
    x = MARGIN
    for (name, count), width in zip(REGION_TOTALS, widths):
        draw.rectangle([x, 166, x + width, 190], fill=REGION_FILL[name])
        centred(draw, x + width // 2, 172, "%s %d" % (name, count),
                FONTS.region, WHITE)
        x += width


def paint_hero(draw, story, x, y, w):
    # Picture, with an optional red stamp on the first one.
    draw.rectangle([x, y, x + w, y + 100], outline=INK, width=1)
    SCENE_PAINTERS[story["art"]](draw, x + 1, y + 1, w - 2, 98)
    if story["tag"]:
        red_tag(draw, x + w - 92, y + 6, story["tag"])
    # Black dateline strip.
    draw.rectangle([x, y + 100, x + w, y + 122], fill=BLACK)
    draw.text((x + 8, y + 105), story["place"] + " \u00b7 26 NOV",
              font=FONTS.dateline, fill=WHITE)
    # Text block on paper.
    draw.rectangle([x, y + 122, x + w, y + 224], fill=PAPER, outline=INK,
                   width=1)
    draw.text((x + 10, y + 130), story["kicker"], font=FONTS.kicker, fill=RED)
    number_badge(draw, x + w - 18, y + 140, story["n"], 11, FONTS.badge)
    lines = wrap_words(draw, story["head"], FONTS.hero_head, w - 20)
    cursor = y + 148
    for line in lines[:3]:
        draw.text((x + 10, cursor), line, font=FONTS.hero_head, fill=INK)
        cursor += 24
    deck_lines = wrap_words(draw, story["deck"], FONTS.deck, w - 20)
    for line in deck_lines[:2]:
        draw.text((x + 10, cursor + 2), line, font=FONTS.deck,
                  fill=SOFT_INK)
        cursor += 14


def paint_card(draw, story, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=PAPER, outline=INK, width=1)
    SCENE_PAINTERS[story["art"]](draw, x + 1, y + 1, w - 2, 59)
    red_tag(draw, x + 1, y + 1, story["tag"])
    lines = wrap_words(draw, story["head"], FONTS.card_head, w - 12)
    cursor = y + 66
    for line in lines[:3]:
        draw.text((x + 6, cursor), line, font=FONTS.card_head, fill=INK)
        cursor += 14
    # Dateline strip pinned to the bottom of the card.
    place_y = y + h - 15
    draw.text((x + 6, place_y), story["place"], font=FONTS.card_place,
              fill=REGION_FILL[story["region"]])
    number_badge(draw, x + w - 11, place_y + 6, story["n"], 9,
                 FONTS.badge_small)


def paint_picture_grid(draw):
    # Three leads in a row, then twelve cards in two rows of six.
    hero_cells = split_row(CONTENT_W, 3, 8)
    for (cx, cw), story in zip(hero_cells, LEAD_STORIES):
        paint_hero(draw, story, MARGIN + cx, 196, cw)
    card_cells = split_row(CONTENT_W, 6, 7)
    for row, top in enumerate((424, 552)):
        for (cx, cw), story in zip(card_cells,
                                   CARD_STORIES[row * 6:(row + 1) * 6]):
            paint_card(draw, story, MARGIN + cx, top, cw, 124)


# Rough continent outlines, in fractions of the map box.  They only need
# to read as a world map at a glance, with room for the numbered pins.
CONTINENTS = [
    # North America, with the east coast running down to the Caribbean.
    [(0.03, 0.16), (0.10, 0.08), (0.20, 0.10), (0.26, 0.06), (0.32, 0.12),
     (0.31, 0.20), (0.28, 0.30), (0.30, 0.40), (0.27, 0.48), (0.22, 0.44),
     (0.18, 0.36), (0.14, 0.40), (0.10, 0.44), (0.06, 0.34), (0.03, 0.26)],
    # Greenland.
    [(0.30, 0.03), (0.36, 0.02), (0.37, 0.07), (0.32, 0.09)],
    # South America.
    [(0.14, 0.48), (0.20, 0.46), (0.26, 0.52), (0.24, 0.66), (0.18, 0.78),
     (0.13, 0.66), (0.11, 0.54)],
    # Africa.
    [(0.44, 0.42), (0.52, 0.38), (0.60, 0.42), (0.62, 0.52), (0.56, 0.66),
     (0.50, 0.72), (0.46, 0.58), (0.42, 0.48)],
    # Eurasia, with India jutting down.
    [(0.46, 0.08), (0.60, 0.04), (0.78, 0.06), (0.92, 0.10), (0.96, 0.18),
     (0.88, 0.24), (0.82, 0.30), (0.76, 0.28), (0.74, 0.42), (0.70, 0.52),
     (0.66, 0.40), (0.62, 0.34), (0.56, 0.30), (0.50, 0.32), (0.46, 0.22)],
    # South-East Asia.
    [(0.74, 0.40), (0.78, 0.42), (0.80, 0.54), (0.76, 0.56), (0.73, 0.46)],
    # Indonesia.
    [(0.79, 0.60), (0.83, 0.59), (0.84, 0.63), (0.80, 0.64)],
    [(0.85, 0.58), (0.89, 0.57), (0.90, 0.61), (0.86, 0.62)],
    # Australia.
    [(0.82, 0.72), (0.90, 0.70), (0.94, 0.76), (0.88, 0.82), (0.82, 0.78)],
    # Britain and Japan, as specks.
    [(0.44, 0.13), (0.46, 0.12), (0.46, 0.17), (0.44, 0.18)],
    [(0.92, 0.28), (0.94, 0.27), (0.94, 0.33), (0.92, 0.34)],
]


def paint_map(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=OCEAN, outline=INK, width=1)
    for shape in CONTINENTS:
        pts = [(x + fx * w, y + fy * h) for fx, fy in shape]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    all_stories = {s["n"]: s for s in LEAD_STORIES + CARD_STORIES}
    for number, (fx, fy) in sorted(PIN_SPOTS.items()):
        story = all_stories[number]
        cx, cy = x + fx * w, y + fy * h
        colour = REGION_FILL[story["region"]]
        draw.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=colour,
                     outline=WHITE, width=1)
        label = str(number)
        lw = text_width(FONTS.pin, label)
        lh = FONTS.pin.getbbox(label)[3] - FONTS.pin.getbbox(label)[1]
        draw.text((cx - lw / 2, cy - lh / 2 - 1), label, font=FONTS.pin,
                  fill=WHITE)


def paint_story_list(draw, x, y):
    columns = [MORE_STORIES[:13], MORE_STORIES[13:]]
    for col_x, items in zip((x, x + 326), columns):
        cursor = y
        for number, region, text in items:
            draw.text((col_x, cursor), str(number), font=FONTS.list_num,
                      fill=REGION_FILL[region])
            num_w = text_width(FONTS.list_num, str(number))
            draw.text((col_x + num_w + 5, cursor), text,
                      font=FONTS.list_text, fill=INK)
            cursor += 16


def paint_bottom(draw):
    draw.text((MARGIN, 684), "WHERE IT HAPPENED", font=FONTS.section,
              fill=INK)
    draw.text((MARGIN, 702), "pins match story numbers",
              font=FONTS.section_note, fill=SOFT_INK)
    draw.text((348, 684), "ALSO ON THURSDAY 26 NOVEMBER",
              font=FONTS.section, fill=INK)
    paint_map(draw, MARGIN, 712, 308, 206)
    paint_story_list(draw, 348, 714)


def paint_date_check(draw):
    top, bottom = 928, 992
    draw.rectangle([MARGIN, top, RIGHT_EDGE, bottom], outline=RED, width=2)
    draw.rectangle([MARGIN, top, 148, bottom], fill=RED)
    label = "DATE CHECK"
    lw = text_width(FONTS.date_label, label)
    lh = (FONTS.date_label.getbbox(label)[3]
          - FONTS.date_label.getbbox(label)[1])
    draw.text((MARGIN + (124 - lw) / 2, (top + bottom - lh) / 2 - 1), label,
              font=FONTS.date_label, fill=WHITE)
    text_x, text_w = 156, 820
    for i, line in enumerate(DATE_CHECK_LINES):
        draw_justified(draw, text_x, 933 + i * 18, line, FONTS.date_text,
                       INK, text_w)


def paint_footer(draw):
    draw.text((MARGIN, 1001), FOOTER_LEFT, font=FONTS.footer, fill=INK)
    draw.text((RIGHT_EDGE - text_width(FONTS.footer_bold, FOOTER_RIGHT),
               1001), FOOTER_RIGHT, font=FONTS.footer_bold, fill=INK)


# ---------------------------------------------------------------------------
# Entry point.
# ---------------------------------------------------------------------------

def build_page():
    image = Image.new("RGB", (PAGE_W, PAGE_H), CREAM)
    draw = ImageDraw.Draw(image)
    paint_masthead(draw)
    paint_title_block(draw)
    paint_stats(draw)
    paint_region_bar(draw)
    paint_picture_grid(draw)
    paint_bottom(draw)
    paint_date_check(draw)
    paint_footer(draw)
    return image


def output_path():
    if len(sys.argv) > 1:
        return sys.argv[1]
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if out_dir:
        return os.path.join(out_dir, "entry.png")
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def main():
    image = build_page()
    path = output_path()
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    image.save(path, format="PNG")
    print("wrote %s (%d bytes)" % (path, os.path.getsize(path)))


if __name__ == "__main__":
    main()
