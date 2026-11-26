"""Verify date, story evidence, print boundaries and a repeatable PNG build."""

import hashlib
import json
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import date, datetime, timedelta
from itertools import combinations
from pathlib import Path
from urllib.parse import urlparse

from PIL import Image

import render
from front_page import make_spread


ROOT = Path(__file__).resolve().parent
VALID_DATE = "2026-11-25"
STATUSES = {"confirmed", "reported", "claim"}


def demand(condition, message):
    if not condition:
        raise ValueError(message)


def check_date(value):
    if value is None:
        return
    if len(value) == 10:
        date.fromisoformat(value)
        return
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    demand(stamp.utcoffset() == timedelta(0), f"Timestamp must be UTC: {value}")


def inspect_news(data):
    reports = data["stories"]
    demand(data["issue"] == VALID_DATE, "Issue date mismatch")
    demand(len(reports) == 42, f"Unexpected story count: {len(reports)}")
    demand(len({item["region"] for item in reports}) == 9, "Region coverage mismatch")
    titles = set()
    for story in reports:
        title = story["headline"]
        demand(title not in titles and title and story["place"] and story["detail"], f"Bad or repeated headline: {title}")
        titles.add(title)
        demand(story["category"] in render.COLORS, f"No topic color: {title}")
        demand(story["status"] in STATUSES, f"No reliability status: {title}")
        demand(story["event_utc"].split("T")[0] == VALID_DATE, f"Wrong UTC day: {title}")
        check_date(story["event_utc"])
        demand(-90 <= story["lat"] <= 90 and -180 <= story["lon"] <= 180, f"Bad map location: {title}")
        urls = set()
        for evidence in story["sources"]:
            url = urlparse(evidence["url"])
            demand(url.scheme == "https" and url.netloc, f"Invalid citation: {title}")
            demand(evidence["name"] and evidence["note"], f"Citation lacks context: {title}")
            check_date(evidence["published_utc"])
            urls.add(evidence["url"])
        demand(len(urls) >= 1, f"No verified source: {title}")
        if story["status"] == "claim":
            demand(any(marker in title.lower() for marker in ("says", "claims", "reports")), f"Unattributed claim: {title}")
    print(f"{len(reports)} distinct reports, 9 regions, {sum(len(x['sources']) for x in reports)} citations")
    print("Editorial status:", dict(Counter(x["status"] for x in reports)))


def inspect_text(page):
    overlaps = []
    for (first, a), (second, b) in combinations(page.boxes, 2):
        width = min(a[2], b[2]) - max(a[0], b[0])
        height = min(a[3], b[3]) - max(a[1], b[1])
        if width > render.S and height > render.S:
            overlaps.append((first, second, round(width / render.S, 2), round(height / render.S, 2)))
    demand(not overlaps, f"Overlapping text bounds: {overlaps}")
    print(f"{len(page.boxes)} text boxes checked, none overlap by more than 1px")


def inspect_png(file):
    with Image.open(file) as image:
        demand(image.format == "PNG" and image.size == (1024, 1024), f"Invalid PNG: {file}")
        image.verify()
    demand(file.stat().st_size <= 900_000, f"File exceeds press byte budget: {file}")
    return hashlib.sha256(file.read_bytes()).hexdigest()


def main():
    edition = json.loads((ROOT / "stories.json").read_text(encoding="utf-8"))
    inspect_news(edition)
    inspect_text(make_spread(edition))
    entry = ROOT / "entry.png"
    expected = inspect_png(entry)
    with tempfile.TemporaryDirectory(prefix="dayline-proof-") as scratch:
        for i in range(2):
            output = Path(scratch) / f"press-{i}.png"
            subprocess.run([sys.executable, str(ROOT / "front_page.py"), "--output", str(output)], cwd=scratch, check=True)
            demand(inspect_png(output) == expected, f"Build {i + 1} differs from the shipped image")
    print(f"1024 × 1024, {entry.stat().st_size:,} bytes, two identical rebuilds")
    print(expected)


if __name__ == "__main__":
    main()
