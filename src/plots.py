"""Every static chart of the project, saved as PNG in figures/.

    python src/plots.py            # all charts
    python src/plots.py coalizioni # just one
"""
import sys

import matplotlib

matplotlib.use("Agg")  # save only: the old scripts called show() before savefig() and saved blank images
import matplotlib.pyplot as plt

import common as c

plt.rcParams.update({
    "figure.figsize": (10, 5.5), "figure.dpi": 150, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.3, "axes.titleweight": "bold", "axes.titlesize": 14,
})


def _save(fig, name):
    c.FIGURES.mkdir(exist_ok=True)
    fig.tight_layout()
    fig.savefig(c.FIGURES / f"{name}.png")
    plt.close(fig)
    print("figures/" + name + ".png")


# Straight segments between elections: the old cubic interpolation invented values (and overshoots)
# for years when nobody voted.
def affluenza_camera():
    t = c.load("camera_turnout")
    fig, ax = plt.subplots()
    ax.plot(t["date"], t["AFFLUENZA"], marker="o")
    ax.set(title="Affluenza alla Camera dei Deputati, 1948-2022", ylabel="Affluenza (%)")
    last = t.iloc[-1]
    ax.annotate(f"{last['AFFLUENZA']:.1f}%", (last["date"], last["AFFLUENZA"]), xytext=(-10, -18),
                textcoords="offset points", ha="right")
    return fig


def schede_bianche():
    t = c.load("camera_turnout").dropna(subset=["BIANCHE_PCT"])
    fig, ax = plt.subplots()
    ax.plot(t["date"], t["BIANCHE_PCT"], marker="o", color="#555")
    ax.set(title="Schede bianche alla Camera", ylabel="% dei votanti")
    return fig


def affluenza_referendum():
    r = c.load("referendum")
    by_date = r.groupby("date")["AFFLUENZA"].mean()
    fig, ax = plt.subplots()
    ax.axhline(50, color="#d1495b", ls="--", lw=1)
    ax.text(r["date"].min(), 51, "quorum 50%", color="#d1495b")
    ax.plot(by_date.index, by_date.values, color="#999", lw=1, zorder=1)
    for label, mask, color in [("quorum raggiunto", r["QUORUM"] == True, "#3fa34d"),  # noqa: E712
                               ("quorum mancato", r["QUORUM"] == False, "#d1495b"),  # noqa: E712
                               ("costituzionale (senza quorum)", r["QUORUM"].isna(), "#555")]:
        ax.scatter(r.loc[mask, "date"], r.loc[mask, "AFFLUENZA"], color=color, s=25, zorder=2, label=label)
    ax.set(title="Affluenza ai referendum, per quesito", ylabel="Affluenza (%)")
    ax.legend(frameon=False)
    return fig


def coalizioni():
    s = c.coalition_shares()
    fig, ax = plt.subplots()
    for name in ["Centro Destra", "Centro Sinistra", "Centro"]:
        ax.plot(s.index, s[name], marker="o", label=name, color=c.COALITION_COLORS[name])
    ax.axvspan(c.pd.Timestamp("1992-01-01"), c.pd.Timestamp("1994-12-31"), color="#eee", zorder=0)
    ax.text(c.pd.Timestamp("1992-06-01"), 2, "Tangentopoli", fontsize=9, color="#777")
    ax.set(title="Voti per area politica alla Camera", ylabel="% voti di lista")
    ax.legend(frameon=False)
    return fig


def frammentazione():
    enp = c.fragmentation()
    fig, ax = plt.subplots()
    ax.plot(enp.index, enp.values, marker="o", color="#6a4c93")
    ax.set(title="Frammentazione: numero effettivo di partiti (Laakso-Taagepera)", ylabel="1 / Σ p²")
    return fig


def affluenza_regioni_2022():
    df = c.region_turnout_2022()
    fig, ax = plt.subplots(figsize=(9, 7))
    df.plot.barh(ax=ax, width=0.8, color=["#cfd8e3", "#8aa1bd", "#2b59c3"])
    ax.set(title="Politiche 2022: affluenza per regione", xlabel="Affluenza (%)", ylabel="")
    ax.legend(["ore 12", "ore 19", "ore 23 (finale)"], frameon=False, loc="lower right")
    return fig


def sondaggio():
    counts = c.survey()["risposta"].str.replace(r"\s+", " ", regex=True).value_counts(ascending=True)
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.barh(counts.index, counts.values, color="#d1495b")
    ax.set(title=f"Ti senti rappresentato dalla politica attuale? (n={counts.sum()})", xlabel="Risposte")
    return fig


def tweet_per_anno():
    t = c.tweets()
    counts = t.groupby([t["Datetime"].dt.year, "Politico"]).size().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(12, 5.5))
    counts.plot.bar(ax=ax, width=0.85, rot=0)  # aligned by year: the old script assumed equal year ranges
    ax.set(title="Tweet pubblicati per anno", xlabel="", ylabel="Tweet")
    ax.legend(frameon=False, ncol=6)
    return fig


def tweet_engagement():
    g = c.tweets().groupby("Politico").agg(tweet=("Text", "size"), like=("Likes", "median")).sort_values("tweet")
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
    a.barh(g.index, g["tweet"], color="#8aa1bd")
    a.set(title="Tweet totali")
    b.barh(g.index, g["like"], color="#2b59c3")
    b.set(title="Like mediani per tweet")
    return fig


def emozioni():
    e = c.emotions().sort_values("Fear")
    fig, ax = plt.subplots(figsize=(10, 4.5))
    e.plot.barh(stacked=True, ax=ax, width=0.75, colormap="Set2")
    ax.set(title="Emozioni nei tweet (text2emotion)", xlabel="%", ylabel="", xlim=(0, 100))
    ax.legend(frameon=False, ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.15))
    return fig


CHARTS = {f.__name__: f for f in [affluenza_camera, schede_bianche, affluenza_referendum, coalizioni, frammentazione,
                                  affluenza_regioni_2022, sondaggio, tweet_per_anno, tweet_engagement, emozioni]}

if __name__ == "__main__":
    for name in sys.argv[1:] or CHARTS:
        _save(CHARTS[name](), name)
