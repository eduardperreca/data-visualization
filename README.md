# Italian elections, 1948-2022

A visual history of Italian general elections (Chamber of Deputies) from 1948 to 2022: voter turnout, the balance between political areas, party-system fragmentation, referendums, and the Twitter campaigns of the 2022 party leaders.

**Interactive dashboard:** [`docs/index.html`](docs/index.html). Open it in a browser, or publish it with GitHub Pages (Settings → Pages → branch `main`, folder `/docs`).

![Turnout](figures/affluenza_camera.png)

## Quick start

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/build.py       # raw data (~200 MB) -> dataset/derived/*.csv  (~5 s)
.venv/bin/python src/plots.py       # every static chart -> figures/*.png
.venv/bin/python src/dashboard.py   # interactive dashboard -> docs/index.html
.venv/bin/python -m pytest tests    # checks on logic and data
```

`plots.py` also takes a single chart name: `python src/plots.py coalizioni`.

## Gallery

Chart labels are in Italian, like the original project.

### Participation

Turnout fell from 93.8% in the 1950s to 63.8% in 2022. In 2022 the North-South gap is about 20 points: Emilia-Romagna 72%, Calabria 51%.

![Turnout by region, 2022](figures/affluenza_regioni_2022.png)

Blank ballots peaked at 4.2% in 2001, then dropped sharply from 2006, the first election under the 2005 electoral law. No blank-ballot data is available for 1953.

![Blank ballots](figures/schede_bianche.png)

### Political balance

For forty years the Christian Democrats' centre held about half the vote. After the Tangentopoli scandals of 1992-94 the system turned bipolar, and the effective number of parties jumped from about 4 to 7.6.

<p float="left">
  <img src="figures/coalizioni.png" width="49%">
  <img src="figures/frammentazione.png" width="49%">
</p>

### Referendums

Each dot is one question. Until the mid-1990s almost every vote reached the 50% quorum. From 1999 on, most abrogative referendums have failed it (2011 is the exception). Constitutional referendums need no quorum and are shown in grey.

![Referendum turnout](figures/affluenza_referendum.png)

### The 2022 leaders on Twitter

Salvini posted the most by far (about 45k tweets). Conte posted the least but has the highest median likes per tweet.

![Tweets per year](figures/tweet_per_anno.png)
![Tweets and likes](figures/tweet_engagement.png)

Emotion detection (text2emotion on English translations): "fear" dominates for every leader, most of all for Salvini and Calenda.

![Emotions](figures/emozioni.png)

<p float="left">
  <img src="figures/wordcloud_meloni.png" width="49%">
  <img src="figures/wordcloud_salvini.png" width="49%">
</p>

### Survey: "Do you feel represented by current politics?"

A small survey of young voters and non-voters (November 2022, n=65): 40 answered "no" and only 1 answered "yes".

![Survey](figures/sondaggio.png)
![Survey wordcloud](figures/wordcloud_sondaggio.png)

## Layout

```
src/common.py      paths, Eligendo file reader, party -> political area mapping, tidy views
src/build.py       raw data -> dataset/derived/{camera_votes,camera_turnout,referendum}.csv
src/plots.py       static charts (matplotlib)
src/dashboard.py   interactive dashboard (plotly)
src/text.py        wordclouds, emotion analysis, tweet scraper (optional dependencies)
tests/             pytest
dataset/           raw data: Ministry of the Interior (Eligendo), survey, computed emotions
tweets/            leaders' tweets, 2014-2022
presentation/      exam presentation (pptx/pdf) and its images
image/             original charts used in the presentation
```

## Data notes

- Eligendo files have one row per list (and per candidate from 2018 on), so electors and voters repeat on every row. `polling_units()` de-duplicates them before summing.
- `camera-1953.txt` was an identical copy of the 1958 data and distorted 1953, so it was removed.
- The political-area classification (`COALITIONS` in `src/common.py`) follows the original project (e.g. M5S counted as centre-left). A few large lists that previously fell into "Other" were added (PSU, PPI, monarchists, AN, ...).
- Votes are list votes cast in Italy only (the overseas constituency is excluded), so they can differ from official results by a few tenths.
- `snscrape` stopped working when Twitter/X closed its API in 2023. The tweets in `tweets/` are the last available collection.

## License

MIT. See [LICENSE.md](LICENSE.md).
