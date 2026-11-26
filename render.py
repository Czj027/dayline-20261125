"""Set the Dayline edition from checked stories and bundled fonts."""

import argparse
import json
import math
from collections import Counter
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
S = 3
PAPER, INK, DIM = "#f5f1e7", "#17272f", "#515b5d"
WASH, LINE = "#e8e5d9", "#b5b9ae"
NIGHT, CREAM, GOLD = "#163447", "#fff4e0", "#ffce75"
COLORS = {
    "security": "#a63832",
    "markets": "#086960",
    "government": "#654684",
    "people": "#8c551e",
    "climate": "#446738",
    "science": "#215d8c",
    "culture": "#90385a",
}
FACES = {
    "date": "BarlowCondensed-Bold.ttf",
    "strong": "IBMPlexSansCondensed-SemiBold.ttf",
    "body": "IBMPlexSansCondensed-Regular.ttf",
    "mono": "IBMPlexMono-Medium.ttf",
}
SOURCES = ("USTR / AP", "CMSA / AP", "AP / ANADOLU")
CLOCK = (
    ("00:18", "Shenzhou lifts off"),
    ("09:14", "Australia online safety vote*"),
    ("13:11", "US tariff plan reported*"),
    ("21:00", "Wall Street closes"),
)


def point(x, y):
    return round(x * S), round(y * S)


@lru_cache(maxsize=100)
def font(face, size):
    return ImageFont.truetype(ASSETS / FACES[face], round(size * S))


class Page:
    def __init__(self):
        self.image = Image.new("RGB", point(1024, 1024), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.boxes = []

    def text(self, x, y, value, face, size, ink=INK, *, width=None, anchor="lt"):
        style = font(face, size)
        if width is not None and style.getlength(value) / S > width + .1:
            raise ValueError(f"Line exceeds {width:.1f}px at {size}px: {value}")
        p = point(x, y)
        bounds = self.draw.textbbox(p, value, font=style, anchor=anchor)
        if min(bounds[:2]) < 0 or max(bounds[2:]) > 1024 * S:
            raise ValueError(f"Text outside the page: {value}")
        self.boxes.append((value, bounds))
        self.draw.text(p, value, font=style, fill=ink, anchor=anchor)

    def fit(self, x, y, value, face, size, limit, min_size, ink=INK):
        for n in range(round(size * 2), round(min_size * 2) - 1, -1):
            if font(face, n / 2).getlength(value) <= S * limit:
                self.text(x, y, value, face, n / 2, ink)
                return
        raise ValueError(f"Cannot fit {value!r} at {min_size}px in {limit}px")

    def wrap(self, value, face, size, limit):
        lines = []
        line = ""
        for word in value.split():
            trial = f"{line} {word}".strip()
            if line and font(face, size).getlength(trial) / S > limit:
                lines.append(line)
                line = word
            else:
                line = trial
        return [*lines, line]

    def paragraph(self, x, y, value, face, size, width, leading, max_lines, ink=INK):
        rows = self.wrap(value, face, size, width)
        if len(rows) > max_lines:
            raise ValueError(f"Needs {len(rows)} lines, limit {max_lines}: {value}")
        for n, line in enumerate(rows):
            self.text(x, y + n * leading, line, face, size, ink, width=width)
        return len(rows)

    def rect(self, x, y, w, h, ink):
        self.draw.rectangle((*point(x, y), *point(x + w, y + h)), fill=ink)

    def line(self, pairs, ink=LINE, width=1):
        self.draw.line([point(x, y) for x, y in pairs], fill=ink, width=max(1, round(S * width)))

    def dot(self, x, y, r, ink, outline=None):
        self.draw.ellipse((*point(x - r, y - r), *point(x + r, y + r)), fill=ink,
                          outline=outline, width=max(1, round(S / 2)))

    def polygon(self, pairs, ink):
        self.draw.polygon([point(x, y) for x, y in pairs], fill=ink)


def stamp(page, x, y, number, color, width=21, height=15):
    page.rect(x, y, width, height, color)
    page.text(x + width / 2, y + height / 2, f"{number:02}", "mono", 10, CREAM, anchor="mm")


def masthead(page, data):
    stories = data["stories"]
    page.rect(20, 18, 984, 28, NIGHT)
    page.text(31, 23, "DAYLINE / THE WORLD IN BRIEF", "date", 19, CREAM)
    regions = len({item["region"] for item in stories})
    page.text(992, 26, f"{len(stories)} REPORTS  /  {regions} REGIONS", "mono", 12, CREAM, anchor="rt")
    page.fit(22, 49, "WEDNESDAY 25 NOVEMBER 2026", "date", 79, 980, 68)
    page.line([(22, 114), (1002, 114)], INK, 1.5)
    page.text(23, 122, "THE DAY IN UTC", "date", 18)
    page.text(24, 142, "00:00–24:00", "mono", 10.5, DIM)
    for i, (time, label) in enumerate(CLOCK):
        x = 166 + i * 211
        page.line([(x - 10, 123), (x - 10, 155)], LINE)
        page.text(x, 122, time, "date", 20, COLORS["science"])
        page.fit(x, 143, label, "strong", 14.5, 198, 13)
    page.line([(22, 163), (1002, 163)], INK, 1.4)


def trade(page, x, y, width, height):
    page.rect(x, y, width, height, NIGHT)
    page.text(x + 11, y + 9, "PROPOSED TRADE ACTION", "mono", 10.5, GOLD)
    page.text(x + 13, y + 28, "14", "date", 65, CREAM)
    page.text(x + 12, y + 91, "ECONOMIES", "date", 19, CREAM)
    start = x + 113
    rates = [("EU", 15), ("CHINA", 20), ("INDIA", 25), ("VIETNAM", 35)]
    for i, (name, value) in enumerate(rates):
        cy = y + 29 + i * 17
        page.text(start, cy, name, "mono", 9.5, CREAM)
        page.rect(start + 54, cy + 1, (width - 207) * value / 35, 8,
                  "#62ae9d" if i < 3 else "#e8a94f")
        page.text(x + width - 8, cy, f"{value}%", "mono", 9.5, CREAM, anchor="rt")
    page.text(start, y + 103, "SELECTED RATES / TERMS APPLY", "mono", 8.6, CREAM)


def orbit(page, x, y, w, h):
    page.rect(x, y, w, h, "#193d55")
    end = x + w - 25
    cy = y + (h * .45 if h > 100 else h * .48)
    page.line([(x + 21, cy), (end, cy)], "#6daab2", 1.5)
    for i, label in enumerate(("LAUNCH", "DOCKING", "HATCH")):
        cx = x + 43 + i * (w - 86) / 2
        page.dot(cx, cy, 5.7, GOLD)
        page.text(cx, cy + 12, ("00:18", "03:56", "06:35")[i], "date", 22 if h > 100 else 15, CREAM, anchor="mt")
        page.text(cx, cy + (36 if h > 100 else 27), label, "mono", 10 if h > 100 else 8, CREAM, anchor="mt")
    page.text(x + 12, y + 10, "SHENZHOU-24 / UTC", "mono", 10, GOLD)
    for i in range(4):
        page.rect(x + w - 45 + i * 6, y + 20, 4, 8, "#729fc1")
    page.rect(x + w - 51, y + 23, 31, 2, CREAM)
    page.rect(x + w - 33, y + 17, 4, 12, CREAM)


def giza(page, x, y, w, h):
    page.rect(x, y, w, h, "#713d35")
    for i in range(7):
        height = (13, 21, 40, 30, 18, 43, 28)[i]
        a = x + i * w / 8
        page.rect(a, y + h - 21 - height, w / 8 - 3, height, "#a96d54")
        page.rect(a + 4, y + h - 16 - height, 4, 3, "#d6a581")
    base = y + h - 29
    page.rect(x + 9, base - 14, w * .34, 14, "#d3a76e")
    page.dot(x + 22, base + 2, 4, INK)
    page.dot(x + w * .29, base + 2, 4, INK)
    xo = x + w * .34
    page.polygon([(xo - 8, base - 10), (xo - 13, base - 25), (xo - 3, base - 18),
                  (xo + 2, base - 36), (xo + 7, base - 22), (xo + 13, base - 26),
                  (xo + 15, base - 11)], "#e2954a")
    page.polygon([(xo - 3, base - 11), (xo + 4, base - 23), (xo + 8, base - 11)], "#f3c873")
    page.rect(x, y + h - 19, w, 19, "#442824")
    page.line([(x + 10, y + h - 10), (x + w - 10, y + h - 10)], "#ad8a65", 1)
    page.text(x + 10, y + 8, "RING ROAD / WARAQ", "mono", 9 if w < 200 else 10.5, GOLD)
    page.rect(x + w * .56, y + 26, w * .39, 43 if h > 100 else 36, "#442824")
    page.text(x + w * .75, y + (49 if h > 100 else 39), "31+", "date", 36 if h > 100 else 27, CREAM, anchor="mm")
    page.text(x + w * .75, y + (77 if h > 100 else 62), "KILLED", "mono", 10, GOLD, anchor="mt")


def kicker(page, x, y, key, story):
    color = COLORS[story["category"]]
    stamp(page, x, y, key, color)
    page.text(x + 27, y + 2, story["place"].upper(), "mono", 11, color)


def leads(page, data, layout):
    artists = (trade, orbit, giza)
    if layout == "three":
        for i, (story, art) in enumerate(zip(data[:3], artists), 1):
            x = 23 + (i - 1) * 329
            w = 321
            kicker(page, x, 173, i, story)
            art(page, x, 193, w, 115)
            n = page.paragraph(x, 312, story["headline"], "date", 30, w, 28, 2)
            page.paragraph(x, 316 + n * 28, story["detail"], "body", 16, w, 15, 2)
            page.text(x, 407, SOURCES[i - 1], "mono", 10, DIM)
        return
    story = data[0]
    x, w = 23, 471
    kicker(page, x, 173, 1, story)
    trade(page, x, 193, w, 115)
    n = page.paragraph(x, 312, story["headline"], "date", 38, w, 34, 2)
    page.paragraph(x, 315 + n * 34, story["detail"], "body", 16, w, 15, 2)
    page.text(x, 407, SOURCES[0], "mono", 10, DIM)
    page.line([(502, 173), (502, 414)], LINE)
    for i, (story, art) in enumerate(zip(data[1:3], artists[1:]), 2):
        x, y = 514, 173 + (i - 2) * 126
        kicker(page, x, y, i, story)
        n = page.paragraph(x, y + 21, story["headline"], "date", 28, 270, 28, 2)
        page.paragraph(x, y + 22 + n * 28, story["detail"], "body", 13.5, 262, 15, 2)
        page.text(x, y + 109, SOURCES[i - 1], "mono", 9.5, DIM)
        art(page, 797, y + 7, 205, 96)


def section(page, y, name, aside):
    page.rect(22, y, 980, 24, NIGHT)
    page.text(31, y + 3, name, "date", 18, CREAM)
    page.text(992, y + 8, aside, "mono", 10, CREAM, anchor="rt")


def desk_diagram(page, x, y, width, index, color):
    # Caption and fact panel share the same color as the matching map marker.
    facts = (
        ("−6.16%", "KOSPI CLOSE"), ("EBOLA", "ITURI EVACUATION"),
        ("TREATY", "NO FOREIGN BASES"), ("UP TO 1M", "FCC / CONDITIONAL"),
        ("€50B", "MOBILIZATION GOAL"), ("17", "FEARED TRAPPED"),
        ("28", "RAIN-RELATED DEATHS"), ("TK17,000", "MONTHLY MINIMUM"),
        ("HERA", "DART IMPACT SCAR"), ("DOW +164", "POINTS AT CLOSE"),
        ("£2,166", "TYPICAL ANNUAL BILL"), ("IRAN CLAIM", "MINES UNVERIFIED"),
    )
    n, caption = facts[index]
    page.rect(x, y, width, 45, WASH)
    page.rect(x + 54, y, width - 54, 45, color)
    page.fit(x + 62, y + 4, n, "date", 24, width - 68, 18, CREAM)
    page.fit(x + 62, y + 30, caption, "date", 11, width - 67, 9, CREAM)

    def pts(points):
        return [(x + a, y + b) for a, b in points]

    if index == 0:
        page.line(pts([(6, 8), (48, 8)]), LINE, .7)
        page.line(pts([(6, 30), (48, 30)]), LINE, .7)
        page.line(pts([(8, 10), (44, 34), (36, 33)]), color, 2.7)
        page.line(pts([(44, 34), (43, 27)]), color, 2.7)
    elif index == 1:
        page.rect(x + 5, y + 10, 20, 24, color)
        page.rect(x + 9, y + 14, 12, 9, CREAM)
        page.text(x + 15, y + 18.5, "H", "date", 8, color, anchor="mm")
        page.line(pts([(24, 27), (47, 27), (42, 22)]), color, 1.9)
        page.line(pts([(47, 27), (42, 32)]), color, 1.9)
    elif index == 2:
        page.polygon(pts([(4, 21), (12, 13), (24, 13), (31, 21), (25, 35), (10, 32)]), color)
        page.dot(x + 43, y + 12, 2.5, color)
        page.dot(x + 48, y + 16, 1.8, color)
        page.line(pts([(23, 20), (41, 12)]), "#667a73", 1.4)
        page.text(x + 5, y + 35, "AUS–SOLOMONS", "date", 8, color)
    elif index == 3:
        for a, b in ((6, 20), (20, 11), (29, 27)):
            page.rect(x + a + 5, y + b + 1, 5, 7, color)
            page.rect(x + a, y + b + 3, 15, 3, color)
        page.line(pts([(3, 40), (17, 38), (34, 39), (51, 43)]), color, 1.4)
    elif index == 4:
        page.rect(x + 17, y + 13, 20, 20, color)
        page.rect(x + 22, y + 18, 10, 10, WASH)
        for a in (21, 27, 33):
            page.line(pts([(a, 8), (a, 13)]), color, 1.4)
            page.line(pts([(a, 33), (a, 38)]), color, 1.4)
        for b in (17, 23, 29):
            page.line(pts([(12, b), (17, b)]), color, 1.4)
            page.line(pts([(37, b), (42, b)]), color, 1.4)
    elif index == 5:
        page.polygon(pts([(2, 35), (14, 12), (25, 17), (29, 10), (51, 35)]), color)
        page.rect(x + 20, y + 26, 12, 11, WASH)
        for b in (33, 37):
            page.line(pts([(3, b), (13, b - 2), (25, b), (35, b - 2), (50, b)]), "#52768b", 1)
    elif index == 6:
        for a in (11, 25, 39):
            page.line(pts([(a, 7), (a - 4, 15)]), color, 1.8)
        page.line(pts([(3, 30), (15, 25), (24, 31), (33, 26), (50, 32)]), color, 2)
        page.line(pts([(3, 37), (15, 32), (24, 38), (33, 33), (50, 39)]), color, 2)
    elif index == 7:
        page.rect(x + 7, y + 7, 36, 29, color)
        page.rect(x + 12, y + 11, 26, 20, WASH)
        page.line(pts([(16, 28), (26, 17), (33, 23)]), color, 1.4)
        page.line(pts([(20, 25), (23, 31), (34, 24)]), color, 1)
    elif index == 8:
        page.dot(x + 24, y + 24, 16, color)
        page.dot(x + 30, y + 17, 6, WASH, "#54646a")
        page.line(pts([(36, 14), (48, 6)]), color, 1.5)
        page.dot(x + 48, y + 6, 2, color)
    elif index == 9:
        page.line(pts([(5, 25), (48, 25)]), LINE, .8)
        page.line(pts([(8, 31), (42, 12), (35, 12)]), color, 2.7)
        page.line(pts([(42, 12), (41, 18)]), color, 2.7)
    elif index == 10:
        page.rect(x + 7, y + 11, 37, 24, color)
        page.rect(x + 10, y + 14, 31, 18, WASH)
        page.text(x + 14, y + 16, "+26%", "date", 12.5, color)
    else:
        page.polygon(pts([(0, 8), (19, 8), (28, 22), (35, 25), (52, 17), (52, 0), (0, 0)]), "#9c9a6d")
        page.polygon(pts([(0, 33), (18, 29), (29, 35), (43, 29), (52, 33), (52, 45), (0, 45)]), "#9c9a6d")
        page.line(pts([(6, 24), (20, 20), (33, 28), (47, 24)]), "#426e83", 1.7)
        page.dot(x + 30, y + 26, 3, color)


def desk(page, data):
    section(page, 421, "THE NEWS DESK", "12 STORIES IN FOCUS")
    for i, story in enumerate(data[3:15]):
        row, col = divmod(i, 6)
        x, y = 23 + col * 164, 450 + row * 105
        color = COLORS[story["category"]]
        if row:
            page.line([(x, y - 3), (x + 158, y - 3)], LINE)
        if col:
            page.line([(x - 5, y), (x - 5, y + 101)], LINE)
        desk_diagram(page, x, y, 156, i, color)
        stamp(page, x, y + 48, i + 4, color, width=18, height=12)
        page.fit(x + 23, y + 50, story["place"].upper(), "mono", 9.8, 133, 8.5, color)
        page.paragraph(x, y + 64, story["headline"], "strong", 17.5, 157, 16, 2)


def locator(page, stories):
    x, y, w, h = 24, 725, 228, 91
    page.rect(x, y, w, h + 15, "#e2e7dc")

    def project(lon, lat):
        return x + (lon + 180) * w / 360, y + (82 - min(82, max(-56, lat))) * h / 138

    land = json.loads((ASSETS / "ne_110m_land.geojson").read_text(encoding="utf-8"))
    for feature in land["features"]:
        shape = feature["geometry"]
        polygons = [shape["coordinates"]] if shape["type"] == "Polygon" else shape["coordinates"]
        for polygon in polygons:
            if max(lat for _, lat in polygon[0]) < -56:
                continue
            for index, ring in enumerate(polygon):
                points = [project(lon, lat) for lon, lat in ring]
                page.polygon(points, "#9eae98" if not index else "#e2e7dc")
                if not index:
                    page.line(points, "#657864", .55)

    pins = []
    for number, story in enumerate(stories[:15], 1):
        ax, ay = project(story["lon"], story["lat"])
        options = [(ax, ay)]
        for distance in (8, 13, 19, 28, 40, 53):
            options.extend((ax + distance * math.cos(i * math.tau / 12),
                            ay + distance * math.sin(i * math.tau / 12)) for i in range(12))
        for bx, by in options:
            if not (x + 7 <= bx <= x + w - 7 and y + 6 <= by <= y + h + 7):
                continue
            if all(math.hypot(bx - a, by - b) >= 14.5 for _, _, _, a, b in pins):
                pins.append((number, ax, ay, bx, by))
                break
        else:
            raise ValueError(f"No map position for {story['place']}")
    for n, ax, ay, bx, by in pins:
        if math.hypot(ax - bx, ay - by) > 1:
            page.line([(ax, ay), (bx, by)], "#374b4a", .7)
            page.dot(ax, ay, 1.25, NIGHT)
    for n, _, _, bx, by in pins:
        page.dot(bx, by, 6.6, COLORS[stories[n - 1]["category"]], CREAM)
        page.text(bx, by, f"{n:02}", "mono", 8, CREAM, anchor="mm")


def around(page, stories):
    section(page, 660, "AROUND THE WORLD", f"{len(stories) - 15} FURTHER REPORTS")
    page.text(24, 693, "WHERE IT HAPPENED", "date", 21)
    page.text(24, 715, "NUMBERED LEADS & DESK 01–15", "mono", 9.25, DIM)
    locator(page, stories)
    counts = Counter(s["region"] for s in stories)
    for i, region in enumerate(sorted(counts)):
        row, col = divmod(i, 2)
        x, y = 24 + 114 * col, 841 + 17 * row
        page.text(x, y, region.upper(), "mono", 8.5, DIM)
        page.text(x + 107, y, f"{counts[region]:02}", "mono", 8.5, NIGHT, anchor="rt")
    labels = ("AMERICAS & EUROPE", "EUROPE, AFRICA & MIDDLE EAST", "ASIA & PACIFIC")
    for col, label in enumerate(labels):
        x = 269 + col * 245
        page.line([(x - 7, 695), (x - 7, 963)], LINE)
        page.text(x, 694, label, "mono", 10.5, COLORS["science"])
    groups = [item for item in stories[15:]]
    if len(groups) > 27:
        raise ValueError("Briefs exceed the edition space.")
    for i, story in enumerate(groups):
        col, row = divmod(i, 9)
        x, y = 269 + col * 245, 715 + row * 27.2
        color = COLORS[story["category"]]
        stamp(page, x, y, i + 16, color, width=18, height=11)
        page.fit(x + 23, y + 1, story["place"].upper(), "mono", 9.7, 208, 9, color)
        page.fit(x, y + 10, story["headline"], "strong", 15, 235, 13.5)
        page.line([(x, y + 26), (x + 235, y + 26)], LINE, .65)


def footer(page):
    page.line([(22, 971), (1002, 971)], INK, 1.5)
    page.text(23, 979, "DATE CHECK", "mono", 10, COLORS["security"])
    page.text(106, 978, "25 Nov UTC. Shenzhou crew named on the 24th, launched and docked on the 25th. US levies shown as proposals.", "body", 13, DIM)
    page.text(23, 996, "SOURCES", "mono", 10, COLORS["science"])
    page.text(106, 995, "Primary records and reporting by AP, Reuters, regional desks and agencies. *Timeline marks first cited reporting.", "body", 12.5, DIM)


def render(data, layout="three"):
    page = Page()
    masthead(page, data)
    leads(page, data["stories"], layout)
    desk(page, data["stories"])
    around(page, data["stories"])
    footer(page)
    return page


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--stories", type=Path, default=ROOT / "stories.json")
    cli.add_argument("--output", type=Path, default=ROOT / "entry.png")
    cli.add_argument("--layout", choices=("three", "lead"), default="three")
    args = cli.parse_args()
    page = render(json.loads(args.stories.read_text(encoding="utf-8")), args.layout)
    image = page.image.resize((1024, 1024), Image.Resampling.LANCZOS)
    image.save(args.output, format="PNG", optimize=True)
    if args.output.stat().st_size > 900_000:
        image.quantize(colors=192, dither=Image.Dither.NONE).save(args.output, optimize=True)
    if args.output.stat().st_size > 900_000:
        raise ValueError("Newsprint exceeds the production byte budget.")


if __name__ == "__main__":
    main()
