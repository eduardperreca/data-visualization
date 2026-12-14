"""Shared paths, raw-data loaders and the party -> coalition mapping."""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "dataset"
DERIVED = DATA / "derived"
TWEETS = ROOT / "tweets"
FIGURES = ROOT / "figures"

POLITICIANS = {
    "tweetsGiorgiaMeloni": "Meloni",
    "tweetsmatteosalvinimi": "Salvini",
    "tweetsEnricoLetta": "Letta",
    "tweetsGiuseppeConteIT": "Conte",
    "tweetsCarloCalenda": "Calenda",
    "tweetsmatteorenzi": "Renzi",
}

COALITION_COLORS = {"Centro Destra": "#2b59c3", "Centro Sinistra": "#d1495b", "Centro": "#3fa34d", "Altro": "#9e9e9e"}

# Political-area assignment used by the original analysis (one source of truth now).
COALITIONS = {
    "Centro Destra": [
        "BLOCCO NAZIONALE", "MSI", "SVP", "SVP - PATT", "PRI-P.RAD.", "LEGA NORD", "MSI-DN", "CENTRO CRIST.DEM.",
        "FORZA ITALIA", "PANNELLA-SGARBI", "LISTA PANNELLA", "CCD-CDU", "PANNELLA-BONINO", "IL POPOLO DELLA LIBERTA'",
        "MOVIMENTO PER L'AUTONOMIA ALL.PER IL SUD", "LA DESTRA - FIAMMA TRICOLORE", "FIAMMA TRICOLORE",
        "NOI CON L'ITALIA - UDC", "FRATELLI D'ITALIA CON GIORGIA MELONI", "FRATELLI D'ITALIA",
        "LEGA PER SALVINI PREMIER", "LEGA", "CASAPOUND ITALIA", "IL POPOLO DELLA FAMIGLIA", "ITALEXIT PER L'ITALIA",
        "ITALIA SOVRANA E POPOLARE", "ALLEANZA NAZIONALE", "LEGA LOMBARDA",
        # added in the refactor: big lists the original lists left in "Altro"
        "P.NAZ.MONARCHICO", "P.MONARCHICO POP.", "PDIUM", "P.NAZ.MON.ALL.D.LAV.",
    ],
    "Centro Sinistra": [
        "UNITA' SOCIALISTA", "PCI", "PSI", "PCI-PSI-PDUP", "PDS", "RIFONDAZIONE COMUNISTA", "FEDERAZIONE DEI VERDI",
        "DEM.CRIST.-NUOVO PSI", "LA RETE-MOV.DEM.", "ALLEANZA DEMOCRATICA", "POP-SVP-PRI-UD-PRODI",
        "RINNOVAMENTO IT-DINI", "PARTITO SOCIALISTA", "DEMOCRATICI SINISTRA", "LA MARGHERITA", "IL GIRASOLE",
        "PARTITO DEMOCRATICO", "PARTITO DEMOCRATICO - ITALIA DEMOCRATICA E PROGRESSISTA",
        "DI PIETRO ITALIA DEI VALORI", "MOVIMENTO 5 STELLE", "MOVIMENTO 5 STELLE BEPPEGRILLO.IT",
        "RIVOLUZIONE CIVILE", "SINISTRA ECOLOGIA LIBERTA'", "CENTRO DEMOCRATICO",
        "IMPEGNO CIVICO LUIGI DI MAIO - CENTRO DEMOCRATICO", "+EUROPA", "ITALIA EUROPA INSIEME",
        "CIVICA POPOLARE LORENZIN", "LIBERI E UGUALI", "ALLEANZA VERDI E SINISTRA", "POTERE AL POPOLO!",
        "UNIONE POPOLARE CON DE MAGISTRIS", "UNIONE POP.", "LA SINISTRA L'ARCOBALENO", "L'ULIVO", "DC-PCI-PSI-PSDI",
        "DC-UV-RV-PSDI", "DC-PSDI-PRI", "FR.DEMOCR.POPOLARE", "PARTITO COMUNISTA ITALIANO",
        "PSU", "PSIUP", "DEM.PROL", "LISTA VERDE", "LISTA DI PIETRO", "COMUNISTI ITALIANI", "LA ROSA NEL PUGNO",
    ],
    "Centro": [
        "DC", "PSDI", "PLI", "PRI", "PLI-PRI-PSDI", "UNIONE DI CENTRO", "SCELTA CIVICA CON MONTI PER L'ITALIA",
        "FUTURO E LIBERTA'", "AZIONE - ITALIA VIVA - CALENDA", "NOI MODERATI/LUPI - TOTI - BRUGNARO - UDC",
        "PARTITO ANIMALISTA - UCDL - 10 VOLTE MEGLIO",
        "P.POPOLARE ITALIANO", "PATTO SEGNI", "DEMOCRAZIA EUROPEA",
    ],
}
_COALITION_OF = {party: c for c, parties in COALITIONS.items() for party in parties}


def coalition(lista: str) -> str:
    return _COALITION_OF.get(str(lista).strip(), "Altro")


# Files whose name carries only the year: official election day.
_KNOWN_DATES = {"Camera-2018_livComune": "2018-03-04", "camera-2022dss": "2022-09-25", "referendum-2022": "2022-06-12"}


def election_date(path) -> pd.Timestamp:
    stem = Path(path).stem
    if stem in _KNOWN_DATES:
        return pd.Timestamp(_KNOWN_DATES[stem])
    return pd.to_datetime(re.search(r"\d{8}", stem).group(), format="%Y%m%d")


# Columns that change per list/candidate; every other column identifies a polling unit
# (comune, or comune x collegio), whose ELETTORI/VOTANTI are repeated on every list row.
_PER_LIST = {"LISTA", "VOTI_LISTA", "COGNOME", "NOME", "ALTRO NOME", "DATA_NASCITA", "LUOGO_NASCITA", "SESSO",
             "VOTI_CANDIDATO", "VOTI CANDIDATO", "VOTI SOLO CANDIDATO",
             "NUM_REFERENDUM", "QUESITO", "NUMVOTISI", "NUMVOTINO"}
_NUMERIC = ["ELETTORI", "VOTANTI", "SCHEDE_BIANCHE", "VOTI_LISTA", "NUMVOTISI", "NUMVOTINO"]


def read_raw(path) -> pd.DataFrame:
    """Read an Eligendo export (semicolon, latin-1) with normalised column names and numeric counts."""
    df = pd.read_csv(path, sep=";", encoding="latin-1", low_memory=False)
    df = df.rename(columns={"SKBIANCHE": "SCHEDE_BIANCHE", "NUMERO_REFERENDUM": "NUM_REFERENDUM",
                            "ELETTOR_IMASCHI": "ELETTORI_MASCHI"})
    for col in _NUMERIC:
        if col in df:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def polling_units(df: pd.DataFrame, by=()) -> pd.DataFrame:
    """One row per polling unit (per `by` group), so ELETTORI/VOTANTI can be summed without double counting."""
    key = [c for c in df.columns if c not in _PER_LIST] + list(by)
    return df.drop_duplicates(subset=key)


def load(name: str) -> pd.DataFrame:
    """Load a table produced by build.py."""
    return pd.read_csv(DERIVED / f"{name}.csv", parse_dates=["date"])


def effective_parties(shares) -> float:
    """Laakso-Taagepera effective number of parties: 1 / sum(p_i^2), shares as fractions or %."""
    s = pd.Series(shares, dtype=float)
    p = s / s.sum()
    return float(1 / (p ** 2).sum())


# ---- tidy views used by plots.py and dashboard.py -------------------------------------------

def coalition_shares() -> pd.DataFrame:
    """date x coalition, % of valid list votes."""
    v = load("camera_votes")
    return v.pivot_table(index="date", columns="COALIZIONE", values="PERCENTUALE", aggfunc="sum", fill_value=0)


def fragmentation() -> pd.Series:
    """Effective number of parties per election."""
    v = load("camera_votes")
    return v.groupby("date")["VOTI_LISTA"].apply(effective_parties).rename("ENP")


def region_turnout_2022() -> pd.DataFrame:
    """Camera 2022 turnout % by region at the three official checkpoints."""
    df = pd.read_csv(DATA / "affluenze" / "AffluenzaCamere2022.csv", sep=";", encoding="utf-8-sig")
    g = df.groupby("REGIONE")[["Elettori", "Ore 12", "Ore 19", "Ore 23"]].sum()
    return g[["Ore 12", "Ore 19", "Ore 23"]].div(g["Elettori"], axis=0).mul(100).sort_values("Ore 23")


def tweets() -> pd.DataFrame:
    frames = [pd.read_csv(TWEETS / f"{key}.csv").assign(Politico=name) for key, name in POLITICIANS.items()]
    df = pd.concat(frames, ignore_index=True)
    df["Datetime"] = pd.to_datetime(df["Datetime"], utc=True)
    return df


def emotions() -> pd.DataFrame:
    """politician x emotion, % (output of text.py emotions)."""
    rows = {}
    for path in sorted((DATA / "emotions").glob("*.csv")):
        key = path.stem.removeprefix("emotion").removesuffix("SentimentalAnalysis")
        rows[POLITICIANS[key]] = pd.read_csv(path).set_index("Emotion")["Percentage"]
    return pd.DataFrame(rows).T


def survey() -> pd.DataFrame:
    """'Ti senti rappresentato dalla politica attuale?' (Google Form, Nov 2022)."""
    return pd.read_csv(DATA / "sondaggio.csv", header=0, names=["timestamp", "punteggio", "risposta", "motivazione"])
