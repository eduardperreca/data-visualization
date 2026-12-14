import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import common as c  # noqa: E402


def test_coalition_lookup():
    assert c.coalition("DC") == "Centro"
    assert c.coalition(" LEGA ") == "Centro Destra"
    assert c.coalition("PCI") == "Centro Sinistra"
    assert c.coalition("LISTA SCONOSCIUTA") == "Altro"
    # no party may sit in two areas
    all_parties = [p for ps in c.COALITIONS.values() for p in ps]
    assert len(all_parties) == len(set(all_parties))


def test_election_date():
    assert c.election_date("camera-19480418.txt") == pd.Timestamp("1948-04-18")
    assert c.election_date("Camera-2018_livComune.txt") == pd.Timestamp("2018-03-04")
    assert c.election_date("referendum-2022.csv") == pd.Timestamp("2022-06-12")


def test_polling_units_do_not_double_count():
    # one comune, three lists: ELETTORI/VOTANTI are repeated on every row
    df = pd.DataFrame({"COMUNE": ["A"] * 3 + ["B"] * 2, "ELETTORI": [100] * 3 + [50] * 2,
                       "VOTANTI": [80] * 3 + [40] * 2, "LISTA": ["X", "Y", "Z", "X", "Y"], "VOTI_LISTA": [40, 30, 10, 20, 20]})
    u = c.polling_units(df)
    assert u["ELETTORI"].sum() == 150 and u["VOTANTI"].sum() == 120


def test_effective_parties():
    assert c.effective_parties([50, 50]) == 2
    assert round(c.effective_parties([0.25] * 4), 6) == 4
    assert c.effective_parties([100]) == 1


def test_derived_tables_are_sane():
    t = c.load("camera_turnout")
    assert t["date"].is_unique and len(t) == 19  # 1948..2022, the 1953 duplicate is gone
    assert t["AFFLUENZA"].between(60, 95).all()
    shares = c.coalition_shares().sum(axis=1)
    assert ((shares - 100).abs() < 0.1).all()
