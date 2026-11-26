# Dayline · 25 November 2026

[![make.fun bounty](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/Czj027/dayline-20261125/rank.svg)](https://make.fun/bounty/news-image-20261125/leaderboard)
[![reward](https://make.fun/badge/news-image-20261125/Czj027/dayline-20261125/reward.svg)](https://make.fun/bounty/news-image-20261125)

![Dayline, the world news in one page on Wednesday 25 November 2026](entry.png)

Forty-two reports from nine regions cover the full UTC day. The opening timeline distinguishes recorded event times and labeled reporting times. The illustrated leads and news desk use a numbered map. The edition separately identifies the U.S. tariff proposals, the Shenzhou-24 crew announcement on 24 November and its flight on the 25th.

## Read the evidence

[stories.json](stories.json) holds the locations, shown headlines, editorial status and source URLs. Every story dates its new event or report. A date-only record preserves the precision available from the source. Descriptions and imagery distinguish an event, a plan, an estimate or a claim.

## Build and verify

With Pillow 13.0.0 installed locally:

```sh
python render.py
python verify.py
```

The renderer uses bundled fonts and a fixed 3× print surface. Verification checks the news data, rendered text bounds, full PNG and two repeat renders.

The competition entry point uses the Python 3.13 standard library:

```sh
python main.py
```

It writes the bundled image to `/output/entry.png` with no network or installed dependencies.

## Credits

Code and original graphics are MIT licensed. The [bundled font licenses](assets) cover Barlow Condensed and IBM Plex. Natural Earth's public-domain [land data](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/) provides the map outline.
