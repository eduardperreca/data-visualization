"""Interactive dashboard -> docs/index.html (open it locally or serve docs/ with GitHub Pages).

    python src/dashboard.py
"""
import html

import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

import common as c

# Shared look; each chart can still override any of these.
pio.templates["elezioni"] = go.layout.Template(layout=dict(
    height=460, margin=dict(l=50, r=20, t=60, b=40), hovermode="x unified",
    font=dict(family="Inter, system-ui, sans-serif")))
pio.templates.default = "plotly_white+elezioni"


def turnout():
    t = c.load("camera_turnout")
    fig = go.Figure(go.Scatter(x=t["date"], y=t["AFFLUENZA"], mode="lines+markers", name="Affluenza",
                               line=dict(color="#2b59c3", width=3)))
    fig.add_bar(x=t["date"], y=t["BIANCHE_PCT"], name="Schede bianche (% votanti)", yaxis="y2",
                marker_color="#bbb", width=1e10)
    return fig.update_layout(title="Affluenza alla Camera e schede bianche", yaxis_title="Affluenza (%)",
                             yaxis2=dict(overlaying="y", side="right", range=[0, 20], dtick=5, showgrid=False,
                                         title="Bianche (%)"),
                             legend=dict(orientation="h", y=-0.12))


def coalitions():
    s = c.coalition_shares().reset_index().melt("date", var_name="Area", value_name="Voti (%)")
    fig = px.area(s, x="date", y="Voti (%)", color="Area", color_discrete_map=c.COALITION_COLORS,
                  category_orders={"Area": ["Centro Sinistra", "Centro", "Centro Destra", "Altro"]})
    fig.add_vrect(x0="1992-01-01", x1="1994-12-31", fillcolor="#000", opacity=0.06, line_width=0,
                  annotation_text="Tangentopoli", annotation_position="top left")
    return fig.update_layout(title="Voti per area politica (area impilata = 100%)", xaxis_title=None)


def winners():
    v = c.load("camera_votes")
    w = v.loc[v.groupby("date")["PERCENTUALE"].idxmax()].assign(
        Anno=lambda d: d["date"].dt.year.astype(str), Etichetta=lambda d: d["LISTA"].str.slice(0, 26))
    fig = px.bar(w, x="Anno", y="PERCENTUALE", color="COALIZIONE", text="Etichetta", hover_name="LISTA",
                 color_discrete_map=c.COALITION_COLORS, labels={"PERCENTUALE": "Voti (%)", "Anno": ""})
    fig.update_traces(textposition="inside", textangle=-90, insidetextanchor="start")
    fig.update_xaxes(categoryorder="category ascending")
    return fig.update_layout(title="Il primo partito di ogni elezione", hovermode="closest", legend_title=None)


def fragmentation():
    enp = c.fragmentation()
    fig = go.Figure(go.Scatter(x=enp.index, y=enp.round(2), mode="lines+markers", line=dict(color="#6a4c93", width=3),
                               name="Partiti effettivi"))
    return fig.update_layout(title="Frammentazione: numero effettivo di partiti (1 / Σ p²)", yaxis_title="Partiti effettivi")


def referendum():
    r = c.load("referendum")
    r["Esito"] = r["QUORUM"].map({True: "Quorum raggiunto", False: "Quorum mancato"}).fillna("Costituzionale (senza quorum)")
    r["Quesito"] = r["QUESITO"].str.slice(0, 70)
    fig = px.scatter(r, x="date", y="AFFLUENZA", color="Esito", hover_name="Quesito",
                     hover_data={"SI_PCT": ":.1f", "date": "|%d %b %Y", "Esito": False},
                     color_discrete_map={"Quorum raggiunto": "#3fa34d", "Quorum mancato": "#d1495b",
                                         "Costituzionale (senza quorum)": "#555"},
                     labels={"AFFLUENZA": "Affluenza (%)", "SI_PCT": "Sì (%)", "date": "Data"})
    fig.add_hline(y=50, line_dash="dash", line_color="#d1495b", annotation_text="quorum 50%")
    return fig.update_traces(marker_size=10).update_layout(title="Referendum: affluenza per quesito", hovermode="closest",
                                                           xaxis_title=None)


def regions():
    df = c.region_turnout_2022().round(1)
    fig = go.Figure()
    # widest bar first, so each later checkpoint sits on top: reads like a progress bar
    for col, color in [("Ore 23", "#2b59c3"), ("Ore 19", "#8aa1bd"), ("Ore 12", "#cfd8e3")]:
        fig.add_bar(x=df[col], y=df.index, name=col, orientation="h", marker_color=color)
    return fig.update_layout(title="Politiche 2022: affluenza per regione durante la giornata", height=640,
                             barmode="overlay", hovermode="y unified", xaxis_title="Affluenza (%)")


def tweets():
    t = c.tweets()
    m = t.groupby([t["Datetime"].dt.tz_convert(None).dt.to_period("M").dt.to_timestamp(), "Politico"]).size().rename("Tweet").reset_index()
    fig = px.line(m, x="Datetime", y="Tweet", color="Politico")
    fig.add_vline(x="2018-03-04", line_dash="dot", line_color="#999")
    fig.add_vline(x="2022-09-25", line_dash="dot", line_color="#999")
    return fig.update_layout(title="Tweet al mese per politico (linee: elezioni 2018 e 2022)", xaxis_title=None)


def emotions():
    e = c.emotions().round(1).reset_index(names="Politico").melt("Politico", var_name="Emozione", value_name="%")
    fig = px.bar(e, x="%", y="Politico", color="Emozione", orientation="h", color_discrete_sequence=px.colors.qualitative.Set2)
    return fig.update_layout(title="Emozioni nei tweet (text2emotion)", hovermode="y unified", barmode="stack")


SECTIONS = [
    ("Partecipazione", "Dal 93% degli anni '50 al 64% del 2022: l'affluenza è crollata soprattutto dopo il 2008.", [turnout, regions]),
    ("Equilibri politici", "Il sistema bloccato della Prima Repubblica, poi il terremoto del 1992-94.", [coalitions, winners, fragmentation]),
    ("Referendum", "Ogni punto è un quesito. Dagli anni 2000 il quorum diventa la vera battaglia.", [referendum]),
    ("Social", "Quanto e come scrivono su Twitter i leader della campagna 2022.", [tweets, emotions]),
]


def main():
    parts, first = [], True
    for title, blurb, charts in SECTIONS:
        parts.append(f"<section><h2>{html.escape(title)}</h2><p>{html.escape(blurb)}</p>")
        for chart in charts:
            parts.append(f'<div class="card">{chart().to_html(full_html=False, include_plotlyjs="cdn" if first else False)}</div>')
            first = False
        parts.append("</section>")

    out = c.ROOT / "docs" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(PAGE.replace("{body}", "\n".join(parts)), encoding="utf-8")
    print(out.relative_to(c.ROOT))


PAGE = """<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Elezioni italiane 1948-2022</title>
<style>
  body{margin:0;font:16px/1.5 Inter,system-ui,sans-serif;background:#f6f7f9;color:#1d1d1f}
  header{padding:48px 24px 24px;max-width:1100px;margin:auto}
  h1{font-size:2.4rem;margin:0 0 8px} h2{margin:40px 0 4px} header p,section>p{color:#555;margin:0 0 16px}
  section{max-width:1100px;margin:auto;padding:0 24px}
  .card{background:#fff;border-radius:12px;box-shadow:0 1px 3px rgba(0,0,0,.08);padding:8px;margin-bottom:20px}
  footer{max-width:1100px;margin:40px auto;padding:0 24px;color:#888;font-size:.85rem}
</style></head><body>
<header><h1>Elezioni italiane, 1948-2022</h1>
<p>Affluenza, equilibri politici, referendum e campagne social. Dati: Ministero dell'Interno (Eligendo), Twitter.</p></header>
{body}
<footer>Generato da <code>src/dashboard.py</code>. Aree politiche secondo la classificazione in <code>src/common.py</code>.</footer>
</body></html>
"""

if __name__ == "__main__":
    main()
