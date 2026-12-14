# Elezioni italiane, 1948-2022

Visualizzazione delle elezioni politiche italiane (Camera dei Deputati) dal 1948 al 2022: affluenza, equilibri tra aree politiche, frammentazione del sistema partitico, referendum e campagne su Twitter dei leader del 2022.

**Dashboard interattiva:** [`docs/index.html`](docs/index.html). Aprila nel browser, oppure pubblicala con GitHub Pages (Settings → Pages → branch `main`, cartella `/docs`).

![Affluenza](figures/affluenza_camera.png)

## Avvio rapido

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/build.py       # dati grezzi (~200 MB) -> dataset/derived/*.csv  (~5 s)
.venv/bin/python src/plots.py       # tutti i grafici statici -> figures/*.png
.venv/bin/python src/dashboard.py   # dashboard interattiva -> docs/index.html
.venv/bin/python -m pytest tests    # controlli su logica e dati
```

`plots.py` accetta anche il nome di un singolo grafico: `python src/plots.py coalizioni`.

## Cosa c'è

| Grafico | Domanda |
|---|---|
| `affluenza_camera` | Quanto è calata la partecipazione? (dal 93,8% del 1953-58 al 63,8% del 2022) |
| `affluenza_regioni_2022` | Come cresce l'affluenza durante la giornata, regione per regione? |
| `schede_bianche` | Il voto di protesta in bianco (picco 2001: 4,2%) |
| `coalizioni` | Centro, centro-destra e centro-sinistra nel tempo, e il crollo del 1992-94 |
| `frammentazione` | Numero effettivo di partiti (Laakso-Taagepera): da circa 4 nella Prima Repubblica a 7,6 nel 1994 |
| `affluenza_referendum` | Affluenza per singolo quesito, con soglia del quorum (i costituzionali non hanno quorum) |
| `tweet_per_anno`, `tweet_engagement` | Quanto twittano i leader e quanti like ricevono |
| `emozioni` | Emozioni prevalenti nei tweet (text2emotion su traduzione inglese) |
| `sondaggio`, `wordcloud_*` | Ti senti rappresentato dalla politica attuale? (sondaggio, novembre 2022, n=65) |

<p float="left">
  <img src="figures/coalizioni.png" width="49%">
  <img src="figures/frammentazione.png" width="49%">
  <img src="figures/affluenza_referendum.png" width="49%">
  <img src="figures/emozioni.png" width="49%">
</p>

## Struttura

```
src/common.py      percorsi, lettura dei file Eligendo, mappa partito -> area politica, viste sui dati
src/build.py       dati grezzi -> dataset/derived/{camera_votes,camera_turnout,referendum}.csv
src/plots.py       grafici statici (matplotlib)
src/dashboard.py   dashboard interattiva (plotly)
src/text.py        wordcloud, analisi delle emozioni, scraper dei tweet (dipendenze opzionali)
tests/             pytest
dataset/           dati grezzi: Ministero dell'Interno (Eligendo), sondaggio, emozioni calcolate
tweets/            tweet dei leader 2014-2022
presentation/      presentazione d'esame (pptx/pdf) e relative immagini
image/             grafici originali usati nella presentazione
```

## Note sui dati

- I file Eligendo hanno una riga per lista (e per candidato dal 2018), quindi elettori e votanti si ripetono su ogni riga. `polling_units()` li deduplica prima di sommarli.
- `camera-1953.txt` era una copia identica dei dati del 1958 e falsava il 1953: è stato rimosso.
- La classificazione in aree politiche (`COALITIONS` in `src/common.py`) è quella del progetto originale (ad es. il M5S nel centro-sinistra), con l'aggiunta di alcune liste grandi prima finite in "Altro" (PSU, PPI, monarchici, AN, ecc.).
- I voti sono voti di lista sul territorio nazionale (circoscrizione Estero esclusa), quindi possono differire di qualche decimale dai risultati ufficiali.
- `snscrape` non funziona più dopo la chiusura delle API di Twitter/X nel 2023: i tweet in `tweets/` sono l'ultima raccolta disponibile.

## Licenza

MIT. Vedi [LICENSE.md](LICENSE.md).
