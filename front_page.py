"""Render the Dayline world desk edition from its source ledger."""

import argparse
import json
import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from PIL import Image

import artwork
from render import ASSETS, FACES, S, Page, font


ROOT = Path(__file__).resolve().parent
FACES["serif"] = "SourceSerif4-Bold.otf"
STOCK, CARD, INK = "#fbf3e7", "#fffdf6", "#172233"
NAVY, RED, GRAY, LINE = "#142755", "#b82643", "#455462", "#d1c6bb"
WHITE = "#fffdf7"
REGIONS = {
    "East Asia": ("EAST ASIA", "#c32943"),
    "South Asia": ("SOUTH ASIA", "#00786f"),
    "Southeast Asia": ("SE ASIA", "#267a36"),
    "Middle East": ("MIDDLE EAST", "#aa5105"),
    "Europe": ("EUROPE", "#244fbf"),
    "Africa": ("AFRICA", "#713eb4"),
    "North America": ("N. AMERICA", "#17698b"),
    "Latin America": ("L. AMERICA", "#b22b76"),
    "Oceania": ("OCEANIA", "#825b15"),
}


@dataclass(frozen=True)
class Feature:
    key: int
    label: str
    title: tuple[str, str]
    deck: tuple[str, ...]
    source: str
    illustration: Callable[[artwork.Plate], None]


LEADS = (
    Feature(1, "WASHINGTON · TRADE", ("US proposes tariffs", "on 14 economies"),
            ("China, the EU and Japan are among the economies",
             "named. Proposed rates vary by market and terms."), "USTR / REUTERS", artwork.tariff),
    Feature(2, "JIUQUAN · SPACE", ("Pakistani astronaut", "reaches Tiangong"),
            ("Muhammad Zeeshan Ali is the station’s first foreign",
             "visitor. Shenzhou-24 lifted off at 00:18 UTC."), "CMSA / XINHUA", artwork.station),
    Feature(3, "GIZA · DISASTER", ("Tanker fire near Cairo", "kills at least 31"),
            ("A fuel tanker overturned and caught fire on the",
             "Ring Road in Waraq, a district of Giza."), "AP / REUTERS", artwork.cairo),
)


MID = (
    Feature(4, "SEOUL · MARKETS", ("Kospi falls 6.16%", "as chip stocks slide"),
            ("Index ends at 4,697.51.",), "YONHAP", artwork.kospi),
    Feature(5, "ITURI · HEALTH", ("Fighting forces Ebola", "staff to evacuate"),
            ("UN peacekeepers help hospital staff.",), "REUTERS", artwork.ebola),
    Feature(6, "CANBERRA · SECURITY", ("Australia and Solomons", "sign security treaty"),
            ("Pact rules out foreign bases.",), "PMO", artwork.pact),
    Feature(8, "BRUSSELS · TECH", ("EU seeks €50B", "for advanced tech"),
            ("EU plan includes AI and quantum.",), "EC", artwork.finance),
    Feature(9, "BOGOR · DISASTER", ("Nine die in flooded", "Indonesian gold mine"),
            ("Seventeen still feared trapped.",), "AP/REU", artwork.mine),
    Feature(10, "QUITO · WEATHER", ("Ecuador raises rain", "death toll to 28"),
            ("Nearly 120,000 affected since August.",), "SNGR", artwork.rainfall),
    Feature(11, "GAZIPUR · LABOUR", ("Bangladesh wage deal", "sparks factory protests"),
            ("Workers block a highway.",), "REU/AP", artwork.wages),
    Feature(12, "EUROPE · SPACE", ("Hera images NASA’s", "asteroid impact crater"),
            ("New images trace DART’s impact.",), "ESA", artwork.asteroid),
    Feature(14, "LONDON · ENERGY", ("UK energy price cap", "to rise 26% in January"),
            ("£2,166 at typical annual usage.",), "OFGEM", artwork.energy),
    Feature(15, "HORMUZ · SHIPPING", ("Iran says mines hit", "two tankers in strait"),
            ("Iran’s account remains unverified.",), "REUTERS", artwork.hormuz),
)

LEFT_BRIEFS = (
    (7, "Washington", "FCC clears SpaceX plan with conditions"),
    (13, "New York", "Dow rises 164 points after early sell-off"),
    (18, "Ottawa", "Carney defends Canada’s NATO spending"),
    (22, "Pacifica", "Heavy surf tears apart part of California pier"),
    (16, "Cartagena", "Colombia frees supermarket hostages"),
    (17, "San Juan", "Puerto Rico wins Miss Universe at home"),
    (20, "Mexico City", "Mexico protests extradition refusal"),
    (21, "Brasília", "Brazil raises 2027 revenue forecast"),
    (19, "Madrid", "Ábrego García arrives in Spain"),
    (23, "Paris", "Roma ends PSG’s perfect run with 2–2 draw"),
    (24, "Brussels", "EU reaffirms Balkan membership path"),
    (25, "Luxembourg", "EU court faults delay on caged farming"),
    (26, "Vatican City", "Pope creates prison outreach service"),
    (27, "Ukraine", "DTEK says strike shut thermal power plant"),
    (28, "Blue Nile", "Monitor reports 19 civilians killed in Sudan"),
)

RIGHT_BRIEFS = (
    (29, "Cape Town", "Biovac outlines vaccine plant expansion"),
    (33, "Abuja", "Nigeria verifies over 100M voters"),
    (30, "Gaza City", "Amnesty warns of maternity care crisis"),
    (31, "Jerusalem", "Judges question Netanyahu bribery charge"),
    (32, "Baghdad", "Court backs Iraqi oilfield control"),
    (34, "Pyongyang", "North Korea orders Swiss envoy to leave"),
    (35, "Ulsan", "Aramco opens $7B petrochemical complex"),
    (36, "Chofu", "JAXA tests rover for lunar polar mission"),
    (37, "Ream", "Cambodia and China start joint drills"),
    (38, "Chiang Rai", "China joins Mekong pollution effort"),
    (39, "Islamabad", "ADB backs $250M loan for Pakistan"),
    (40, "Saljhandi", "Nepal and India open joint exercise"),
    (41, "Canberra", "Australia passes online safety bill"),
    (42, "Haupiri", "NZ court upholds school deregistration"),
)

STATS = (
    ("14", "economies in US tariff plan", "#00776f"),
    ("−6.16%", "Kospi close in Seoul", RED),
    ("+26%", "UK energy cap from January", "#6438ba"),
    ("31+", "killed in Giza tanker fire", "#b14317"),
    ("9", "dead in Indonesian mine", "#24783a"),
    ("Tk17,000", "monthly garment minimum", "#9f5002"),
)


def region_color(story):
    return REGIONS[story["region"]][1]


def masthead(page, counts):
    page.rect(0, 0, 1023.9, 1023.9, STOCK)
    page.rect(0, 0, 1023.9, 24, NAVY)
    page.text(20, 6, "DAYLINE  /  WORLD DESK", "strong", 12, "#ffd16b")
    page.text(1004, 7, f"{sum(counts.values())} STORIES  ·  {len(counts)} REGIONS  ·  25 NOV UTC",
              "mono", 10, WHITE, anchor="rt")
    page.text(512, 29, "Wednesday 25 November 2026", "serif", 69.5, INK,
              anchor="mt", width=985)
    page.text(512, 103, "U.S. tariff proposal  ·  Tiangong welcomes its first foreign visitor"
              "  ·  Deadly tanker fire near Cairo", "strong", 16, RED, anchor="mt", width=975)
    page.line([(20, 126), (1004, 126)], NAVY, 1.7)

    for i, (region, (label, tone)) in enumerate(REGIONS.items()):
        x = 20 + 984 * i / 9
        page.rect(x, 132, 984 / 9 - 2.5, 20, tone)
        page.text(x + 7, 137, label, "strong", 10.8, WHITE)
        page.text(x + 100, 137, str(counts[region]), "mono", 10.5, WHITE, anchor="rt")

    page.rect(20, 158, 984, 46, CARD)
    page.rect(20, 158, 73, 46, NAVY)
    page.text(26, 165, "THE DAY IN", "date", 12, WHITE)
    page.text(26, 183, "NUMBERS", "date", 13, "#ffd16b")
    for i, (value, label, tone) in enumerate(STATS):
        x = 94 + i * 151.5
        page.rect(x + 11, 158, 129.5, 1.3, tone)
        if i:
            page.line([(x, 161), (x, 200)], LINE, .65)
        page.text(x + 75.5, 161, value, "serif", 25 if len(value) < 7 else 22,
                  tone, anchor="mt", width=145)
        page.text(x + 75.5, 188, label, "body", 11.4, INK, anchor="mt", width=147)


def number_mark(page, x, y, n, tone, radius):
    page.dot(x, y, radius, tone)
    page.text(x, y, str(n), "mono", 8.7 if radius < 7 else 9.5, WHITE, anchor="mm")


def lead(page, x, story, feature, n):
    y, w = 211, 320
    tone = region_color(story)
    page.rect(x, y, w, 235, CARD)
    page.rect(x, y, w, 3, tone)
    feature.illustration(artwork.Plate(page, x, y + 4))
    number_mark(page, x + 13, 330, n, tone, 7.5)
    page.text(x + 26, 324.5, feature.label, "mono", 10.6, tone)
    status = "OFFICIAL" if feature.key in {1, 2} else "CONFIRMED"
    page.rect(x + 247, 323, 66, 14, "#dcf2e4" if status == "OFFICIAL" else "#e5eaff")
    page.text(x + 280, 330, status, "strong", 9.6, "#00766b" if status == "OFFICIAL" else "#3154a6",
              anchor="mm")
    for j, line in enumerate(feature.title):
        page.fit(x + 7, 344 + j * 25, line, "serif", 22.5, w - 14, 20, INK)
    for j, line in enumerate(feature.deck):
        page.fit(x + 7, 397 + j * 16, line, "body", 14.5, w - 14, 13, INK)
    page.text(x + 7, 432, feature.source, "mono", 9.2, GRAY)


def medium(page, x, y, story, feature, n):
    w = 188
    tone = region_color(story)
    page.rect(x, y, w, 117, CARD)
    page.rect(x, y, w, 2.5, tone)
    feature.illustration(artwork.Plate(page, x, y + 3))
    number_mark(page, x + 11, y + 60, n, tone, 6.5)
    source_width = font("mono", 8).getlength(feature.source) / S
    page.fit(x + 23, y + 55, feature.label, "mono", 9.5, w - 38 - source_width, 8.5, tone)
    page.text(x + w - 6, y + 56, feature.source, "mono", 8, GRAY, anchor="rt")
    for j, line in enumerate(feature.title):
        page.fit(x + 5, y + 71 + j * 16.8, line, "serif", 15.9, w - 10, 14, INK)
    page.fit(x + 5, y + 105, feature.deck[0], "body", 11.8, w - 10, 10.6, GRAY)


def map_plate(page, stories, numbering):
    x, y, w, h = 20, 730, 263, 113
    ocean, land = "#d9eff8", "#93c2a1"
    page.rect(x, y, w, h, ocean)

    def project(lon, lat):
        lat = min(82, max(-55, lat))
        return x + w * (lon + 180) / 360, y + h * (82 - lat) / 137

    globe = json.loads((ASSETS / "ne_110m_land.geojson").read_text(encoding="utf-8"))
    for feature in globe["features"]:
        geom = feature["geometry"]
        polygons = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
        for polygon in polygons:
            if max(lat for _, lat in polygon[0]) < -55:
                continue
            for i, ring in enumerate(polygon):
                points = [project(lon, lat) for lon, lat in ring]
                page.polygon(points, ocean if i else land)
                if not i:
                    page.line(points, "#518e7b", .55)

    pins = []
    for feature in LEADS + MID:
        story = stories[feature.key]
        ax, ay = project(story["lon"], story["lat"])
        for r in (0, 10, 17, 25, 37):
            candidates = [(ax + r * math.cos(i * math.tau / 16), ay + r * math.sin(i * math.tau / 16))
                          for i in range(16)]
            viable = [(px, py) for px, py in candidates if (x + 9 < px < x + w - 9
                      and y + 8 < py < y + h - 8
                      and all(math.hypot(px - other[2], py - other[3]) >= 17 for other in pins))]
            if viable:
                bx, by = viable[0]
                break
        else:
            raise ValueError(f"No map pin space for {story['place']}")
        pins.append((ax, ay, bx, by, numbering[feature.key], region_color(story)))
    for ax, ay, bx, by, _, _ in pins:
        if math.hypot(ax - bx, ay - by) > 1:
            page.line([(ax, ay), (bx, by)], "#55676c", .75)
            page.dot(ax, ay, 1.55, NAVY)
    for _, _, bx, by, n, tone in pins:
        page.dot(bx, by, 7.5, WHITE)
        number_mark(page, bx, by, n, tone, 6.8)


def briefs(page, stories, numbering, counts):
    page.line([(20, 699), (1004, 699)], NAVY, 2)
    page.text(20, 708, "WHERE IT HAPPENED", "strong", 13, NAVY)
    page.text(282, 710, "PINS 1–13", "mono", 8.6, GRAY, anchor="rt")
    map_plate(page, stories, numbering)
    for i, (region, (_, color)) in enumerate(REGIONS.items()):
        col, row = divmod(i, 5)
        x, y = 20 + col * 130, 852 + row * 16.8
        page.dot(x + 4, y + 6, 3.6, color)
        page.text(x + 12, y, region.upper(), "mono", 8.5, INK)
        page.text(x + 116, y, str(counts[region]), "mono", 9, color, anchor="rt")
    page.line([(20, 935), (282, 935)], LINE, .75)
    page.text(20, 945, "OFFICIAL", "strong", 9.5, "#00766b")
    page.text(67, 946, "Authority record", "body", 9.8, GRAY)
    page.text(154, 945, "CLAIM", "strong", 9.5, RED)
    page.text(188, 946, "Unverified account", "body", 9.8, GRAY)

    page.line([(292, 705), (292, 959)], LINE, .75)
    page.text(301, 708, "ALSO ON WEDNESDAY 25 NOVEMBER", "strong", 13, INK)
    page.text(1004, 710, "29 BRIEFS BY REGION", "mono", 9.4, GRAY, anchor="rt")
    page.line([(652, 728), (652, 957)], LINE, .75)
    for x, items in ((302, LEFT_BRIEFS), (660, RIGHT_BRIEFS)):
        for i, (key, place, summary) in enumerate(items):
            y = 732 + i * 15.4
            tone = region_color(stories[key])
            number_mark(page, x + 6, y + 5, numbering[key], tone, 6.5)
            lead_in = place + " ·"
            page.text(x + 17, y, lead_in, "strong", 12.6, tone)
            advance = font("strong", 12.6).getlength(lead_in) / S + 3.5
            page.fit(x + 17 + advance, y, summary, "strong", 12.6, 329 - advance, 11.5, INK)


def notes(page):
    page.rect(20, 971, 984, 33, "#fce8e2")
    page.rect(20, 971, 96, 33, RED)
    page.text(68, 987, "DATE CHECK", "date", 15, WHITE, anchor="mm")
    page.text(126, 976, "Events and new reports dated 25 Nov UTC. Shenzhou crew announced on the 24th, flew on the 25th. "
              "U.S. tariff rates are proposals.", "body", 12, INK, width=870)
    page.text(126, 990, "Sources include official records, AP, Reuters, Xinhua and regional desks. "
              "Illustrations are schematics.", "body", 11.8, GRAY, width=870)


def make_spread(data):
    stories = dict(enumerate(data["stories"], 1))
    ordered = [item.key for item in LEADS + MID] + [item[0] for item in LEFT_BRIEFS + RIGHT_BRIEFS]
    if sorted(ordered) != list(stories) or data["issue"] != "2026-11-25":
        raise ValueError("The spread must cover the 42 verified stories once each")
    numbering = {key: index for index, key in enumerate(ordered, 1)}
    counts = Counter(s["region"] for s in stories.values())
    if set(counts) != set(REGIONS):
        raise ValueError("Region strip and story ledger differ")

    page = Page()
    masthead(page, counts)
    for col, feature in enumerate(LEADS):
        lead(page, 20 + col * 332, stories[feature.key], feature, numbering[feature.key])
    for idx, feature in enumerate(MID):
        row, col = divmod(idx, 5)
        medium(page, 20 + col * 199, 453 + row * 122, stories[feature.key], feature, numbering[feature.key])
    briefs(page, stories, numbering, counts)
    notes(page)
    return page


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "entry.png")
    args = parser.parse_args()
    data = json.loads((ROOT / "stories.json").read_text(encoding="utf-8"))
    page = make_spread(data)
    page.image.resize((1024, 1024), Image.Resampling.LANCZOS).save(args.output, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
