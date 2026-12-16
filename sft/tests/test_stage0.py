"""Unit tests for sft/stage0/rules.py and allocate.py (plan 2.8).

    cd sft && /Users/tunder/Dropbox/python/py310hf/bin/python3 -m pytest tests -q
"""
import json
import os
import sys

import pandas as pd
import pytest
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "stage0"))

from rules import (Occ, dup_groups, genre_confidence, genre_display, pair_cap,  # noqa: E402
                   pick_nationality, pick_occupation, resolve_date)
from allocate import allocate  # noqa: E402

with open(os.path.join(HERE, "..", "config", "stage0.yaml")) as f:
    CFG = yaml.safe_load(f)


# ---- dates ------------------------------------------------------------------------

@pytest.mark.parametrize("fpub,p,birth,death,expect", [
    (1872, 0.92, 1820, 1890, (1872, "ok")),              # ordinary
    (1892, 0.92, 1783, 1859, (None, "posthumous")),      # Irving's Columbus, 33 years late
    (1857, 0.59, 1564, 1616, (None, "low_conf_date")),   # Shakespeare Works, low p_fpub
    (1857, 0.95, 1564, 1616, (None, "posthumous")),      # ...and even if confident
    (1865, 0.90, 1800, 1860, (1860, "death_year")),      # D2: within 10 years -> death year
    (1870, 0.90, 1800, 1860, (1860, "death_year")),      # exactly 10 years
    (1871, 0.90, 1800, 1860, (None, "posthumous")),      # 11 years
    (1835, 0.90, 1760, 1828, (None, "out_of_range")),    # death year before 1831 (D1)
    (1825, 0.90, 1790, 1850, (None, "out_of_range")),    # D1
    (1931, 0.90, 1880, None, (None, "out_of_range")),
    (1880, 0.90, 1875, None, (None, "implausible_date")),
    (1880, None, None, None, (None, "low_conf_date")),
    (None, 0.9, None, None, (None, "no_date")),
    (1880, 0.90, None, None, (1880, "ok")),              # unknown life dates
])
def test_resolve_date(fpub, p, birth, death, expect):
    assert resolve_date(fpub, p, birth, death, CFG) == expect


# ---- genre ------------------------------------------------------------------------

RG = {"poe.t.poems": ("poetry",), "tre.t.treatise": ("treatise",),
      "txt.t.textbook": ("textbook",), "his.t.history_of": ("history",),
      "bio.655.biography": ("biography",), "pol.650.woman_question": ("politics",)}


def gj(**votes):
    return json.dumps({"genre": votes, "audience": {"juvenileaudience": 0}})


def test_genre_conf_levels():
    assert genre_confidence(gj(), "none", "", RG) == 0
    assert genre_confidence(gj(poetry=1, history=1), "tie", "poe.t.poems|his.t.history_of", RG) == 0
    assert genre_confidence(gj(poetry=1), "poetry", "poe.t.poems", RG) == 1
    assert genre_confidence(gj(poetry=2), "poetry", "poe.t.poems|lex.poetry", RG) == 3
    # precedence-resolved exact tie with two votes: 2 (strict lead needed for 3)
    assert genre_confidence(gj(drama=2, poetry=2), "drama", "dra.655.drama|lex.drama", RG) == 2
    # 1-1 tie resolved by precedence: 1
    assert genre_confidence(gj(textbook=1, treatise=1), "textbook", "tre.t.treatise|txt.t.textbook", RG) == 1
    # winner resting only on fallback evidence: 0
    assert genre_confidence(gj(treatise=1), "treatise", "fallback:lcclass.treatise", RG) == 0


def test_genre_display():
    o = {"holy": "holy text"}
    assert genre_display("fiction", "novel", o) == "fiction (novel)"
    assert genre_display("religion", "holy", o) == "religion (holy text)"
    assert genre_display("fiction", "", o) == "fiction"
    assert genre_display("tie", "", o) == ""


# ---- nationality ------------------------------------------------------------------

NAT = {"United States": ("US", "American"),
       "United Kingdom of Great Britain and Ireland": ("GB", "British"),
       "Scotland": ("GB", "British"), "Irish Free State": ("IE", "Irish"),
       "British Raj": ("", ""), "France": ("FR", "French")}


def test_nationality():
    assert pick_nationality([], NAT, CFG) == ("", "", "none")
    assert pick_nationality(["Scotland"], NAT, CFG) == ("GB", "British", "ok")
    assert pick_nationality(["United Kingdom of Great Britain and Ireland", "Scotland"], NAT, CFG) \
        == ("GB", "British", "ok")
    assert pick_nationality(["United Kingdom of Great Britain and Ireland", "British Raj"], NAT, CFG) \
        == ("GB", "British", "ok")                        # ignored label drops out
    assert pick_nationality(["United Kingdom of Great Britain and Ireland", "Irish Free State"], NAT, CFG) \
        == ("IE", "Irish", "ok")                          # resolve pair
    assert pick_nationality(["United States", "United Kingdom of Great Britain and Ireland"], NAT, CFG) \
        == ("", "", "ambiguous")
    assert pick_nationality(["Ancient Rome"], NAT, CFG) == ("", "", "unmapped")


# ---- occupation -------------------------------------------------------------------

OCC = {
    "writer": Occ("writer", "", "LITERARY", 9, True, False),
    "novelist": Occ("novelist", "", "LITERARY", 2, False, False),
    "poet": Occ("poet", "", "LITERARY", 2, False, False),
    "playwright": Occ("dramatist", "", "LITERARY", 2, False, False),
    "journalist": Occ("journalist", "", "JOURNALISM", 2, False, False),
    "botanist": Occ("botanist", "", "SCIENCE", 1, False, False),
    "court reporter": Occ("", "", "", 9, False, True),
    "Anglican priest": Occ("clergyman", "", "CLERGY", 1, False, False),
    "cleric": Occ("clergyman", "", "CLERGY", 1, False, False),
    "geologist": Occ("geologist", "", "SCIENCE", 1, False, False),
    "head teacher": Occ("headmaster", "headmistress", "TEACHER", 2, False, False),
    "statesperson": Occ("statesman", "stateswoman", "POLITICS", 1, False, False),
}
FREQ = {"writer": 100, "novelist": 50, "poet": 40, "dramatist": 30, "journalist": 30,
        "botanist": 10, "clergyman": 20, "geologist": 5}


def occ(labels, genre="treatise", gender="male"):
    return pick_occupation(labels, OCC, genre, gender, FREQ, CFG)["occupation_display"]


def test_occupation_genre_agreement_and_two_terms():
    # Example D of the codebook: a geology treatise by a cleric
    assert occ(["cleric", "geologist"], "treatise") == "geologist and clergyman"
    # same author, a volume of sermons
    assert occ(["Anglican priest", "geologist"], "religion") == "clergyman and geologist"


def test_occupation_generic_suppressed_and_dropped():
    assert occ(["writer", "novelist"], "fiction") == "novelist"
    assert occ(["writer"], "fiction") == "writer"
    assert occ(["court reporter"], "fiction") == ""


def test_occupation_long_profile_gets_one_term():
    # Dickens-like profile: no second term from a noisy list
    labels = ["writer", "novelist", "journalist", "playwright", "botanist", "court reporter"]
    assert occ(labels, "fiction") == "novelist"


def test_occupation_wrong_literary_genre_not_primary():
    # Bret Harte: no "novelist" label; "poet" must not describe a novel
    assert occ(["writer", "poet", "playwright"], "fiction") == "writer"
    assert occ(["writer", "poet", "journalist"], "fiction") == "journalist"
    assert occ(["poet", "novelist"], "poetry") == "poet"


def test_occupation_female_terms():
    assert occ(["head teacher"], "textbook", "female") == "headmistress"
    assert occ(["statesperson"], "politics", "female") == "stateswoman"
    assert occ(["statesperson"], "politics", "male") == "statesman"


# ---- dedup, caps ------------------------------------------------------------------

def test_dup_groups():
    bcs = ["A", "B", "C", "D", "E"]
    dups = [["B"], [], ["Z"], [], []]                     # Z not present: ignored
    cl = ["w1|1850", "", "w2|1870", "w2|1870", ""]
    g = dup_groups(bcs, dups, cl)
    assert g["A"] == g["B"] == "A"
    assert g["C"] == g["D"] == "C"
    assert g["E"] == "E"


def test_pair_cap():
    assert pair_cap(None) == 3
    assert pair_cap(10_000) == 3
    assert pair_cap(40_000) == 6
    assert pair_cap(5_000_000) == 8


# ---- allocation -------------------------------------------------------------------

def test_allocate_meets_total_and_respects_supply():
    rows = []
    for g, n in (("fiction", 50), ("diary", 3)):
        for i in range(n):
            rows.append({"barcode": f"{g}{i}", "genre_top": g, "date": 1840 + (i % 5) * 10,
                         "juvenile": "n"})
    vol = pd.DataFrame(rows)
    t = {"genres": {"fiction": 1, "diary": 1}, "decades": {1840: 1, 1850: 1, 1860: 1, 1870: 1, 1880: 1},
         "juvenile_share": 0.0}
    al = allocate(vol, 20, t)
    assert al.allocated.sum() == 20
    assert (al.allocated <= al.available).all()
    assert al[al.stratum_genre == "diary"].allocated.sum() == 3   # all supply used


# ---- serial volume years ------------------------------------------------------------

from rules import serial_year  # noqa: E402


@pytest.mark.parametrize("desc,rights,start,expect", [
    ("v.45 pt.3 1910", "1910", 1873, (1910, "enumcron")),
    ("1890/91", "1890", 1850, (1890, "enumcron")),
    ("v.12 (1883-1884)", "", 1850, (1883, "enumcron")),
    ("no.3 (Mar. 1884)", "9999", 1880, (1884, "enumcron")),
    ("v.45", "1902", 1873, (1902, "rights_date")),
    ("v.45", "1873", 1873, (None, "")),               # rights date is just the start year
    ("", "9999", 1873, (None, "")),
    ("v.1000-1050", "", 1873, (None, "")),            # page/volume numbers are not years
])
def test_serial_year(desc, rights, start, expect):
    assert serial_year(desc, rights, start) == expect
