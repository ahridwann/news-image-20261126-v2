#!/usr/bin/env python3
"""Draw The Daily Globe — Thursday, 26 November 2026 (news-image-20261126 v2).

Build-time drawing script (PIL). The graded program is main.ts (Node 22
stdlib, copy-only); this script only produces entry.png during the build.
Deterministic: no randomness, no timestamps in the PNG.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (26, 26, 26)
RED = (176, 42, 30)
MUTED = (96, 90, 82)
RULE = (198, 192, 180)
LIGHT = (238, 233, 220)
TAN = (224, 214, 192)
SEA = (214, 226, 224)

FD = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def text_w(d, s, f):
    return d.textlength(s, font=f)


def wrap(d, text, f, max_w):
    """Greedy word wrap to pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, f, max_w, leading, fill=INK):
    """Draw wrapped text; returns y after the last line."""
    for line in wrap(d, text, f, max_w):
        d.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def vgrad(size, top, bottom):
    """Vertical gradient image."""
    w, h = size
    img = Image.new("RGB", size)
    px = img.load()
    for yy in range(h):
        t = yy / max(1, h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for xx in range(w):
            px[xx, yy] = c
    return img


def circle(d, cx, cy, r, fill, outline=None, width=1):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=outline, width=width)


def skyline(d, x0, y_base, widths, heights, fill):
    """Row of dark building rectangles."""
    x = x0
    for w, h in zip(widths, heights):
        d.rectangle([x, y_base - h, x + w, y_base], fill=fill)
        x += w


# ---------------------------------------------------------------- heroes
def hero_bangkok(size):
    """Bangchak refinery blast: dusk sky, refinery towers, full round fireball
    kept clear of the smoke column (smoke rises to the upper right)."""
    w, h = size
    img = vgrad((w, h), (58, 32, 22), (214, 122, 52)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # distant skyline + refinery towers (dark silhouettes)
    skyline(d, 0, h - 46, [26, 18, 34, 22, 30, 16, 28, 24, 30], [26, 40, 30, 52, 34, 44, 28, 48, 36], (38, 22, 16))
    # distillation tower + storage spheres
    d.rectangle([w - 78, h - 46 - 74, w - 62, h - 46], fill=(38, 22, 16))
    d.rectangle([w - 78, h - 46 - 74, w - 62, h - 46 - 62], fill=(52, 30, 20))
    circle(d, w - 120, h - 46 - 16, 15, (38, 22, 16))
    circle(d, w - 148, h - 46 - 12, 11, (38, 22, 16))
    # ground
    d.rectangle([0, h - 46, w, h], fill=(24, 14, 10))
    # fireball: full round ball, concentric rings, flames at its base only
    cx, cy, r = 118, h - 46 - 52, 46
    for rr, col in [(62, (226, 84, 30)), (52, (240, 122, 32)), (40, (248, 168, 44)),
                    (28, (252, 208, 90)), (16, (255, 236, 160))]:
        circle(d, cx, cy, rr, col)
    # flame tongues at the base of the ball (never above its centre)
    for fx, fh, fw in [(cx - 34, 26, 16), (cx - 12, 34, 18), (cx + 12, 28, 16), (cx + 30, 20, 12)]:
        d.polygon([(fx, cy + 30), (fx + fw // 2, cy + 30 - fh), (fx + fw, cy + 30)], fill=(240, 122, 32))
    # smoke column: grey puffs rising to the UPPER RIGHT, clear of the ball
    for sx, sy, sr, col in [(cx + 66, cy - 66, 22, (74, 66, 60)),
                            (cx + 92, cy - 92, 26, (88, 80, 74)),
                            (cx + 122, cy - 116, 30, (104, 96, 90)),
                            (cx + 156, cy - 136, 34, (120, 112, 106))]:
        circle(d, sx, sy, sr, col)
    # embers
    for ex, ey, er in [(70, 60, 3), (150, 44, 2), (196, 78, 3), (52, 96, 2), (230, 40, 2)]:
        circle(d, ex, ey, er, (255, 200, 90))
    return img


def hero_kuwait(size):
    """Kuwait drone strike: night sky, radar dish, drone silhouettes, flash."""
    w, h = size
    img = vgrad((w, h), (10, 14, 34), (38, 52, 84)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # stars
    for sx, sy in [(22, 18), (66, 34), (120, 12), (170, 28), (220, 16), (258, 40),
                   (300, 20), (40, 58), (150, 52), (196, 66), (280, 66), (96, 76)]:
        circle(d, sx, sy, 2, (235, 235, 220))
    # moon
    circle(d, 282, 44, 16, (232, 228, 205))
    circle(d, 276, 40, 14, (16, 20, 40))
    # horizon flash: concentric rings low on the horizon, left of centre
    fx, fy = 92, h - 52
    for rr, col in [(54, (200, 90, 30)), (40, (232, 130, 44)), (26, (250, 180, 80)),
                    (14, (255, 226, 150))]:
        circle(d, fx, fy, rr, col)
    # ground
    d.rectangle([0, h - 44, w, h], fill=(14, 12, 10))
    d.rectangle([0, h - 44, w, h - 40], fill=(120, 90, 50))
    # radar mast + dish (right side)
    mx = w - 84
    d.rectangle([mx - 3, h - 44 - 108, mx + 3, h - 44], fill=(20, 20, 18))
    d.pieslice([mx - 52, h - 44 - 158, mx + 52, h - 44 - 54], start=200, end=340, fill=(60, 62, 66))
    d.line([mx, h - 44 - 108, mx, h - 44 - 60], fill=(60, 62, 66), width=4)
    # drone silhouettes with red lights
    for dx, dy in [(60, 60), (150, 84), (216, 54)]:
        d.ellipse([dx - 16, dy - 3, dx + 16, dy + 3], fill=(8, 8, 10))
        d.line([dx - 22, dy, dx + 22, dy], fill=(8, 8, 10), width=3)
        circle(d, dx, dy, 3, (220, 40, 30))
    return img


def hero_ecb(size):
    """ECB's new chief: Frankfurt skyline, big euro mark, EU + Spain flags."""
    w, h = size
    img = vgrad((w, h), (168, 190, 208), (226, 232, 236)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # Frankfurt skyline: twin towers + pointed Commerzbank-style tower
    skyline(d, 0, h - 44, [30, 20, 36, 24, 30, 22, 34, 26, 30], [52, 78, 64, 92, 58, 84, 70, 96, 60], (52, 62, 74))
    d.polygon([(150, h - 44 - 96), (164, h - 44 - 128), (178, h - 44 - 96)], fill=(52, 62, 74))
    d.rectangle([0, h - 44, w, h], fill=(40, 48, 58))
    # big euro disc, upper centre
    cx, cy, r = w // 2, 74, 52
    circle(d, cx, cy, r, (176, 42, 30))
    circle(d, cx, cy, r, None, outline=(255, 255, 255), width=3)
    f = SERIF_B(64)
    d.text((cx, cy), "\u20ac", font=f, fill=(255, 255, 255), anchor="mm")
    # EU flag (left) + Spain flag (right), small, on the ground line
    d.rectangle([26, h - 44 - 26, 66, h - 44 - 6], fill=(0, 51, 153))
    for k in range(12):
        a = 2 * math.pi * k / 12 - math.pi / 2
        circle(d, 46 + int(13 * math.cos(a)), h - 44 - 16 + int(6 * math.sin(a)), 1, (255, 204, 0))
    d.rectangle([w - 66, h - 44 - 26, w - 26, h - 44 - 6], fill=(198, 12, 48))
    d.rectangle([w - 66, h - 44 - 20, w - 26, h - 44 - 12], fill=(255, 196, 0))
    return img


# ---------------------------------------------------------------- map
def load_land():
    with open("/tmp/land110.geojson") as fh:
        gj = json.load(fh)
    polys = []
    for feat in gj["features"]:
        geom = feat["geometry"]
        if geom["type"] == "Polygon":
            polys.append(geom["coordinates"])
        elif geom["type"] == "MultiPolygon":
            polys.extend(geom["coordinates"])
    return polys


def project(lon, lat, box):
    x0, y0, x1, y1 = box
    x = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    y = y0 + (90.0 - lat) / 150.0 * (y1 - y0)  # lat 90..-60
    return x, y


def draw_map(d, box, pins):
    """Equirectangular land map with numbered pins + leader-line labels.
    Returns list of (label, rect) for the geometry assertion."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=SEA)
    # graticule
    for lon in range(-150, 181, 30):
        gx, _ = project(lon, 0, box)
        d.line([(gx, y0), (gx, y1)], fill=(196, 208, 206))
    for lat in (60, 30, 0, -30):
        _, gy = project(0, lat, box)
        d.line([(x0, gy), (x1, gy)], fill=(196, 208, 206))
    # land
    for poly in load_land():
        for ring in poly:
            pts = [project(lon, lat, box) for lon, lat in ring
                   if -180 <= lon <= 180 and -60 <= lat <= 90]
            if len(pts) >= 3:
                d.polygon(pts, fill=TAN, outline=(120, 108, 88))
    d.rectangle(box, outline=INK, width=1)
    # pins + labels; label offsets chosen to fan out of crowded clusters
    f = SANS_B(10)
    placed = []
    for name, lon, lat, dx, dy in pins:
        px, py = project(lon, lat, box)
        lx, ly = px + dx, py + dy
        tw = d.textlength(name, font=f)
        rect = (lx - 2, ly - 1, lx + tw + 2, ly + 12)
        d.line([(px, py), (lx + tw / 2, ly + 12)], fill=MUTED, width=1)
        d.rectangle(rect, fill=PAPER)
        d.text((lx, ly), name, font=f, fill=INK)
        circle(d, px, py, 4, RED, outline=(255, 255, 255), width=1)
        placed.append((name, rect, (px, py)))
    # geometry assertion: no label rect covers any pin dot (other than its own
    # leader start) and no two label rects overlap
    for name, rect, (px, py) in placed:
        for name2, _, (qx, qy) in placed:
            if name2 == name:
                continue
            if rect[0] - 4 <= qx <= rect[2] + 4 and rect[1] - 4 <= qy <= rect[3] + 4:
                raise AssertionError(f"label {name} covers pin {name2}")
    for i, (n1, r1, _) in enumerate(placed):
        for n2, r2, _ in placed[i + 1:]:
            if not (r1[2] < r2[0] or r2[2] < r1[0] or r1[3] < r2[1] or r2[3] < r1[1]):
                raise AssertionError(f"labels overlap: {n1} vs {n2}")
    return placed


# ---------------------------------------------------------------- content
NUMBERS = [
    ("31", "KILLED IN CAIRO", "TANKER FIRE"),
    ("9", "HURT IN BANGKOK", "REFINERY BLAST"),
    ("2", "ITALIANS KILLED", "IN KUWAIT STRIKE"),
    ("12,000+", "EBOLA CASES", "IN DR CONGO"),
    ("800,000+", "WITHOUT POWER", "IN US STORMS"),
    ("50,183", "DOW HOLDS ABOVE", "50,000"),
]

HEROES = [
    ("FIRE IN BANGKOK",
     "Blast at Bangchak's Phra Khanong refinery injures nine and shuts the plant.",
     hero_bangkok),
    ("DRONES OVER KUWAIT",
     "Two Italian technicians killed as Iran is blamed; Tehran denies any role.",
     hero_kuwait),
    ("A NEW ECB CHIEF",
     "Pablo Hern\u00e1ndez de Cos picked to succeed Lagarde in February.",
     hero_ecb),
]

TIMELINE = [
    ("07:11", "Cairo toll confirmed at 31"),
    ("07:45", "Blast at Bangkok refinery"),
    ("10:12", "Bangchak shuts all units"),
    ("17:48", "ECB picks de Cos"),
    ("18:29", "Bissau vote delayed to 2028"),
]

PINS = [
    ("New York", -74.0, 40.7, -8, -22),
    ("Detroit", -83.0, 42.3, -64, 6),
    ("Madrid", -3.7, 40.42, -58, 8),
    ("Brussels", 4.35, 50.85, 8, -18),
    ("Kyiv", 30.52, 50.45, -10, -34),
    ("Gaza", 34.47, 31.5, -52, -18),
    ("Cairo", 31.24, 30.06, -64, 14),
    ("Jazan", 42.55, 16.89, -8, 16),
    ("Kuwait City", 47.98, 29.38, 20, -24),
    ("Bunia", 30.25, 1.57, -52, 10),
    ("Bissau", -15.6, 11.86, -56, -6),
    ("Dhaka", 90.41, 23.81, -52, -8),
    ("Bangkok", 100.5, 13.75, 6, -20),
    ("Pyongyang", 125.75, 39.04, 10, -20),
]

GRID = [
    ("MIDDLE EAST", [
        ("Gaza strikes kill 9", "Hamas deputy minister among the dead; ceasefire strained"),
        ("Houthis hit Jazan refinery", "Nepali worker killed; Riyadh says 50 Houthi targets hit"),
        ("Judges: drop Netanyahu case", "Court urges end to the only bribery charge against PM"),
        ("Baghdad seizes Kurd oil", "Thousands protest in Erbil as troops move to borders"),
        ("Iran oil cash 'to hit zero'", "US blockade seen ending crude export revenue by mid-Dec"),
        ("Cairo fire kills 31", "Tanker crash on Ring Road; 21-year-old driver detained"),
    ]),
    ("EUROPE", [
        ("EU split over $49bn loan", "Budget summit fails; Ukraine talks resume 17 December"),
        ("UK calls up 100,000 veterans", "Reserve letters sent; Europe cites Russian sabotage"),
        ("Depardieu to stand trial", "Paris court orders rape trial over 2018 claim"),
        ("Spain votes Sunday", "Right favoured; final debate held on Thursday"),
        ("Greeks strike over prices", "15,000 march in Athens; ferries and flights hit"),
        ("UK\u2013EU treaties published", "Deal carries a 10-year termination clause"),
    ]),
    ("ASIA-PACIFIC", [
        ("Kim vows more atom arms", "Tactical nuclear deployment called 'urgent'"),
        ("First Pakistani in orbit", "Muhammad Zeeshan Ali boards China's Tiangong station"),
        ("Solomons pick Australia", "Treaty names Canberra top security partner"),
        ("Dhaka garment unrest", "140 factories shut as police fire tear gas"),
        ("Mine flood kills 13", "Illegal gold mine in Bogor; 13 more missing"),
        ("Hong Kong remembers 168", "A year on from the Wang Fuk Court fire"),
    ]),
    ("AFRICA", [
        ("Ebola passes 12,000", "About 5,900 dead in DR Congo; medics forced out"),
        ("Bissau vote put off to 2028", "Junta extends rule two years on coup anniversary"),
        ("Sudan drones kill 15", "Blue Nile strikes as WFP warns of food shortage"),
        ("HIV jab reaches Africa", "Twice-yearly lenacapavir arrives at lower cost"),
        ("Senegal get Cup back", "CAS restores Africa Cup title after walk-off row"),
        ("Nigeria seizes $220m meth", "Five Mexican suspects held in south-east raid"),
    ]),
    ("NORTH AMERICA", [
        ("Storms hit Thanksgiving", "800,000+ lose power; Macy's parade postponed"),
        ("Markets shut for holiday", "Dow held 50,183 after Wednesday's deep-V rally"),
        ("Bears stun Lions", "Williams to Odunze with 3 seconds left, 39\u201335"),
        ("Judge blocks birthright curb", "Second court halts Trump's narrower limits"),
        ("Huawei guilty of theft", "Brooklyn jury convicts on 10 of 12 counts"),
        ("\u00c1brego Garc\u00eda lands in Spain", "Arrives in Madrid after 20 months in court"),
    ]),
    ("WORLD", [
        ("US tariffs target 14", "Duties of up to 40% on China; EU and Japan object"),
        ("Nasdaq flirts with bear", "Nvidia off 3.9%; S&P warns on governance"),
        ("FCC clears 1m satellites", "SpaceX plan approved despite debris fears"),
        ("Hera sees asteroid crater", "Stadium-sized scar on Dimorphos, four years on"),
        ("Lille stun Bayern 2\u20131", "Liverpool cruise 3\u20130 at Club Brugge"),
        ("Brazil pulls envoy", "Ambassador withdrawn from Buenos Aires"),
    ]),
]


def section_header(d, x, y, text):
    f = SANS_B(12)
    d.text((x, y), text, font=f, fill=RED)
    d.line([(x, y + 17), (x + 200, y + 17)], fill=RED, width=2)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 24
    CW = W - 2 * MX  # 976

    # ---- masthead
    f = SERIF_B(46)
    d.text((W // 2, 18), "THE DAILY GLOBE", font=f, fill=INK, anchor="ma")
    f = SANS(15)
    d.text((W // 2, 70), "Thursday, 26 November 2026", font=f, fill=MUTED, anchor="ma")
    d.line([(MX, 94), (W - MX, 94)], fill=INK, width=2)
    d.line([(MX, 98), (W - MX, 98)], fill=INK, width=1)

    # ---- numbers strip (labels end well above the rule: v1 clipping bug)
    y0, y1 = 106, 162
    cell = CW / 6
    for i, (num, l1, l2) in enumerate(NUMBERS):
        cx = MX + cell * i + cell / 2
        d.text((cx, y0), num, font=SERIF_B(25), fill=RED, anchor="ma")
        d.text((cx, y0 + 30), l1, font=SANS_B(10), fill=INK, anchor="ma")
        d.text((cx, y0 + 42), l2, font=SANS_B(10), fill=INK, anchor="ma")
        if i:
            d.line([(MX + cell * i, y0 + 4), (MX + cell * i, y1 - 8)], fill=RULE, width=1)
    d.line([(MX, y1), (W - MX, y1)], fill=INK, width=1)

    # ---- heroes
    hy, hh, hw, gap = 170, 168, 320, 8
    for i, (head, sub, fn) in enumerate(HEROES):
        x = MX + i * (hw + gap)
        scene = fn((hw, hh))
        img.paste(scene, (x, hy))
        d.rectangle([x, hy, x + hw - 1, hy + hh - 1], outline=INK, width=1)
        cy = hy + hh + 6
        d.text((x, cy), head, font=SANS_B(13), fill=RED)
        draw_wrapped(d, x, cy + 17, sub, SANS(10), hw, 13, fill=INK)

    # ---- map + timeline
    my = 400
    section_header(d, MX, my, "THE WORLD AT A GLANCE")
    section_header(d, 644, my, "AROUND THE DAY \u00b7 UTC")
    map_box = (MX, 424, 624, 610)
    draw_map(d, map_box, PINS)
    ty = 428
    for t, text in TIMELINE:
        d.text((644, ty), t, font=SANS_B(12), fill=RED)
        draw_wrapped(d, 700, ty + 1, text, SANS(11), 300, 14)
        ty += 34
        if t != TIMELINE[-1][0]:
            d.line([(644, ty - 8), (1000, ty - 8)], fill=RULE, width=1)
    d.text((644, 600), "14 places, one day.", font=SERIF(11), fill=MUTED)

    # ---- grid
    gy = 622
    section_header(d, MX, gy, "THE DAY IN BRIEF")
    col_w, col_gap = 155, 8
    row_h, head_y = 48, 646
    for ci, (region, stories) in enumerate(GRID):
        x = MX + ci * (col_w + col_gap)
        d.text((x, head_y), region, font=SANS_B(11), fill=RED)
        d.line([(x, head_y + 15), (x + col_w, head_y + 15)], fill=RED, width=1)
        y = head_y + 20
        for head, detail in stories:
            draw_wrapped(d, x, y, head, SANS_B(11), col_w, 13)
            draw_wrapped(d, x, y + 25, detail, SANS(9), col_w, 11, fill=MUTED)
            y += row_h

    # ---- footer
    fy = 960
    d.line([(MX, fy), (W - MX, fy)], fill=INK, width=1)
    f = SANS_B(9)
    d.text((MX, fy + 5), "DATE CHECK \u2014 ", font=f, fill=RED)
    tw = d.textlength("DATE CHECK \u2014 ", font=f)
    footer = ("Every story here happened, or was first reported, on Thursday 26 November 2026. "
              "Tariffs were proposed on 25 Nov and reported on 26 Nov; Champions League ties were played "
              "on 25 Nov and reported on 26 Nov; US markets were closed on 26 Nov, so prices shown are "
              "Wednesday's close.")
    draw_wrapped(d, MX + tw, fy + 5, footer, SANS(9), CW - tw, 12, fill=MUTED)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG")
    size = os.path.getsize(out)
    assert img.size == (1024, 1024), img.size
    assert size <= 1048576, size
    print("saved", out, size, "bytes")
    return out


if __name__ == "__main__":
    main()
