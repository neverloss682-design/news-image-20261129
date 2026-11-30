# draw.py — news-image-20261129: one image summing up world news of Sunday 29 Nov 2026.
# Written from scratch in this session. Renders entry.png (1024x1024) at build time.
# Template: evolved winner template (BEDAH-MENANG.md section 2, news-image):
#   40 stories / 10 regions / 22 fields, verification badge on EVERY card,
#   real chart inside hero 1, WHY IT MATTERS under each hero, full illustration
#   panels on secondaries, fully labelled region bar (asserted), recognisable
#   world map with numbered pins + pin-name legend, coloured numbered ALSO
#   chips with status badge per item, sidebar THE DAY IN NUMBERS.
# All stories happened or were first reported on Sunday 29 Nov 2026.
# Sources: Reuters, AP, BBC, Al Jazeera, France 24, The Guardian, Euronews,
#   Washington Post, Xinhua, Yonhap, Straits Times, RFI, The Hindu, PBS, FT.

import hashlib
import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# ---------------------------------------------------------------- fonts
def _font(bold, size, serif):
    cands = []
    if serif:
        cands = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf" % ("-Bold" if bold else ""),
            "/usr/share/fonts/truetype/liberation/LiberationSerif%s.ttf" % ("-Bold" if bold else ""),
        ]
    else:
        cands = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""),
            "/usr/share/fonts/truetype/liberation/LiberationSans%s.ttf" % ("-Bold" if bold else ""),
        ]
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def S(size, bold=True):   return _font(bold, size, True)    # serif
def SS(size, bold=False): return _font(bold, size, False)   # sans

# ---------------------------------------------------------------- colours
PAPER   = (247, 243, 234)
INK     = (26, 26, 26)
GREY    = (100, 100, 96)
LGREY   = (210, 205, 192)
RED     = (185, 28, 28)
DARKRED = (139, 26, 26)
BLACK   = (12, 12, 12)
WHITE   = (255, 255, 255)
SEA     = (198, 222, 235)
LAND    = (232, 220, 200)
LANDB   = (180, 164, 130)

REGION_COLORS = {
    "EUROPE":        (29, 78, 216),
    "MIDDLE EAST":   (180, 83, 9),
    "EAST ASIA":     (124, 58, 237),
    "SOUTH ASIA":    (5, 150, 105),
    "SE ASIA":       (13, 148, 136),
    "NORTH AMERICA": (220, 38, 38),
    "LATIN AMERICA": (234, 88, 12),
    "AFRICA":        (101, 163, 13),
    "OCEANIA":       (2, 132, 199),
    "WORLD":         (71, 85, 105),
}

BADGE_COLORS = {
    "CONFIRMED": (21, 128, 61),
    "REPORTED":  (180, 83, 9),
    "OFFICIAL":  (29, 78, 216),
    "CLAIM":     (185, 28, 28),
}

# ---------------------------------------------------------------- data
# (region, field, kicker, headline, body, banner, source, status)
HEROES = [
    ("EUROPE", "ELECTIONS", "MADRID · ELECTIONS",
     "Spain swings right: PP and Vox win majority; Sánchez concedes",
     "Sánchez conceded after the PP and Vox won a combined majority in Sunday's snap vote. Turnout hit a decades high.",
     "PP 134 · VOX 53 · 187 OF 350", "Reuters", "CONFIRMED",
     "WHY IT MATTERS: Far right joins government, first since Franco."),
    ("MIDDLE EAST", "GULF WAR", "STRAIT OF HORMUZ · GULF WAR",
     "Two tankers hit mines in Hormuz as US blockade holds",
     "Iran's Revolutionary Guards said two tankers struck mines; the US said it "
     "stopped a ship breaching its blockade of Iranian ports.",
     "2 TANKERS HIT · MINES IN HORMUZ", "Reuters / US CENTCOM", "REPORTED",
     "WHY IT MATTERS: Oil and gas via the busiest chokepoint at risk."),
    ("EUROPE", "UKRAINE WAR", "KYIV · UKRAINE WAR",
     "Russia claims 1,246 drones downed; strikes kill at least 10",
     "Strikes killed at least 10; a 14-year-old girl was pulled alive from rubble in Zaporizhzhia. Kyiv offers a front-line ceasefire.",
     "1,246 DRONES CLAIMED DOWN", "Associated Press", "CONFIRMED",
     "WHY IT MATTERS: Winter strikes on power and heat as talks stall."),
]

# (region, field, headline, banner, source, status)
SECONDARIES = [
    ("EAST ASIA", "ELECTIONS", "DPP doubles local wins to 10; voters back nuclear return",
     "DPP 5 → 10", "The Guardian", "CONFIRMED"),
    ("MIDDLE EAST", "POLITICS", "Netanyahu offers Eisenkot first turn as PM; talks end",
     "48 SEATS", "Al Jazeera", "CONFIRMED"),
    ("MIDDLE EAST", "GAZA", "Israel approves pilot Gaza stabilisation force",
     "PILOT FORCE", "France 24", "OFFICIAL"),
    ("SOUTH ASIA", "CONFLICT", "School blast in Kunar kills 10 pupils, 110 hurt",
     "10 DEAD · 110 HURT", "Associated Press", "CONFIRMED"),
    ("SE ASIA", "CIVIL WAR", "Myanmar airstrikes kill 60+, hit wedding and school",
     "60+ DEAD", "Al Jazeera", "REPORTED"),
    ("MIDDLE EAST", "DEFENCE", "Pakistan sends troops to Saudi Arabia",
     "1ST DEPLOYMENT", "PBS NewsHour", "CONFIRMED"),
    ("NORTH AMERICA", "TECHNOLOGY", "SpaceX denies Iran used Starlink in US attacks",
     "DENIED", "Washington Post", "REPORTED"),
    ("AFRICA", "HEALTH", "Ebola deaths pass 6,000 in Congo",
     "6,000+ DEAD", "Reuters", "OFFICIAL"),
    ("WORLD", "HEALTH", "Measles deaths hit historic low, WHO says",
     "60M LIVES SAVED", "World Health Org.", "OFFICIAL"),
    ("EUROPE", "SPORT", "France beat South Africa 40–34 to win Nations title",
     "40–34", "Reuters", "CONFIRMED"),
]

# (number, region, text-with-source, status)
ALSO = [
    (14, "MIDDLE EAST", "Iran rial hits 3,000,000 per dollar — BBC Persian", "CONFIRMED"),
    (15, "MIDDLE EAST", "Two Italians killed in alleged Iran drone hit — Reuters", "CLAIM"),
    (16, "EUROPE", "US forces repel six drones over UK airbase — FT", "REPORTED"),
    (17, "SE ASIA", "Philippines challenges Chinese survey ship — Reuters", "REPORTED"),
    (18, "EUROPE", "Zelenskyy: Kyiv ready for front-line ceasefire — AP", "OFFICIAL"),
    (19, "MIDDLE EAST", "MSF: strike kills two staff at Gaza clinic — UN News", "REPORTED"),
    (20, "MIDDLE EAST", "Eight nations urge Palestinian vote in early 2027 — RFI", "OFFICIAL"),
    (21, "AFRICA", "Sudan drones kill 14 civilians in W. Kordofan — The Hindu", "REPORTED"),
    (22, "SOUTH ASIA", "Bangladesh: 2 dead in pre-return clashes — The Hindu", "REPORTED"),
    (23, "SOUTH ASIA", "Balochistan: 11 coal miners abducted, killed — Al Jazeera", "REPORTED"),
    (24, "EUROPE", "Georgia: thousands rally for EU path — Euronews", "CONFIRMED"),
    (25, "EUROPE", "Estonia to close last Russia bus link on 1 Dec — France 24", "OFFICIAL"),
    (26, "EUROPE", "Swiss vote to ease arms exports, ban fireworks — BBC", "CONFIRMED"),
    (27, "EUROPE", "S&P cuts France outlook to negative — France 24", "CONFIRMED"),
    (28, "EUROPE", "Belgium halts Google AI data-centre build — BBC", "OFFICIAL"),
    (29, "OCEANIA", "Bondi hero gets Australia's top bravery honour — BBC", "CONFIRMED"),
    (30, "EAST ASIA", "Nvidia chips found at China site — Straits Times", "REPORTED"),
    (31, "EAST ASIA", "Binance hack blamed on N. Korea; $6.3bn taken — Yonhap", "REPORTED"),
    (32, "EAST ASIA", "China: reunification 'cannot be stopped' — Al Jazeera", "OFFICIAL"),
    (33, "EAST ASIA", "Shenzhou-23 undocks with Pakistani astronaut — Xinhua", "OFFICIAL"),
    (34, "NORTH AMERICA", "Hackers reach US Air Force Cloud One — Euronews", "REPORTED"),
    (35, "NORTH AMERICA", "OpenAI countersues Apple over trade secrets — BBC", "REPORTED"),
    (36, "NORTH AMERICA", "US builds ~10% of power lines needed — OilPrice", "REPORTED"),
    (37, "NORTH AMERICA", "M5.0 quake rattles L.A.; 100+ aftershocks — BBC", "CONFIRMED"),
    (38, "LATIN AMERICA", "El Niño floods hit Peru and Ecuador — The Guardian", "REPORTED"),
    (39, "LATIN AMERICA", "Honduras bus crash kills 9, hurts 28 — Reuters", "CONFIRMED"),
    (40, "LATIN AMERICA", "Costa Rica bars UN rapporteur Albanese — BBC", "CONFIRMED"),
]

UTC_SLOTS = [
    ("07:30", "101 OF 140 DOWNED"),
    ("08:06", "131 FRONT CLASHES"),
    ("11:55", "EBOLA TOPS 6,000"),
    ("14:13", "FUEL SITES HIT"),
    ("15:42", "SHENZHOU UNDOCKS"),
    ("18:55", "FRANCE WIN 40–34"),
    ("19:00", "SPAIN POLLS CLOSE"),
]

DAY_NUMBERS = [
    ("1,246", "Ukrainian drones Moscow says it downed overnight"),
    ("187", "seats for PP + Vox in Spain's 350-seat Congress"),
    ("10", "pupils killed in the Kunar school blast"),
    ("6,000+", "Ebola deaths in DR Congo, government data shows"),
    ("3,000,000", "rials to one US dollar in Iran, a record low"),
    ("7,434,677", "yes votes as Taiwan backs a return to nuclear power"),
]

REGION_COUNTS = {
    "EUROPE": 10, "MIDDLE EAST": 8, "EAST ASIA": 5, "SOUTH ASIA": 3,
    "SE ASIA": 2, "NORTH AMERICA": 5, "LATIN AMERICA": 3, "AFRICA": 2,
    "OCEANIA": 1, "WORLD": 1,
}

# (lon, lat, name) — pins must land on correct land
PINS = [
    (-3.7, 40.4, "Madrid"), (56.5, 26.8, "Hormuz"), (35.2, 47.8, "Zaporizhzhia"),
    (121.6, 25.0, "Taipei"), (35.2, 31.8, "Jerusalem"), (34.5, 31.5, "Gaza"),
    (71.1, 34.9, "Kunar"), (97.1, 19.8, "Mobye"), (39.2, 21.5, "Jeddah"),
    (25.0, 35.3, "Crete"), (29.2, -1.7, "E. Congo"), (-118.2, 34.0, "Los Angeles"),
    (-79.9, -2.2, "Guayaquil"),
]

# ---------------------------------------------------------------- audits
TOTAL = len(HEROES) + len(SECONDARIES) + len(ALSO)
assert TOTAL == 40, "story count %d != 40" % TOTAL
assert sum(REGION_COUNTS.values()) == 40, "region bar sums %d != 40" % sum(REGION_COUNTS.values())
assert len(REGION_COUNTS) == 10, "need 10 regions"
fields = set()
for h in HEROES: fields.add(h[1])
for s in SECONDARIES: fields.add(s[1])
FIELDS_ALSO = ["ECONOMY", "GULF WAR", "DEFENCE", "DIPLOMACY", "DIPLOMACY", "GAZA",
               "DIPLOMACY", "CIVIL WAR", "POLITICS", "CONFLICT", "PROTEST", "DIPLOMACY",
               "POLITICS", "ECONOMY", "TECHNOLOGY", "SOCIETY", "TECHNOLOGY", "CRIME",
               "DIPLOMACY", "SPACE", "CYBERSECURITY", "TECHNOLOGY", "ENERGY", "DISASTER",
               "CLIMATE", "DISASTER", "JUSTICE"]
fields |= set(FIELDS_ALSO)
assert 18 <= len(fields) <= 32, "field count %d outside 18-32" % len(fields)
# region counts must match the stories assigned above
from collections import Counter
rc = Counter()
for h in HEROES: rc[h[0]] += 1
for s in SECONDARIES: rc[s[0]] += 1
for (_, r, _, _) in ALSO: rc[r] += 1
assert dict(rc) == REGION_COUNTS, "region mismatch: %s vs %s" % (dict(rc), REGION_COUNTS)

# ---------------------------------------------------------------- helpers
def wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def badge(draw, x, y, status, font):
    label = status
    w = int(draw.textlength(label, font=font)) + 10
    h = 14
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=BADGE_COLORS[status])
    draw.text((x + 5, y + 2), label, font=font, fill=WHITE)
    return w

def badge_right(draw, right_x, y, status, font):
    # right-aligned inside the card: never overflows the card edge
    label = status
    w = int(draw.textlength(label, font=font)) + 10
    badge(draw, right_x - w, y, status, font)
    return w

def card_frame(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=1, fill=WHITE)

def banner(draw, x, y, w, text, font, fill=DARKRED):
    draw.rectangle([x, y, x + w, y + 18], fill=fill)
    tw = draw.textlength(text, font=font)
    draw.text((x + (w - tw) / 2, y + 3), text, font=font, fill=WHITE)

def explosion(draw, cx, cy, r, colour):
    import math
    pts = []
    for i in range(16):
        ang = math.pi * 2 * i / 16
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=colour)
    draw.ellipse([cx - r * 0.3, cy - r * 0.3, cx + r * 0.3, cy + r * 0.3], fill=(255, 220, 120))

# ---------------------------------------------------------------- illustrations
def hero_spain(draw, x, y, w, h):
    # Real chart: seats in Spain's 350-seat Congress + majority line at 176.
    draw.rectangle([x, y, x + w, y + h], fill=(30, 58, 95))
    draw.text((x + 8, y + 2), "SEATS IN CONGRESS — 350 TOTAL", font=SS(9, True), fill=(255, 220, 120))
    bars = [("PP", 134, (37, 99, 235)), ("PSOE", 115, (220, 38, 38)),
            ("VOX", 53, (22, 163, 74)), ("OTHERS", 48, (148, 163, 184))]
    bx, bw = x + 52, w - 66
    by = y + 15
    for i, (name, seats, col) in enumerate(bars):
        yy = by + i * 11
        draw.text((x + 6, yy - 1), name, font=SS(8, True), fill=WHITE)
        draw.rectangle([bx, yy, bx + bw * seats / 180.0, yy + 8], fill=col)
        draw.text((bx + bw * seats / 180.0 + 4, yy - 1), str(seats), font=SS(9, True), fill=WHITE)
    mx = bx + bw * 176.0 / 180.0
    draw.text((mx - 22, y + 2), "176", font=SS(8, True), fill=(255, 220, 120))
    draw.line([mx, y + 13, mx, by + 43], fill=(255, 220, 120), width=2)

def hero_hormuz(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(8, 47, 73))
    draw.rectangle([x, y, x + w, y + 26], fill=(251, 146, 60))
    draw.ellipse([x + w - 42, y + 4, x + w - 18, y + 28], fill=(255, 220, 120))
    # two tankers
    for tx, tw in ((x + 14, 120), (x + 168, 130)):
        ty = y + h - 34
        draw.rectangle([tx, ty - 16, tx + tw, ty + 2], fill=(15, 23, 42))
        draw.rectangle([tx + 8, ty - 30, tx + 34, ty - 16], fill=(100, 116, 139))
        draw.rectangle([tx + 44, ty - 26, tx + 70, ty - 16], fill=(148, 163, 184))
        draw.rectangle([tx + 80, ty - 22, tx + 108, ty - 16], fill=(100, 116, 139))
        draw.rectangle([tx, ty + 2, tx + tw, ty + 6], fill=(185, 28, 28))
    explosion(draw, x + 74, y + 52, 14, (249, 115, 22))
    explosion(draw, x + 250, y + 44, 10, (249, 115, 22))
    # naval mines in the water
    for mx, my in ((x + 130, y + h - 12), (x + 210, y + h - 9), (x + 300, y + h - 13)):
        draw.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=(30, 41, 59), outline=(255, 255, 255))
    draw.line([x + 10, y + h - 20, x + w - 10, y + h - 20], fill=(125, 211, 252), width=1)

def hero_ukraine(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(15, 23, 42))
    for sx, sy in ((x + 20, y + 10), (x + 90, y + 18), (x + 180, y + 8), (x + 260, y + 20),
                   (x + 300, y + 12), (x + 140, y + 26), (x + 220, y + 30)):
        draw.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    # city skyline
    base = y + h - 18
    for bx, bw, bh in ((x + 6, 26, 26), (x + 36, 18, 38), (x + 58, 30, 22), (x + 92, 16, 34),
                       (x + 112, 28, 26), (x + 144, 20, 40), (x + 168, 26, 24), (x + 198, 18, 36),
                       (x + 220, 30, 22), (x + 254, 22, 32), (x + 280, 30, 26)):
        draw.rectangle([bx, base - bh, bx + bw, base], fill=(30, 41, 59))
        for wy in range(base - bh + 5, base - 4, 8):
            draw.rectangle([bx + 4, wy, bx + 8, wy + 3], fill=(255, 220, 120))
    # drone swarm with trails
    for dx, dy in ((x + 60, y + 34), (x + 120, y + 26), (x + 200, y + 36), (x + 250, y + 28), (x + 160, y + 44)):
        draw.line([dx - 22, dy + 8, dx, dy], fill=(248, 113, 113), width=1)
        draw.ellipse([dx - 3, dy - 3, dx + 3, dy + 3], fill=(248, 113, 113))
        draw.line([dx - 7, dy, dx + 7, dy], fill=WHITE, width=1)
        draw.line([dx, dy - 7, dx, dy + 7], fill=WHITE, width=1)
    explosion(draw, x + 100, y + 58, 12, (249, 115, 22))
    explosion(draw, x + 230, y + 62, 9, (249, 115, 22))

HERO_ART = [hero_spain, hero_hormuz, hero_ukraine]

def sec_art(draw, idx, x, y, w, h):
    bg = [(30, 58, 95), (120, 53, 15), (12, 74, 110), (69, 26, 3), (20, 83, 45),
          (8, 47, 73), (15, 23, 42), (127, 29, 29), (6, 95, 70), (30, 41, 59)][idx]
    draw.rectangle([x, y, x + w, y + h], fill=bg)
    cx, cy = x + w // 2, y + h // 2
    if idx == 0:  # ballot box + nuclear tower
        draw.rectangle([x + 18, y + 12, x + 52, y + h - 8], fill=(255, 255, 255))
        draw.rectangle([x + 14, y + 8, x + 56, y + 14], fill=(220, 38, 38))
        draw.polygon([(x + 150, y + 6), (x + 168, y + 6), (x + 164, y + h - 8), (x + 154, y + h - 8)], fill=(203, 213, 225))
        draw.ellipse([x + 148, y + 2, x + 170, y + 10], fill=(148, 163, 184))
    elif idx == 1:  # parliament dome
        draw.rectangle([x + 60, y + 14, x + w - 60, y + h - 6], fill=(226, 232, 240))
        draw.pieslice([x + 70, y + 2, x + w - 70, y + 26], 180, 360, fill=(226, 232, 240))
        draw.rectangle([x + 78, y + 24, x + 86, y + h - 6], fill=(100, 116, 139))
        draw.rectangle([x + w - 86, y + 24, x + w - 78, y + h - 6], fill=(100, 116, 139))
    elif idx == 2:  # tent + medical cross
        draw.polygon([(x + 20, y + h - 6), (x + 90, y + 8), (x + 160, y + h - 6)], fill=(245, 245, 244))
        draw.rectangle([x + 148, y + 4, x + 170, y + 26], fill=(220, 38, 38))
        draw.text((x + 152, y + 5), "+", font=SS(16, True), fill=WHITE)
    elif idx == 3:  # school + blast
        draw.rectangle([x + 30, y + 12, x + 120, y + h - 6], fill=(254, 243, 199))
        draw.polygon([(x + 24, y + 12), (x + 75, y + 2), (x + 126, y + 12)], fill=(185, 28, 28))
        explosion(draw, x + 155, y + 14, 12, (249, 115, 22))
    elif idx == 4:  # mountains + jet
        draw.polygon([(x, y + h), (x + 60, y + 4), (x + 120, y + h)], fill=(51, 65, 85))
        draw.polygon([(x + 90, y + h), (x + 150, y + 10), (x + w, y + h)], fill=(71, 85, 105))
        draw.polygon([(x + 130, y + 12), (x + 160, y + 8), (x + 130, y + 16)], fill=(226, 232, 240))
    elif idx == 5:  # port cranes + flag
        draw.rectangle([x + 20, y + 18, x + 26, y + h - 6], fill=(203, 213, 225))
        draw.line([x + 20, y + 18, x + 90, y + 18], fill=(203, 213, 225), width=3)
        draw.line([x + 60, y + 18, x + 60, y + 30], fill=(203, 213, 225), width=2)
        draw.rectangle([x + 120, y + 8, x + 124, y + h - 6], fill=(226, 232, 240))
        draw.rectangle([x + 124, y + 8, x + 168, y + 22], fill=(0, 122, 61))
        draw.text((x + 130, y + 9), "★", font=SS(10, True), fill=WHITE)
    elif idx == 6:  # satellite + signal arcs
        draw.rectangle([x + 78, y + 12, x + 112, y + 26], fill=(226, 232, 240))
        draw.rectangle([x + 52, y + 16, x + 78, y + 22], fill=(37, 99, 235))
        draw.rectangle([x + 112, y + 16, x + 138, y + 22], fill=(37, 99, 235))
        for r in (8, 16, 24):
            draw.arc([cx - r, cy - r + 6, cx + r, cy + r + 6], 200, 340, fill=(125, 211, 252), width=2)
        draw.ellipse([x + 16, y + 6, x + 19, y + 9], fill=WHITE)
        draw.ellipse([x + 170, y + 10, x + 173, y + 13], fill=WHITE)
    elif idx == 7:  # virus + hospital
        for vx, vy, vr in ((x + 40, y + 14, 9), (x + 66, y + 26, 6), (x + 24, y + 28, 5)):
            draw.ellipse([vx - vr, vy - vr, vx + vr, vy + vr], fill=(220, 38, 38))
        draw.rectangle([x + 120, y + 8, x + 172, y + h - 6], fill=(255, 255, 255))
        draw.rectangle([x + 138, y + 12, x + 154, y + 28], fill=(220, 38, 38))
        draw.text((x + 142, y + 12), "+", font=SS(13, True), fill=WHITE)
    elif idx == 8:  # syringe + shield
        draw.polygon([(x + 40, y + 30), (x + 70, y + 8), (x + 82, y + 16), (x + 52, y + 38)], fill=(226, 232, 240))
        draw.line([x + 82, y + 16, x + 96, y + 26], fill=(226, 232, 240), width=2)
        draw.polygon([(x + 120, y + 6), (x + 160, y + 6), (x + 160, y + 26), (x + 140, y + h - 4), (x + 120, y + 26)], fill=(250, 204, 21))
        draw.text((x + 132, y + 12), "✓", font=SS(16, True), fill=(21, 128, 61))
    else:  # rugby ball + trophy
        draw.ellipse([x + 22, y + 10, x + 78, y + h - 8], fill=(255, 255, 255))
        draw.line([x + 30, y + 16, x + 70, y + h - 14], fill=(185, 28, 28), width=2)
        draw.polygon([(x + 130, y + 8), (x + 160, y + 8), (x + 156, y + 28), (x + 134, y + 28)], fill=(250, 204, 21))
        draw.rectangle([x + 140, y + 28, x + 150, y + h - 8], fill=(250, 204, 21))
        draw.rectangle([x + 128, y + h - 10, x + 162, y + h - 6], fill=(250, 204, 21))

# ---------------------------------------------------------------- world map
NA = [(-168,66),(-164,60),(-158,58),(-153,58),(-147,61),(-141,60),(-135,57),(-130,54),(-126,50),(-124,44),(-121,37),(-117,33),(-112,29),(-109,25),(-105,21),(-100,18),(-96,16),(-93,15),(-90,14),(-87,13),(-84,11),(-82,9),(-79,9),(-81,12),(-84,15),(-87,16),(-88,18),(-87,21),(-90,21),(-91,19),(-95,19),(-97,22),(-97,26),(-94,29),(-90,29),(-86,30),(-83,30),(-81,25),(-80,31),(-77,34),(-75,37),(-74,40),(-71,41),(-69,44),(-66,44),(-63,46),(-60,47),(-56,48),(-60,52),(-64,56),(-68,58),(-73,61),(-78,62),(-83,64),(-88,66),(-93,66),(-96,68),(-104,68),(-112,68),(-120,69),(-128,70),(-137,69),(-145,70),(-153,71),(-160,71),(-165,68),(-168,66)]
GREENLAND = [(-44,60),(-41,63),(-35,66),(-30,68),(-25,70),(-21,73),(-20,76),(-24,79),(-32,81),(-42,80),(-52,78),(-57,75),(-58,72),(-55,69),(-53,66),(-50,63),(-47,61),(-44,60)]
SA = [(-79,9),(-78,6),(-77,3),(-80,-2),(-81,-5),(-79,-9),(-76,-13),(-73,-17),(-70,-19),(-70,-24),(-70,-30),(-72,-35),(-73,-41),(-74,-46),(-74,-51),(-71,-54),(-67,-55),(-66,-50),(-65,-45),(-63,-40),(-59,-36),(-55,-34),(-51,-31),(-48,-27),(-43,-23),(-40,-20),(-38,-15),(-35,-9),(-35,-6),(-39,-3),(-42,-2),(-46,-1),(-50,0),(-52,3),(-55,6),(-59,8),(-62,9),(-66,10),(-69,11),(-72,12),(-76,9),(-79,9)]
AFRICA = [(-17,15),(-16,19),(-13,24),(-10,29),(-6,33),(-3,35),(0,36),(5,37),(10,37),(11,34),(15,32),(20,32),(25,31),(30,31),(32,31),(34,29),(36,26),(37,22),(39,19),(41,15),(43,12),(47,11),(51,10),(50,7),(47,4),(43,1),(41,-2),(40,-6),(39,-11),(37,-16),(35,-21),(33,-26),(30,-30),(27,-33),(22,-34),(19,-35),(17,-32),(15,-28),(13,-22),(12,-17),(13,-12),(11,-6),(9,-1),(9,4),(5,4),(0,5),(-5,5),(-8,4),(-12,8),(-15,11),(-17,15)]
EURASIA = [(-10,37),(-9,39),(-9,43),(-4,44),(-2,44),(-1,46),(-4,48),(-1,49),(1,51),(3,52),(6,54),(8,56),(8,58),(10,59),(6,58),(5,60),(6,62),(10,64),(13,66),(17,68),(21,70),(25,71),(29,71),(33,70),(37,69),(41,68),(45,68),(49,69),(53,69),(57,69),(61,69),(65,71),(69,72),(73,73),(77,73),(82,73),(87,74),(92,75),(97,76),(102,77),(107,76),(112,74),(117,73),(122,72),(127,72),(132,72),(137,72),(142,72),(147,71),(152,70),(156,69),(160,68),(163,66),(167,66),(171,67),(175,66),(178,65),(178,63),(174,61),(170,60),(165,60),(161,58),(158,54),(156,51),(152,58),(147,59),(143,55),(142,51),(141,47),(139,44),(135,43),(131,42),(128,39),(126,38),(123,39),(121,37),(120,34),(122,31),(121,28),(118,25),(114,22),(110,21),(108,19),(106,16),(104,10),(102,8),(100,7),(98,9),(96,13),(94,16),(92,21),(90,22),(88,22),(86,20),(83,18),(81,15),(80,13),(78,9),(76,10),(74,14),(73,18),(71,21),(69,22),(66,24),(64,25),(62,25),(59,25),(57,26),(55,26),(53,27),(51,28),(50,29),(48,30),(46,30),(44,29),(42,29),(40,28),(39,25),(38,22),(39,19),(41,15),(43,12),(45,13),(48,14),(51,15),(54,16),(57,19),(59,22),(58,24),(56,26),(54,26),(52,27),(50,28),(49,30),(48,30),(47,30),(44,29),(41,29),(38,29),(36,29),(35,31),(34,31),(33,34),(31,36),(28,36),(27,37),(25,37),(23,36),(22,37),(21,38),(19,40),(17,40),(15,44),(13,45),(11,44),(9,44),(7,44),(5,43),(3,42),(1,41),(-1,39),(-2,37),(-4,36),(-6,36),(-8,37),(-10,37)]
AUSTRALIA = [(114,-22),(113,-26),(114,-30),(115,-33),(118,-35),(122,-34),(126,-32),(129,-32),(132,-32),(134,-33),(136,-35),(138,-35),(140,-37),(143,-39),(146,-39),(149,-37),(150,-35),(152,-32),(153,-28),(153,-25),(151,-23),(149,-20),(146,-19),(143,-16),(142,-13),(142,-11),(139,-12),(137,-12),(135,-12),(133,-11),(131,-12),(129,-14),(127,-14),(124,-16),(121,-18),(118,-20),(115,-21),(114,-22)]
UK = [(-5,50),(-3,53),(-5,56),(-4,57),(-2,58),(0,57),(0,54),(1,52),(1,51),(-2,50),(-4,50),(-5,50)]
JAPAN = [(130,31),(131,32),(133,34),(135,34),(137,35),(139,35),(140,36),(141,38),(141,40),(142,42),(144,43),(145,44),(143,43),(142,41),(141,39),(140,37),(138,36),(136,35),(134,34),(132,33),(130,31)]
SUMATRA = [(95,5),(97,4),(99,2),(101,0),(103,-2),(105,-4),(106,-6),(104,-6),(102,-4),(100,-1),(98,2),(95,5)]
BORNEO = [(109,1),(110,2),(112,3),(114,4),(116,3),(118,1),(117,-1),(116,-3),(114,-4),(112,-3),(110,-2),(109,1)]
JAVA = [(105,-6),(107,-7),(110,-7),(113,-7),(114,-8),(113,-8),(110,-7),(107,-6),(105,-6)]
NEW_GUINEA = [(131,-1),(133,-2),(136,-2),(139,-3),(141,-3),(141,-6),(139,-8),(137,-8),(135,-6),(133,-4),(131,-1)]
MADAGASCAR = [(44,-16),(46,-15),(49,-15),(50,-17),(49,-20),(48,-23),(46,-25),(44,-25),(43,-22),(43,-19),(44,-16)]
NEW_ZEALAND = [(167,-45),(169,-43),(171,-42),(173,-41),(175,-38),(177,-38),(176,-40),(174,-42),(172,-43),(170,-44),(168,-46),(167,-45)]
TAIWAN = [(120,22),(121,22),(122,24),(122,25),(121,25),(120,23),(120,22)]
SRI_LANKA = [(80,6),(81,7),(81,9),(80,9),(79,7),(80,6)]
CONTINENTS = [NA, GREENLAND, SA, AFRICA, EURASIA, AUSTRALIA, UK, JAPAN,
              SUMATRA, BORNEO, JAVA, NEW_GUINEA, MADAGASCAR, NEW_ZEALAND,
              TAIWAN, SRI_LANKA]

# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    X0, CW = 14, 996

    # ---- top strip
    d.rectangle([X0, 10, X0 + CW, 34], fill=BLACK)
    d.text((X0 + 8, 15), "THE WORLD IN ONE DAY", font=SS(13, True), fill=WHITE)
    right = "40 STORIES · %d REGIONS · %d FIELDS · ALL FROM SUNDAY 29 NOVEMBER 2026" % (
        len(REGION_COUNTS), len(fields))
    d.text((X0 + CW - 8 - d.textlength(right, font=SS(11, True)), 16), right,
           font=SS(11, True), fill=WHITE)

    # ---- masthead: giant date
    mast = "Sunday 29 November 2026"
    mf = S(56, True)
    d.text(((W - d.textlength(mast, font=mf)) / 2, 40), mast, font=mf, fill=INK)
    d.line([X0, 108, X0 + CW, 108], fill=INK, width=2)

    # ---- red italic subhead: 3 hero teasers
    sub = "Spain swings right  ·  Two tankers hit in Hormuz  ·  1,246 drones over Ukraine"
    sf = S(15, False)
    d.text(((W - d.textlength(sub, font=sf)) / 2, 112), sub, font=sf, fill=RED)

    # ---- UTC strip: 7 slots, all real HH:MM
    y = 134
    d.rectangle([X0, y, X0 + CW, y + 22], outline=INK, width=1, fill=WHITE)
    slot_w = CW / len(UTC_SLOTS)
    for i, (t, label) in enumerate(UTC_SLOTS):
        sx = X0 + i * slot_w
        if i:
            d.line([sx, y + 3, sx, y + 19], fill=LGREY, width=1)
        d.text((sx + 6, y + 4), t, font=SS(10, True), fill=RED)
        d.text((sx + 40, y + 5), label, font=SS(8, True), fill=INK)

    # ---- 3 heroes
    hy, hh, hw, gap = 162, 190, 324, 12
    for i, h in enumerate(HEROES):
        region, field, kicker, headline, body, banner_txt, source, status, why = h
        x = X0 + i * (hw + gap)
        card_frame(d, x, hy, hw, hh)
        d.text((x + 8, hy + 6), kicker, font=SS(9, True), fill=REGION_COLORS[region])
        badge_right(d, x + hw - 6, hy + 5, status, SS(8, True))
        ay = hy + 20
        HERO_ART[i](d, x + 8, ay, hw - 16, 80)
        banner(d, x + 8, ay + 80 - 18, hw - 16, banner_txt, SS(10, True))
        hl = wrap(d, headline, S(15, True), hw - 16)
        yy = ay + 84
        for ln in hl[:2]:
            d.text((x + 8, yy), ln, font=S(15, True), fill=INK)
            yy += 17
        bl = wrap(d, body, SS(9, False), hw - 16)
        yy += 2
        for ln in bl[:2]:
            d.text((x + 8, yy), ln, font=SS(9, False), fill=INK)
            yy += 11
        d.text((x + 8, yy + 2), why, font=SS(8, True), fill=RED)
        d.text((x + 8, hy + hh - 12), "Source: " + source, font=SS(8, False), fill=GREY)

    # ---- 10 secondaries: 5 x 2, full illustration panel + banner inside
    sy, sh, sw = 358, 93, 192
    for i, s in enumerate(SECONDARIES):
        region, field, headline, banner_txt, source, status = s
        row, col = divmod(i, 5)
        x = X0 + col * 201
        y = sy + row * 99
        card_frame(d, x, y, sw, sh)
        sec_art(d, i, x + 1, y + 1, sw - 2, 42)
        banner(d, x + 1, y + 1 + 42 - 18, sw - 2, banner_txt, SS(10, True))
        badge_right(d, x + sw - 4, y + 4, status, SS(7, True))
        d.text((x + 6, y + 46), region, font=SS(7, True), fill=REGION_COLORS[region])
        hl = wrap(d, headline, SS(10, True), sw - 12)
        yy = y + 56
        for ln in hl[:2]:
            d.text((x + 6, yy), ln, font=SS(10, True), fill=INK)
            yy += 12
        d.text((x + 6, y + sh - 11), source, font=SS(7, False), fill=GREY)

    # ---- ALSO list: 3 columns, coloured numbered chips + status badge
    ay = 562
    d.text((X0, ay), "ALSO TODAY — THE REST OF THE DAY IN BRIEF", font=SS(11, True), fill=INK)
    d.line([X0, ay + 15, X0 + CW, ay + 15], fill=INK, width=1)
    col_w = CW / 3
    for i, (num, region, text, status) in enumerate(ALSO):
        col, row = divmod(i, 9)
        x = X0 + col * col_w
        y = ay + 20 + row * 12
        r = 6
        cx, cy = x + 7, y + 5
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=REGION_COLORS[region])
        num_txt = str(num)
        d.text((cx - d.textlength(num_txt, font=SS(7, True)) / 2, cy - 4),
               num_txt, font=SS(7, True), fill=WHITE)
        btxt = {"CONFIRMED": "CONF", "REPORTED": "REPT", "OFFICIAL": "OFFL", "CLAIM": "CLAIM"}[status]
        bw = d.textlength(btxt, font=SS(7, True)) + 6
        bx = x + col_w - bw - 4
        max_tw = bx - (x + 16) - 4
        shown = text
        while shown and d.textlength(shown, font=SS(8, False)) > max_tw:
            shown = shown[:len(shown) - 4] + "…"
        d.text((x + 16, y), shown, font=SS(8, False), fill=INK)
        d.rounded_rectangle([bx, y - 1, bx + bw, y + 10], radius=2, fill=BADGE_COLORS[status])
        d.text((bx + 3, y + 1), btxt, font=SS(7, True), fill=WHITE)

    # ---- map + sidebar row
    my = 686
    map_x, map_w = X0, 626
    side_x, side_w = X0 + 638, 358
    d.rectangle([map_x, my, map_x + map_w, my + 150], outline=INK, width=1, fill=WHITE)
    d.text((map_x + 8, my + 5), "WHERE IT HAPPENED — 13 PLACES", font=SS(11, True), fill=INK)
    mx0, my0, mw, mh = map_x + 6, my + 22, map_w - 12, 100
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=SEA)
    lat_top, lat_bot = 78.0, -60.0
    def proj(lon, lat):
        px = mx0 + (lon + 180.0) / 360.0 * mw
        py = my0 + (lat_top - lat) / (lat_top - lat_bot) * mh
        return (px, py)
    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND, outline=LANDB)
    for ocean, (olon, olat) in (("ATLANTIC", (-30, 10)), ("PACIFIC", (-150, -5)),
                                ("INDIAN", (75, -28))):
        ox, oy = proj(olon, olat)
        d.text((ox, oy), ocean, font=SS(8, True), fill=(120, 160, 190))
    for i, (lon, lat, name) in enumerate(PINS, start=1):
        px, py = proj(lon, lat)
        if i == 6:
            # Gaza sits ~1px from Jerusalem at this scale: nudge the pin
            # down-left with a leader line back to its true position.
            d.line([px, py, px - 14, py + 12], fill=RED, width=1)
            px, py = px - 14, py + 12
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=WHITE, width=2)
        nt = str(i)
        d.text((px - d.textlength(nt, font=SS(8, True)) / 2, py - 5), nt,
               font=SS(8, True), fill=WHITE)
    leg1 = "1 Madrid · 2 Hormuz · 3 Zaporizhzhia · 4 Taipei · 5 Jerusalem · 6 Gaza · 7 Kunar"
    leg2 = "8 Mobye · 9 Jeddah · 10 Crete · 11 E. Congo · 12 Los Angeles · 13 Guayaquil"
    d.text((map_x + 8, my + 126), leg1, font=SS(9, False), fill=INK)
    d.text((map_x + 8, my + 138), leg2, font=SS(9, False), fill=INK)

    # ---- sidebar: THE DAY IN NUMBERS
    d.rectangle([side_x, my, side_x + side_w, my + 150], outline=INK, width=1, fill=(255, 251, 235))
    d.text((side_x + 8, my + 5), "THE DAY IN NUMBERS", font=SS(11, True), fill=INK)
    d.line([side_x + 8, my + 21, side_x + side_w - 8, my + 21], fill=RED, width=2)
    for i, (num, label) in enumerate(DAY_NUMBERS):
        yy = my + 26 + i * 21
        d.text((side_x + 8, yy), num, font=SS(15, True), fill=RED)
        d.text((side_x + 118, yy + 3), label, font=SS(8, False), fill=INK)

    # ---- region bar: every segment labelled, audited above
    ry = 842
    d.text((X0, ry), "STORIES BY REGION", font=SS(10, True), fill=INK)
    bar_y = ry + 14
    order = ["EUROPE", "MIDDLE EAST", "EAST ASIA", "SOUTH ASIA", "SE ASIA",
             "NORTH AMERICA", "LATIN AMERICA", "AFRICA", "OCEANIA", "WORLD"]
    widths = {r: CW * REGION_COUNTS[r] / 40.0 for r in order}
    for r in order:
        widths[r] = max(widths[r], 56.0)
    excess = sum(widths.values()) - CW
    big = [r for r in order if widths[r] > 56.0]
    denom = sum(widths[b] - 56.0 for b in big)
    for r in big:
        widths[r] -= excess * (widths[r] - 56.0) / denom
    x = X0
    for r in order:
        wseg = widths[r]
        d.rectangle([x, bar_y, x + wseg, bar_y + 20], fill=REGION_COLORS[r])
        lab = "%s %d" % (r, REGION_COUNTS[r])
        tw = d.textlength(lab, font=SS(9, True))
        d.text((x + (wseg - tw) / 2, bar_y + 5), lab, font=SS(9, True), fill=WHITE)
        x += wseg
    assert abs(x - (X0 + CW)) < 1.5, "region bar width off: %f" % x

    # ---- DATE CHECK
    dy = 884
    d.rectangle([X0, dy, X0 + CW, dy + 62], outline=RED, width=2, fill=WHITE)
    d.text((X0 + 8, dy + 5), "DATE CHECK — LEFT OUT ON PURPOSE", font=SS(11, True), fill=RED)
    d.text((X0 + 8, dy + 20),
           "Left out — other days:  Beach Boys co-founder Mike Love dies at 85 — Sat 28 Nov  ·  "
           "Ohio State beat Michigan 45–0 — Sat 28 Nov",
           font=SS(9, False), fill=INK)
    d.text((X0 + 8, dy + 33),
           "Left out — other days:  Ukraine decree bans media reports on strike damage — signed Sat 28 Nov",
           font=SS(9, False), fill=INK)
    d.text((X0 + 8, dy + 46),
           "Not yet — after Sunday:  Duterte's ICC trial opens Mon 30 Nov  ·  "
           "EU ministers vote on €10bn human spaceflight (Dec)",
           font=SS(9, False), fill=INK)

    # ---- footer: HOW WE CHECKED + HOW SURE
    fy = 956
    d.text((X0, fy), "HOW WE CHECKED:  Every story happened or was first reported on Sunday 29 November 2026 "
           "(00:00–24:00 UTC). Sources are named on every card; numbers are the day's own figures.",
           font=SS(9, False), fill=INK)
    d.text((X0, fy + 13), "HOW SURE:   CONFIRMED = 2+ outlets  ·  OFFICIAL = on the record  ·  "
           "REPORTED = one outlet  ·  CLAIM = one side's word.",
           font=SS(9, False), fill=INK)
    d.text((X0, fy + 26), "Times UTC.  Pictures and map drawn in code, not photos.  "
           "Compiled after Sunday ended in UTC.",
           font=SS(9, False), fill=GREY)
    d.line([X0, fy + 42, X0 + CW, fy + 42], fill=INK, width=1)
    d.text((X0, fy + 46), "THE WORLD IN ONE DAY · SUNDAY 29 NOVEMBER 2026 · 40 STORIES · 10 REGIONS · 22 FIELDS",
           font=SS(8, True), fill=GREY)

    img.save(OUT, "PNG", optimize=True)
    size = os.path.getsize(OUT)
    sha = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    print("entry.png: %d bytes  sha256 %s" % (size, sha))
    print("stories=%d regions=%d fields=%d" % (TOTAL, len(REGION_COUNTS), len(fields)))
    assert size <= 1048576, "entry.png exceeds 1 MiB"
    return size, sha

if __name__ == "__main__":
    main()
