# Dayline · 25 November 2026

[![make.fun bounty](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/Czj027/dayline-20261125/rank.svg)](https://make.fun/bounty/news-image-20261125/leaderboard)
[![reward](https://make.fun/badge/news-image-20261125/Czj027/dayline-20261125/reward.svg)](https://make.fun/bounty/news-image-20261125)

![Dayline, the world news in one page on Wednesday 25 November 2026](entry.png)

The World Desk edition covers 42 stories across nine regions. Six key numbers, three lead illustrations and ten illustrated reports precede 29 briefs. The map pins link to the 13 illustrated stories. The edition identifies the U.S. tariff rates as proposals and distinguishes Shenzhou-24's crew announcement on 24 November from its flight on the 25th.

## Read the evidence

[stories.json](stories.json) holds locations, dates, editorial status and source URLs. A date-only record preserves the precision available from the source. The [layout source](front_page.py) assigns display numbers to the ledger entries.

## Build and verify

With Pillow 13.0.0 installed locally:

```sh
python front_page.py
python verify.py
```

The renderer uses bundled fonts and a fixed 3× print surface. Verification checks the news data, rendered text bounds, full PNG and two repeat renders.

The competition entry point uses the Python 3.13 standard library:

```sh
python main.py
```

It writes the bundled image to `/output/entry.png` with no network or installed dependencies.

## Credits

Code and original graphics are MIT licensed. The [bundled font licenses](assets) cover Source Serif 4, Barlow Condensed and IBM Plex. Natural Earth's public-domain [land data](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/) provides the map outline.
