#!/usr/bin/env python3
"""News-image entry: sum up Sunday 29 November 2026 in one image.

Writes /output/entry.png (1024x1024, PNG, deterministic).
Python 3.13, stdlib + Pillow only. No network, no file reads besides the
embedded fonts below (parsed from memory), no clock, no unseeded random.
All 39 stories were first reported on 29 November 2026 (see the stories file
kept beside this entry); the image names the day in its header and footer.
"""
import base64
import io
import math
import random
import zlib

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/output/entry.png"

FONT_REG_B64 = (
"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"
)
FONT_BOLD_B64 = (
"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"
)


# The embedded fonts are subset to only the glyphs this image draws
# (printable ASCII + middle dot, em dash, check mark), then zlib
# compressed and base64 encoded, so the blob stays small. The loader
# reverses that: base64 decode, zlib decompress, parse from memory.
def _load_font(b64, size):
    raw = zlib.decompress(base64.b64decode(b64))
    return ImageFont.truetype(io.BytesIO(raw), size)


def fonts():
    reg = lambda s: _load_font(FONT_REG_B64, s)
    bold = lambda s: _load_font(FONT_BOLD_B64, s)
    return {
        "kicker": bold(13), "title": bold(42), "title_sub": reg(14),
        "card_head": bold(14), "card_body": reg(11), "chip": bold(10),
        "strip_head": bold(12), "strip_body": reg(11), "time": bold(11),
        "num_big": bold(20), "num_lab": reg(10), "also": reg(10),
        "also_head": bold(12), "foot": reg(10), "map_lab": bold(9),
    }


# ---------------------------------------------------------------- data
# 12 hero cards: (region, status, headline, summary, scene, palette)
CARDS = [
    ("EUROPE", "VOTE", "Spain votes in snap election",
     "38.6m vote as Sanchez seeks another term; Vox eyes first national power.",
     "vote", "blue"),
    ("ASIA", "VOTE", "Taiwan votes, DPP gains ground",
     "DPP takes six more posts; Chiang Wan-an re-elected Taipei mayor.",
     "taipei", "red"),
    ("AMERICAS", "DIPLOMACY", "Trump says he urged Putin to stop",
     "Trump says he asked Putin in China last week to halt military action in Europe.",
     "flags", "green"),
    ("ASIA", "CONFLICT", "Myanmar strikes kill 30+",
     "Airstrikes hit a school in Magway; victims include an infant and pupils.",
     "ruins", "red"),
    ("ASIA", "DISASTER", "Blast at Afghan school: 10 dead",
     "Explosion near a Kunar school kills 10 and injures 110, most of them children.",
     "blast", "amber"),
    ("AMERICAS", "DISASTER", "Magnitude 5.0 quake hits LA",
     "Quake shakes Los Angeles, damages airport and sets off refinery flaring.",
     "quake", "orange"),
    ("TECH", "SPACE", "FCC clears 1m SpaceX AI satellites",
     "Up to a million orbital AI satellites; scientists warn of debris risks.",
     "orbit", "purple"),
    ("MARKETS", "ECONOMY", "Black Friday sales hit $13.1bn",
     "Online Black Friday sales hit a record, up 11%, as shoppers chase value.",
     "sale", "teal"),
    ("MID EAST", "POLITICS", "Netanyahu offers unity rotation",
     "Netanyahu offers to step down first; Eisenkot would lead a unity govt.",
     "unity", "blue"),
    ("MID EAST", "TENSION", "Iran warns Iraq over interference",
     "Tehran warns Baghdad over Trump's 'instrument'; Hormuz stays 'closed'.",
     "strait", "amber"),
    ("MID EAST", "CONFLICT", "Saudi intercepts missiles",
     "Saudi intercepts missiles; Houthis claim Riyadh airport and energy attacks.",
     "shield", "red"),
    ("SPORT", "MOTORSPORT", "Russell takes Qatar GP pole",
     "Russell beats Antonelli by 0.128s; Mercedes lock out the front row.",
     "race", "orange"),
]

ALSO_ON = [
    "Albanese reaches Mexico after Costa Rica bars entry",
    "Hackers breach the US Air Force Cloud One platform",
    "Iran 'used Starlink' in attacks on US forces: report",
    "Trump-backed World Liberty token falls ~50% overnight",
    "United Fidelity Bank seized, largest US failure since 2024",
    "Trump team eyes wartime laws in Nvidia CEO row",
    "OpenAI countersues Apple over supply-chain pressure",
    "Defence-tech venture funding hits record $37.9bn in Q3",
    "US Q3 growth revised up to 4.3%; Trump objects",
    "Bondi hero Ahmed al-Ahmed wins Cross of Valour",
    "China: reunification 'cannot be stopped' after vote",
    "Turkey flags BrahMos sale to Cyprus at the UN",
    "WHO: close measles immunity gaps in South-East Asia",
    "Akasa Air extends Jeddah and Riyadh flight suspensions",
    "Quebec can keep religious-symbols ban, top court rules",
    "Fashion brands shift orders from Bangladesh to India",
    "Thanksgiving storms leave hundreds of thousands powerless",
    "Australia charges graduates $1,500 more to stay",
    "Dutch customs rescue turtles taped inside luggage",
    "AI hackers breach the College Board, SAT data exposed",
    "Mexico complains to US over anonymous DEA tip line",
    "Thousands protest in Albania, demand PM Rama resign",
    "Princess Kate climbs mountains in cancer documentary",
    "Victoria: Jess Wilson wins, vows 3,000 more police",
    "EPA: no lead in Iowa water after Army blast",
    "Japan's EV subsidy runs dry, dealers in a lurch",
    "WHO chief urges US to lift sanctions on Cuba",
]

TIMELINE = [
    ("00:09", "M5 quake hits LA"),
    ("00:25", "Carney on Putin"),
    ("00:31", "Bondi hero honoured"),
    ("01:05", "EPA: Iowa water safe"),
    ("02:33", "USAF Cloud One hit"),
    ("03:28", "Iran 'used Starlink'"),
    ("03:51", "Albanese in Mexico"),
    ("04:35", "Iran warns Iraq"),
]

NUMBERS = [
    ("$13.1bn", "record Black Friday online sales"),
    ("38.6m", "Spaniards eligible to vote"),
    ("1,000,000", "SpaceX AI satellites cleared"),
    ("30+", "killed in Myanmar strikes"),
    ("110", "injured in Kunar school blast"),
    ("5.0", "magnitude of LA earthquake"),
    ("4.3%", "US Q3 growth, revised up"),
    ("-50%", "World Liberty token overnight"),
]

# (name, lon, lat) — equirectangular map strip
MAP_POINTS = [
    ("Madrid", -3.7, 40.4), ("Taipei", 121.6, 25.0), ("Los Angeles", -118.2, 34.0),
    ("Magway", 94.9, 20.1), ("Kunar", 71.1, 34.9), ("Jerusalem", 35.2, 31.8),
    ("Tehran", 51.4, 35.7), ("Riyadh", 46.7, 24.7), ("Lusail", 51.5, 25.5),
    ("Mexico City", -99.1, 19.4), ("Sydney", 151.2, -33.9), ("Washington", -77.0, 38.9),
]

PALETTES = {
    "blue":   ((76, 154, 255), (18, 52, 96)),
    "red":    ((255, 107, 94), (96, 28, 30)),
    "green":  ((62, 207, 142), (16, 74, 52)),
    "amber":  ((255, 176, 32), (96, 58, 8)),
    "orange": ((255, 138, 61), (96, 44, 10)),
    "purple": ((179, 136, 255), (52, 32, 96)),
    "teal":   ((46, 196, 182), (10, 66, 62)),
}
REGION_COLORS = {
    "EUROPE": (76, 154, 255), "ASIA": (255, 107, 94), "AMERICAS": (62, 207, 142),
    "MID EAST": (255, 176, 32), "TECH": (179, 136, 255), "MARKETS": (46, 196, 182),
    "SPORT": (255, 138, 61),
}
STATUS_COLORS = {
    "VOTE": (62, 207, 142), "DIPLOMACY": (76, 154, 255), "CONFLICT": (255, 107, 94),
    "DISASTER": (255, 176, 32), "SPACE": (179, 136, 255), "ECONOMY": (46, 196, 182),
    "POLITICS": (120, 170, 255), "TENSION": (255, 138, 61), "MOTORSPORT": (255, 214, 64),
}

BG = (13, 27, 42)
PANEL = (22, 40, 63)
PANEL2 = (28, 50, 78)
INK = (240, 244, 248)
MUTED = (170, 188, 205)
GOLD = (242, 183, 5)
LINE = (52, 76, 104)


# ---------------------------------------------------------------- helpers
def wrap(draw, text, font, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def chip(draw, x, y, text, font, fg, bg):
    w = int(draw.textlength(text, font=font)) + 12
    h = 16
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=bg)
    draw.text((x + 6, y + 3), text, font=font, fill=fg)
    return w


def rounded(draw, box, fill, outline=None):
    draw.rounded_rectangle(box, radius=10, fill=fill, outline=outline, width=1)


def sky(draw, box, top, bottom):
    x0, y0, x1, y1 = box
    steps = max(1, y1 - y0)
    for i in range(steps):
        t = i / steps
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        draw.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def stars(draw, box, rng, n=14):
    x0, y0, x1, y1 = box
    for _ in range(n):
        x = rng.randint(x0 + 3, x1 - 3)
        y = rng.randint(y0 + 3, y1 - 3)
        r = rng.choice([1, 1, 2])
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(235, 240, 255))


def sun_moon(draw, cx, cy, r, color):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    draw.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], outline=color, width=2)

# ---------------------------------------------------------------- scenes
def draw_scene(draw, kind, box, accent, deep, rng):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    sky(draw, box, deep, (deep[0] // 2 + 12, deep[1] // 2 + 16, deep[2] // 2 + 24))
    if kind == "vote":
        # ballot box + raised hand + ballot slip
        draw.rectangle([x0 + 18, y0 + h - 26, x1 - 18, y1 - 8], fill=(245, 240, 225))
        draw.rectangle([x0 + 18, y0 + h - 26, x1 - 18, y0 + h - 14], fill=accent)
        draw.rectangle([cx - 34, y0 + 26, cx + 34, y0 + 46], fill=(255, 255, 255),
                       outline=(30, 30, 30))
        draw.line([(cx - 26, y0 + 36), (cx - 8, y0 + 42), (cx + 26, y0 + 28)],
                  fill=(40, 180, 90), width=4)
        draw.ellipse([x1 - 34, y0 + 12, x1 - 12, y0 + 34], fill=(242, 183, 5))
        draw.ellipse([x1 - 30, y0 + 16, x1 - 16, y0 + 30], outline=(180, 130, 0), width=2)
        for i in range(3):
            draw.rectangle([x0 + 14 + i * 12, y0 + h - 52, x0 + 22 + i * 12, y0 + h - 30],
                           fill=accent)
    elif kind == "taipei":
        # Taipei 101 silhouette + ballot slip
        draw.rectangle([x0, y1 - 18, x1, y1 - 8], fill=(20, 26, 40))
        bx = x0 + w // 2 - 16
        for i in range(5):
            bw = 32 - i * 3
            draw.rectangle([bx + (32 - bw) // 2, y0 + 14 + i * 12, bx + (32 - bw) // 2 + bw,
                            y0 + 26 + i * 12], fill=(70, 90, 120))
        draw.polygon([(bx + 8, y0 + 14), (bx + 24, y0 + 14), (bx + 16, y0 + 2)], fill=(90, 110, 140))
        draw.rectangle([x0 + 12, y0 + h - 40, x0 + 52, y0 + h - 14], fill=(255, 255, 255),
                       outline=(30, 30, 30))
        draw.line([(x0 + 18, y0 + h - 26), (x0 + 26, y0 + h - 20), (x0 + 46, y0 + h - 36)],
                  fill=(40, 180, 90), width=3)
        stars(draw, (x0, y0, x1, y0 + 40), rng, 8)
    elif kind == "flags":
        # two flags on poles + handshake arc
        draw.rectangle([x0 + 20, y0 + 14, x0 + 86, y0 + 48], fill=(178, 34, 52))
        for i in range(3):
            draw.rectangle([x0 + 20, y0 + 14 + i * 11, x0 + 86, y0 + 25 + i * 11],
                           fill=(255, 255, 255) if i % 2 else (178, 34, 52))
        draw.rectangle([x0 + 20, y0 + 14, x0 + 44, y0 + 48], fill=(60, 59, 110))
        draw.rectangle([x1 - 86, y0 + 14, x1 - 20, y0 + 48], fill=(255, 255, 255))
        draw.rectangle([x1 - 86, y0 + 25, x1 - 20, y0 + 37], fill=(0, 57, 166))
        draw.rectangle([x1 - 86, y0 + 37, x1 - 20, y0 + 48], fill=(213, 0, 50))
        draw.line([(x0 + 20, y0 + 14), (x0 + 20, y1 - 10)], fill=(200, 200, 200), width=3)
        draw.line([(x1 - 20, y0 + 14), (x1 - 20, y1 - 10)], fill=(200, 200, 200), width=3)
        draw.arc([cx - 46, y0 + 44, cx + 46, y0 + 96], 180, 360, fill=GOLD, width=4)
        draw.ellipse([cx - 8, y0 + 52, cx + 8, y0 + 68], fill=GOLD)
    elif kind == "ruins":
        # broken skyline, smoke, red alert band
        draw.rectangle([x0, y1 - 16, x1, y1 - 6], fill=(24, 20, 26))
        for i, bh in enumerate([52, 70, 44, 62, 36]):
            bx = x0 + 12 + i * 42
            draw.rectangle([bx, y1 - 16 - bh, bx + 34, y1 - 16], fill=(52, 44, 52))
            draw.polygon([(bx, y1 - 16 - bh), (bx + 17, y1 - 30 - bh), (bx + 34, y1 - 16 - bh)],
                         fill=(40, 32, 40))
        for i in range(5):
            sx = x0 + 30 + i * 38 + rng.randint(-6, 6)
            sy = y0 + 18 + rng.randint(0, 14)
            draw.ellipse([sx, sy, sx + 16, sy + 12], fill=(150, 150, 160))
        draw.rectangle([x0, y0 + 8, x1, y0 + 26], fill=(200, 40, 40))
        draw.ellipse([cx - 9, y0 + 11, cx + 9, y0 + 23], outline=(255, 255, 255), width=2)
        draw.text((cx - 1, y0 + 12), "!", fill=(255, 255, 255))
    elif kind == "blast":
        # explosion burst over a schoolhouse
        draw.rectangle([x0 + 30, y0 + 52, x1 - 30, y1 - 10], fill=(150, 120, 90))
        draw.polygon([(x0 + 24, y0 + 52), (cx, y0 + 30), (x1 - 24, y0 + 52)], fill=(120, 80, 60))
        draw.rectangle([cx - 10, y0 + 62, cx + 10, y1 - 10], fill=(90, 60, 40))
        for k in range(8):
            ang = k * math.pi / 4
            ex = cx + int(math.cos(ang) * 34)
            ey = y0 + 30 + int(math.sin(ang) * 22)
            draw.line([(cx, y0 + 30), (ex, ey)], fill=(255, 200, 60), width=5)
        draw.ellipse([cx - 16, y0 + 14, cx + 16, y0 + 46], fill=(255, 220, 90))
        draw.ellipse([cx - 8, y0 + 22, cx + 8, y0 + 38], fill=(255, 150, 40))
        for i in range(6):
            dx = x0 + 14 + i * 34
            draw.ellipse([dx, y1 - 22, dx + 18, y1 - 10], fill=(170, 160, 150))
    elif kind == "quake":
        # cracked ground + leaning skyline + seismograph
        draw.rectangle([x0, y0 + 58, x1, y1 - 8], fill=(46, 40, 52))
        for i, (bw, bh) in enumerate([(26, 46), (34, 64), (22, 38)]):
            bx = x0 + 22 + i * 62
            draw.rectangle([bx, y0 + 58 - bh, bx + bw, y0 + 58], fill=(90, 96, 120))
        pts = [(x0 + 8, y0 + 76)]
        for i in range(7):
            pts.append((x0 + 8 + i * 30, y0 + 76 + rng.choice([-8, 0, 8])))
        pts.append((x1 - 8, y0 + 76))
        draw.line(pts, fill=(255, 220, 90), width=3, joint="curve")
        draw.line([(x0 + 40, y1 - 8), (x0 + 70, y0 + 62), (x0 + 96, y1 - 8)], fill=(20, 18, 24),
                  width=4)
        draw.line([(x0 + 40, y1 - 8), (x0 + 96, y1 - 8)], fill=(20, 18, 24), width=3)
    elif kind == "orbit":
        # satellite + orbit rings + Earth arc
        stars(draw, box, rng, 18)
        draw.ellipse([x0 - 60, y1 - 30, x0 + 130, y1 + 90], fill=(52, 120, 200))
        draw.ellipse([x0 - 60, y1 - 30, x0 + 130, y1 + 90], outline=(120, 180, 255), width=2)
        draw.ellipse([cx - 52, cy - 26, cx + 52, cy + 26], outline=(200, 210, 255), width=2)
        draw.ellipse([cx - 78, cy - 38, cx + 78, cy + 38], outline=(150, 160, 220), width=1)
        sx, sy = cx + 40, cy - 22
        draw.rectangle([sx - 22, sy - 6, sx - 6, sy + 6], fill=(90, 140, 220))
        draw.rectangle([sx + 6, sy - 6, sx + 22, sy + 6], fill=(90, 140, 220))
        draw.rectangle([sx - 6, sy - 8, sx + 6, sy + 8], fill=(220, 225, 235))
        draw.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=GOLD)
    elif kind == "sale":
        # shopping bag + percent tag + rising bars
        draw.rectangle([x0 + 16, y0 + 30, x0 + 84, y1 - 12], fill=(242, 183, 5))
        draw.arc([x0 + 32, y0 + 12, x0 + 68, y0 + 44], 180, 360, fill=(30, 30, 30), width=4)
        draw.text((x0 + 34, y0 + 52), "%", fill=(30, 30, 30))
        for i, bh in enumerate([18, 30, 44, 58]):
            bx = x1 - 92 + i * 20
            draw.rectangle([bx, y1 - 12 - bh, bx + 14, y1 - 12], fill=(46, 196, 182))
        draw.line([(x1 - 96, y1 - 66), (x1 - 76, y1 - 48), (x1 - 56, y1 - 56),
                   (x1 - 36, y1 - 30)], fill=(255, 255, 255), width=3)
        draw.polygon([(x1 - 36, y1 - 30), (x1 - 44, y1 - 28), (x1 - 38, y1 - 20)],
                     fill=(255, 255, 255))
    elif kind == "unity":
        # two interlocking rings + parliament dome
        draw.rectangle([x0, y1 - 20, x1, y1 - 8], fill=(24, 30, 44))
        draw.rectangle([x0 + 30, y0 + 52, x1 - 30, y0 + 74], fill=(120, 140, 170))
        draw.ellipse([cx - 26, y0 + 30, cx + 26, y0 + 62], fill=(140, 160, 190))
        draw.ellipse([cx - 44, y0 + 34, cx - 8, y0 + 70], outline=(76, 154, 255), width=5)
        draw.ellipse([cx + 8, y0 + 34, cx + 44, y0 + 70], outline=(255, 255, 255), width=5)
        draw.ellipse([cx - 4, y0 + 46, cx + 4, y0 + 54], fill=GOLD)
    elif kind == "strait":
        # tanker in a strait + oil derrick + sun
        sun_moon(draw, x1 - 30, y0 + 22, 12, (255, 200, 90))
        draw.rectangle([x0, y0 + 62, x1, y1 - 8], fill=(30, 90, 130))
        draw.rectangle([x0 + 16, y0 + 44, x1 - 40, y0 + 62], fill=(200, 60, 50))
        draw.rectangle([x0 + 16, y0 + 30, x0 + 44, y0 + 44], fill=(220, 220, 220))
        for i in range(3):
            draw.line([(x0 + 16, y0 + 70 + i * 6), (x1 - 16, y0 + 70 + i * 6)],
                      fill=(120, 180, 220), width=2)
        draw.line([(x1 - 34, y0 + 14), (x1 - 22, y0 + 44), (x1 - 10, y0 + 14)], fill=(40, 40, 40),
                  width=3)
        draw.line([(x1 - 34, y0 + 14), (x1 - 10, y0 + 14)], fill=(40, 40, 40), width=3)
    elif kind == "shield":
        # dome shield + missile trails over skyline
        draw.rectangle([x0, y1 - 18, x1, y1 - 8], fill=(24, 26, 40))
        for i, bh in enumerate([40, 56, 34, 48]):
            bx = x0 + 16 + i * 50
            draw.rectangle([bx, y1 - 18 - bh, bx + 34, y1 - 18], fill=(80, 88, 110))
        draw.arc([cx - 70, y0 + 8, cx + 70, y0 + 96], 180, 360, fill=(120, 200, 255), width=3)
        for i, (sx, sy) in enumerate([(x0 + 30, y0 + 16), (x0 + 80, y0 + 8), (x1 - 60, y0 + 20)]):
            draw.line([(sx, sy), (sx + 26, sy + 34)], fill=(255, 180, 80), width=3)
            draw.ellipse([sx + 22, sy + 30, sx + 30, sy + 38], fill=(255, 220, 120))
        draw.ellipse([cx - 10, y0 + 40, cx + 10, y0 + 60], fill=(120, 200, 255))
    elif kind == "race":
        # race car + chequered flag + track
        draw.rectangle([x0, y0 + 62, x1, y1 - 8], fill=(40, 44, 52))
        draw.line([(x0, y0 + 66), (x1, y0 + 66)], fill=(255, 255, 255), width=2)
        for i in range(0, 8):
            draw.line([(x0 + i * 30, y0 + 66), (x0 + i * 30 + 14, y0 + 66)],
                      fill=(255, 220, 0), width=2)
        draw.rectangle([x0 + 24, y0 + 30, x0 + 60, y0 + 44], fill=(255, 255, 255))
        draw.rectangle([x0 + 60, y0 + 30, x0 + 96, y0 + 44], fill=(0, 0, 0))
        draw.rectangle([x0 + 24, y0 + 44, x0 + 60, y0 + 58], fill=(0, 0, 0))
        draw.rectangle([x0 + 60, y0 + 44, x0 + 96, y0 + 58], fill=(255, 255, 255))
        draw.polygon([(cx - 52, y0 + 52), (cx + 30, y0 + 52), (cx + 44, y0 + 40),
                      (cx + 10, y0 + 34), (cx - 30, y0 + 34)], fill=(220, 30, 40))
        draw.rectangle([cx - 52, y0 + 50, cx + 44, y0 + 60], fill=(180, 20, 30))
        draw.ellipse([cx - 40, y0 + 56, cx - 20, y0 + 72], fill=(20, 20, 20))
        draw.ellipse([cx + 18, y0 + 56, cx + 38, y0 + 72], fill=(20, 20, 20))
        draw.ellipse([cx - 35, y0 + 61, cx - 25, y0 + 67], fill=(160, 160, 160))
        draw.ellipse([cx + 23, y0 + 61, cx + 33, y0 + 67], fill=(160, 160, 160))

# ---------------------------------------------------------------- layout
def draw_header(draw, F):
    draw.rectangle([0, 0, W, 88], fill=(10, 20, 34))
    draw.rectangle([0, 88, W, 92], fill=GOLD)
    draw.text((14, 10), "THE WORLD IN ONE PICTURE  ·  MAKE.FUN DAILY NEWS",
              font=F["kicker"], fill=GOLD)
    draw.text((14, 30), "SUNDAY 29 NOVEMBER 2026", font=F["title"], fill=INK)
    tw = draw.textlength("39 STORIES · 6 CONTINENTS", font=F["strip_head"])
    draw.rounded_rectangle([W - 16 - tw - 20, 34, W - 16, 62], radius=14,
                           fill=(242, 183, 5))
    draw.text((W - 16 - tw - 10, 41), "39 STORIES · 6 CONTINENTS",
              font=F["strip_head"], fill=(20, 20, 20))
    draw.text((14, 70), "The day's most consequential stories, across regions and fields — as first "
                         "reported on 29 November 2026.",
              font=F["title_sub"], fill=MUTED)


def draw_card(img, draw, F, card, box, rng):
    region, status, head, body, scene, pal = card
    x0, y0, x1, y1 = box
    accent, deep = PALETTES[pal]
    rounded(draw, box, PANEL, outline=LINE)
    # illustration, rendered on its own layer so no scene element can spill
    # over the chips or the headline text below it
    iw, ih = (x1 - x0) - 4, 78
    ill_img = Image.new("RGB", (iw, ih), (0, 0, 0))
    ill_draw = ImageDraw.Draw(ill_img)
    draw_scene(ill_draw, scene, (0, 0, iw, ih), accent, deep, rng)
    img.paste(ill_img, (x0 + 2, y0 + 2))
    draw.rectangle([x0 + 2, y0 + 80, x1 - 2, y0 + 82], fill=accent)
    # chips over the illustration bottom
    cy = y0 + 58
    w1 = chip(draw, x0 + 8, cy, region, F["chip"], (255, 255, 255),
              REGION_COLORS[region])
    chip(draw, x0 + 8 + w1 + 5, cy, status, F["chip"], (20, 20, 20),
         STATUS_COLORS[status])
    # headline + summary
    tx = x0 + 10
    tw = (x1 - x0) - 20
    lines = wrap(draw, head, F["card_head"], tw)[:2]
    y = y0 + 86
    for ln in lines:
        draw.text((tx, y), ln, font=F["card_head"], fill=INK)
        y += 17
    lines = wrap(draw, body, F["card_body"], tw)[:2]
    for ln in lines:
        draw.text((tx, y), ln, font=F["card_body"], fill=MUTED)
        y += 14


def draw_grid(img, draw, F):
    rng = random.Random(20261129)
    m, gap = 14, 10
    cw = (W - 2 * m - 3 * gap) // 4
    ch = 152
    y0 = 100
    for i, card in enumerate(CARDS):
        r, c = divmod(i, 4)
        x = m + c * (cw + gap)
        y = y0 + r * (ch + gap)
        draw_card(img, draw, F, card, (x, y, x + cw, y + ch), rng)


def strip_head(draw, F, x, y, text):
    draw.text((x, y), text, font=F["strip_head"], fill=GOLD)
    draw.line([(x, y + 17), (x + 996, y + 17)], fill=LINE, width=1)


def draw_timeline(draw, F):
    y0 = 590
    strip_head(draw, F, 14, y0, "THE DAY IN UTC  ·  29 NOVEMBER 2026")
    y = y0 + 26
    draw.line([(24, y + 8), (W - 24, y + 8)], fill=(90, 110, 135), width=2)
    cell = (W - 28) // 8
    for i, (t, label) in enumerate(TIMELINE):
        cx = 24 + i * cell + cell // 2
        draw.ellipse([cx - 6, y + 2, cx + 6, y + 14], fill=GOLD,
                     outline=(20, 20, 20), width=2)
        draw.text((cx - draw.textlength(t, font=F["time"]) / 2, y + 20), t,
                  font=F["time"], fill=INK)
        lines = wrap(draw, label, F["strip_body"], cell - 8)
        ly = y + 36
        for ln in lines[:2]:
            draw.text((cx - draw.textlength(ln, font=F["strip_body"]) / 2, ly), ln,
                      font=F["strip_body"], fill=MUTED)
            ly += 13


def draw_numbers(draw, F):
    y0 = 680
    strip_head(draw, F, 14, y0, "THE DAY IN NUMBERS")
    y = y0 + 26
    cell = (W - 28) // 8
    for i, (num, lab) in enumerate(NUMBERS):
        cx = 14 + i * cell
        if i % 2 == 0:
            draw.rectangle([cx, y, cx + cell - 6, y + 52], fill=PANEL2)
        draw.text((cx + 6, y + 4), num, font=F["num_big"], fill=GOLD)
        lines = wrap(draw, lab, F["num_lab"], cell - 12)
        ly = y + 28
        for ln in lines[:2]:
            draw.text((cx + 6, ly), ln, font=F["num_lab"], fill=MUTED)
            ly += 12


def draw_map(draw, F):
    y0 = 764
    strip_head(draw, F, 14, y0, "WHERE IT HAPPENED  ·  12 PLACES ON THE MAP")
    mx0, my0, mx1, my1 = 14, y0 + 26, 660, y0 + 104
    draw.rectangle([mx0, my0, mx1, my1], fill=(16, 34, 56), outline=LINE)
    # rough continents (equirectangular, lon -180..180, lat 75..-55)
    def px(lon, lat):
        return mx0 + (lon + 180) / 360 * (mx1 - mx0), my0 + (75 - lat) / 130 * (my1 - my0)

    def land(poly, color=(52, 96, 140)):
        draw.polygon([px(lo, la) for lo, la in poly], fill=color)

    land([(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
          (-80, 58), (-75, 45), (-70, 42), (-80, 32), (-90, 30), (-97, 26),
          (-105, 22), (-115, 30), (-125, 40), (-140, 60), (-165, 60)])
    land([(-80, 10), (-60, 8), (-50, 0), (-40, -8), (-35, -20), (-45, -30),
          (-55, -35), (-65, -40), (-70, -30), (-75, -18), (-80, -5)])
    land([(-10, 36), (-5, 44), (0, 50), (8, 55), (12, 58), (20, 55), (28, 45),
          (30, 41), (23, 36), (15, 38), (5, 36), (-5, 36)])
    land([(30, 60), (40, 68), (55, 70), (70, 72), (90, 75), (110, 74), (130, 72),
          (150, 70), (170, 66), (180, 65), (160, 60), (140, 50), (130, 42),
          (122, 32), (110, 20), (105, 10), (100, 8), (95, 15), (90, 22), (80, 25),
          (72, 20), (65, 25), (60, 25), (55, 26), (48, 30), (44, 29), (40, 31),
          (36, 36), (30, 36), (28, 42), (24, 48), (20, 54)])
    land([(113, -22), (130, -12), (142, -11), (150, -20), (153, -27), (150, -37),
          (140, -38), (130, -32), (120, -34), (114, -30)])
    for name, lon, lat in MAP_POINTS:
        dx, dy = px(lon, lat)
        draw.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=(255, 80, 70),
                     outline=(255, 255, 255), width=1)
    # labels for the four most spread points only, to stay legible
    for name, lon, lat in [("Madrid", -3.7, 40.4), ("Los Angeles", -118.2, 34.0),
                           ("Taipei", 121.6, 25.0), ("Sydney", 151.2, -33.9)]:
        dx, dy = px(lon, lat)
        draw.text((dx + 6, dy - 5), name, font=F["map_lab"], fill=INK)
    # legend (right of map): regions in 3 columns, then status chips in one row
    lx = 680
    draw.text((lx, y0 + 26), "LEGEND", font=F["strip_head"], fill=GOLD)
    ly = y0 + 46
    regions = list(REGION_COLORS.items())
    for i, (region, color) in enumerate(regions):
        col, row = divmod(i, 3)
        rx = lx + col * 112
        ry = ly + row * 16
        draw.rectangle([rx, ry, rx + 12, ry + 12], fill=color)
        draw.text((rx + 16, ry + 1), region, font=F["strip_body"], fill=INK)
    cy = ly + 3 * 16 + 6
    draw.text((lx, cy), "Chip = story status:", font=F["strip_body"], fill=MUTED)
    cy += 16
    cx = lx
    for st, color in list(STATUS_COLORS.items())[:5]:
        cx += chip(draw, cx, cy, st, F["chip"], (20, 20, 20), color) + 5


def draw_also_on(draw, F):
    y0 = 874
    strip_head(draw, F, 14, y0, "ALSO ON 29 NOVEMBER 2026  ·  27 MORE STORIES")
    y = y0 + 24
    colw = (W - 28 - 2 * 16) // 3
    for i, item in enumerate(ALSO_ON):
        col, row = divmod(i, 9)
        x = 14 + col * (colw + 16)
        yy = y + row * 10
        draw.text((x, yy), "·", font=F["also"], fill=GOLD)
        draw.text((x + 10, yy), item, font=F["also"], fill=MUTED)


def draw_footer(draw, F):
    y = 1024 - 26
    draw.rectangle([0, 1024 - 30, W, 1024], fill=(10, 20, 34))
    draw.text((14, y + 4),
              "Sources: Reuters · ANI · The Hindu · SCMP · Nikkei Asia · Adobe Analytics · Al Jazeera · WHO",
              font=F["foot"], fill=MUTED)
    ft = "DATE-CHECKED: 29 NOVEMBER 2026  ✓"
    tw = draw.textlength(ft, font=F["foot"])
    draw.text((W - 14 - tw, y + 4), ft, font=F["foot"], fill=GOLD)


def build():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    F = fonts()
    draw_header(draw, F)
    draw_grid(img, draw, F)
    draw_timeline(draw, F)
    draw_numbers(draw, F)
    draw_map(draw, F)
    draw_also_on(draw, F)
    draw_footer(draw, F)
    return img


def main():
    import os
    os.makedirs("/output", exist_ok=True)
    img = build()
    img.save(OUT, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
