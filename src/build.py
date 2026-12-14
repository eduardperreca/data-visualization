"""Raw Eligendo exports (~200 MB) -> small tidy tables in dataset/derived/ used by every chart.

    python src/build.py
"""
import pandas as pd

from common import DATA, DERIVED, coalition, election_date, polling_units, read_raw

# Confirmatory constitutional referendums: valid whatever the turnout.
CONSTITUTIONAL = pd.to_datetime(["2001-10-07", "2006-06-25", "2016-12-04", "2020-09-20"])


def camera():
    votes, turnout = [], []
    for path in sorted((DATA / "camera").iterdir()):
        df = read_raw(path)
        date = election_date(path)
        print(f"camera {date.date()}  {path.name}")

        v = df.groupby("LISTA", as_index=False)["VOTI_LISTA"].sum()
        v["PERCENTUALE"] = (v["VOTI_LISTA"] / v["VOTI_LISTA"].sum() * 100).round(3)
        votes.append(v.assign(date=date))

        u = polling_units(df)[["ELETTORI", "VOTANTI", "SCHEDE_BIANCHE"]].sum()
        turnout.append({"date": date, **u.to_dict()})

    votes = pd.concat(votes)
    votes["COALIZIONE"] = votes["LISTA"].map(coalition)
    votes = votes.sort_values(["date", "VOTI_LISTA"], ascending=[True, False])
    votes[["date", "LISTA", "COALIZIONE", "VOTI_LISTA", "PERCENTUALE"]].to_csv(DERIVED / "camera_votes.csv", index=False)

    turnout = pd.DataFrame(turnout).sort_values("date")
    turnout["SCHEDE_BIANCHE"] = turnout["SCHEDE_BIANCHE"].replace(0, float("nan"))  # 1953: not recorded
    turnout["AFFLUENZA"] = (turnout["VOTANTI"] / turnout["ELETTORI"] * 100).round(2)
    turnout["BIANCHE_PCT"] = (turnout["SCHEDE_BIANCHE"] / turnout["VOTANTI"] * 100).round(2)
    turnout.to_csv(DERIVED / "camera_turnout.csv", index=False)


def referendum():
    rows = []
    for path in sorted((DATA / "referendum").iterdir()):
        df = read_raw(path)
        date = election_date(path)
        print(f"referendum {date.date()}  {path.name}")
        if "QUESITO" not in df:  # 2022 export: turnout only, no question text nor yes/no counts
            df["QUESITO"] = "Referendum giustizia n. " + df["NUM_REFERENDUM"].astype(str)
        df = polling_units(df, by=["NUM_REFERENDUM"])
        cols = [c for c in ["ELETTORI", "VOTANTI", "NUMVOTISI", "NUMVOTINO"] if c in df]
        q = df.groupby(["NUM_REFERENDUM", "QUESITO"], as_index=False)[cols].sum(min_count=1)
        rows.append(q.assign(date=date))

    df = pd.concat(rows)
    df["AFFLUENZA"] = (df["VOTANTI"] / df["ELETTORI"] * 100).round(2)
    df["SI_PCT"] = (df["NUMVOTISI"] / (df["NUMVOTISI"] + df["NUMVOTINO"]) * 100).round(2)
    df["QUORUM"] = (df["AFFLUENZA"] > 50).astype(object)
    df.loc[df["date"].isin(CONSTITUTIONAL), "QUORUM"] = None
    cols = ["date", "NUM_REFERENDUM", "QUESITO", "ELETTORI", "VOTANTI", "AFFLUENZA", "SI_PCT", "QUORUM"]
    df[cols].sort_values(["date", "NUM_REFERENDUM"]).to_csv(DERIVED / "referendum.csv", index=False)


if __name__ == "__main__":
    DERIVED.mkdir(exist_ok=True)
    camera()
    referendum()
