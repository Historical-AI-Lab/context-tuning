import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "stage1a"))

from common1a import cfg  # noqa: E402
from extract_passages import clean, flags, in_dict, dictionary  # noqa: E402
from make_batches import assign  # noqa: E402
from render import (approved_types, codebook_md_types, render_system,  # noqa: E402
                    render_user, CODEBOOK_MD)
from schema import FIELD_ORDER, RESPONSE_SCHEMA, prune, validate  # noqa: E402

TYPES = {"description": "answer", "short fact": "answer", "reply": "performance", "narration": "performance"}


def opp(**kw):
    o = {"answer_type": "description", "new": False, "span": [1, 2], "context_span": None,
         "anchor": "x", "standalone": "yes", "question": "q?", "fit": "strong",
         "why_not_existing": None, "period_contrast": None}
    o.update(kw)
    return o


def test_validate_ok():
    assert validate({"opportunities": [opp()], "reject_reason": None}, 5, TYPES, False) == []


def test_validate_rules():
    v = lambda o, blind=False: validate({"opportunities": [o], "reject_reason": None}, 5, TYPES, blind)
    assert v(opp(span=[4, 6]))                                   # beyond passage
    assert v(opp(span=[3, 2]))                                   # reversed
    assert v(opp(answer_type="sermon outline"))                  # unknown, not new
    assert v(opp(answer_type="sermon outline", new=True))        # new without reason
    assert not v(opp(answer_type="sermon outline", new=True, why_not_existing="closest is argument"))
    assert not v(opp(answer_type="narration", standalone="no"))    # standalone not enforced
    v20 = lambda o: validate({"opportunities": [o], "reject_reason": None}, 20, TYPES, False)
    assert not v20(opp(span=[1, 15])) and v20(opp(span=[1, 16]))  # cap is 15 sentences
    assert v(opp(answer_type="reply"))                           # no context span
    assert not v(opp(answer_type="reply", context_span=[1, 1], span=[2, 2]))
    assert v(opp(), blind=True)                                  # blind must be new
    assert not v(opp(new=True), blind=True)
    assert v(opp(answer_type="short fact"))                      # no period contrast
    assert not v(opp(answer_type="short fact", period_contrast="Pleistocene"))


def test_validate_empty_needs_reason():
    assert validate({"opportunities": [], "reject_reason": None}, 5, TYPES, False)
    assert not validate({"opportunities": [], "reject_reason": "index"}, 5, TYPES, False)


def test_codebook_types_match_registry():
    md = open(CODEBOOK_MD).read()
    assert codebook_md_types(md) == approved_types()
    text, h = render_system(False)
    assert "Worked example A" in text and "period_contrast" in text and len(h) == 12
    assert "Discovery-codebook.md" not in text


def test_schema_order_matches_codebook_examples():
    import json
    import re
    md = open(CODEBOOK_MD).read()
    assert list(RESPONSE_SCHEMA["properties"]["opportunities"]["items"]["properties"]) == FIELD_ORDER
    blocks = re.findall(r'^\{"opportunities".*?\}\n', md, re.S | re.M)
    assert len(blocks) >= 5
    for b in blocks:
        d = json.loads(b)
        assert list(d) == ["opportunities", "reject_reason"]
        for o in d["opportunities"]:
            assert list(o) == FIELD_ORDER
            assert (o["period_contrast"] is not None) == (o["answer_type"] == "short fact")


def test_additions_land_before_how_to_apply():
    import render
    reg = render.load_registry() + [{"name": "rule", "mode": "answer", "status": "approved",
                                     "added_in_batch": 2, "definition": "A binding provision."}]
    orig = render.load_registry
    render.load_registry = lambda: reg
    try:
        text, _ = render.render_system(False)
    finally:
        render.load_registry = orig
    assert text.index("**rule:** A binding provision.") < text.index("## How to apply this codebook")


def test_render_user_format():
    meta = {"title": "Intermarriage", "date": "1839", "gender": "male", "nationality": "British",
            "occupation": "physiologist", "genre": "treatise", "audience": ""}
    t = render_user(meta, ["One.", "Two.", "Three."], [2])
    assert t == ("title: Intermarriage\ndate: 1839\nauthor gender: male\n"
                 "author nationality: British\nauthor occupation: physiologist\n"
                 "genre: treatise\npassage text:\n\n#1 One. #2 Two.\n\n#3 Three.\n")


def test_clean_and_dict():
    assert clean("ex- ample  of\nit") == "example of it"
    assert clean("North- West") == "North- West"
    d = dictionary()
    assert in_dict("walked", d) and in_dict("churches", d) and not in_dict("fhort", d)


def test_flags():
    fc = cfg()["passages"]["flags"]
    good = [{"text": "The cabbage is a plant found near the sea coast of England.", "bpb": 1.0}]
    bad = [{"text": "12 34 56 7.8 9.0 12", "bpb": 2.0}]
    assert flags(good, 1.5, fc)["fails"] == []
    assert {"digits", "bpb"} <= set(flags(bad, 1.5, fc)["fails"])


def test_assign_separates_books():
    p = pd.DataFrame({"passage_id": [f"B{i}_{s}" for s in (0, 1) for i in range(250)],
                      "barcode": [f"B{i}" for s in (0, 1) for i in range(250)],
                      "slot": [s for s in (0, 1) for _ in range(250)]})
    out = assign(p, 100, 0.15, 1)
    assert out.groupby("barcode").batch.nunique().min() == 2
    assert out.batch.value_counts().max() <= 101
    assert abs(out.blind.mean() - 0.15) < 0.02


def test_short_title():
    from extract_passages import short_title
    assert short_title("Witch hill: a history of Salem witchcraft") == "Witch hill"
    assert short_title("Intermarriage; or, The mode in which") == "Intermarriage"
    assert short_title("London in ... : illustrated with bird's eye views") == "London in"          # HathiTrust elision of the year; trailing dots go
    assert short_title("The practical angler; or, The art of trout-fishing") == "The practical angler"
    assert short_title("Common white grubs [Lachnosterna spp.]") == "Common white grubs [Lachnosterna spp.]"
    assert short_title("Letters on music, to a lady") == "Letters on music, to a lady"


def test_windows_sentence_target():
    import random
    from extract_passages import windows
    pc = cfg()["passages"]
    long_s = "word " * 25
    short_s = "word " * 8
    paras = [{"sents": [long_s.strip() + "."] * 5} for _ in range(20)]
    for s, e, parts in windows(paras, pc, random.Random(1)):
        n = sum(len(x) for _, x in parts)
        assert n == 16                                    # 16 x 25 words = 400 >= 250
    paras = [{"sents": [short_s.strip() + "."] * 3} for _ in range(40)]
    for s, e, parts in windows(paras, pc, random.Random(1)):
        n = sum(len(x) for _, x in parts)
        assert n == 24                                    # short sentences: run to the cap
    from extract_passages import short_title
    assert short_title("A system of natural philosophy, in which the principles") == "A system of natural philosophy"
    assert short_title("Recollections of a happy life, being the autobiography") == "Recollections of a happy life"
    assert short_title("Inventory of the pictures ... being for the most part") == "Inventory of the pictures"


def test_prune_drops_short_fact_without_contrast():
    good = opp(answer_type="short fact", period_contrast="Pleistocene")
    bad = opp(answer_type="short fact")
    other = opp()
    resp = {"opportunities": [other, bad, good], "reject_reason": None}
    dropped = prune(resp)
    assert dropped == [bad] and resp["opportunities"] == [other, good]
    assert not validate(resp, 20, TYPES, blind=False)


def test_prune_all_dropped_supplies_reject_reason():
    resp = {"opportunities": [opp(answer_type="short fact")], "reject_reason": None}
    assert len(prune(resp)) == 1 and resp["opportunities"] == []
    assert resp["reject_reason"] and not validate(resp, 20, TYPES, blind=False)
