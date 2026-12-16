import json
import os
import random
import re
import sys
from collections import Counter

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
SFT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SFT, "stage2"))
sys.path.insert(0, os.path.join(SFT, "stage1d"))
sys.path.insert(0, os.path.join(SFT, "codebook"))

import render  # noqa: E402
import schema1d as s1d  # noqa: E402
from build_specs import (FIELDS, TEMPLATES, adjust_band, available, build, cells,  # noqa: E402
                         cfg as cfg2, flip, rates, template_weights)
from dates import century_part, phrase_date  # noqa: E402


# ----------------------------------------------------------------- 1c / 1d

def test_production_codebook_matches_registry():
    text, h = render.render_production()
    assert len(h) == 12 and "**rule:**" in text and "Production-codebook.md" not in text
    types = render.approved_types(production=True)
    assert len(types) == 16 and types["rule"] == "answer"
    assert "rule" not in render.approved_types()             # discovery set unchanged


def test_discovery_prompt_unchanged():
    assert render.render_system(False)[1] == "0e66bdd653d2"


def test_production_examples_follow_schema():
    md = open(render.PRODUCTION_MD).read()
    assert '"new"' not in md and "why_not_existing" not in md
    blocks = re.findall(r'^\{"referent_date".*?\}\n', md, re.S | re.M)
    assert len(blocks) == 6                                    # cabbage + A-E
    types = s1d.production_types()
    for b in blocks:
        d = json.loads(b)
        assert list(d) == s1d.TOP_ORDER and s1d.referent_year(d["referent_date"])
        for o in d["opportunities"]:
            assert list(o) == s1d.FIELD_ORDER and o["answer_type"] in types
        assert not s1d.validate(d, 13)


def opp(**kw):
    o = {"answer_type": "description", "anchor": "x", "span": [1, 2], "context_span": None,
         "standalone": "yes", "period_contrast": None, "question": "q?", "fit": "strong"}
    o.update(kw)
    return o


def test_validate_production():
    v = lambda o, rd="1854": s1d.validate({"referent_date": rd, "opportunities": [o],
                                            "reject_reason": None}, 10)
    assert not v(opp())
    assert v(opp(), rd="about the 1850s")                     # no leading year
    assert not v(opp(), rd="-370; Xenophon, translated 1890")
    assert v(opp(answer_type="sermon outline"))
    assert not v(opp(answer_type="rule"))
    assert v(opp(answer_type="reply"))
    assert v(opp(span=[9, 11]))


def test_schema_enum_and_order():
    sc = s1d.response_schema()
    assert list(sc["properties"]) == s1d.TOP_ORDER
    items = sc["properties"]["opportunities"]["items"]
    assert list(items["properties"]) == s1d.FIELD_ORDER
    assert len(items["properties"]["answer_type"]["enum"]) == 16


@pytest.mark.parametrize("s,y", [("1854", 1854), ("-370; Xenophon", -370), (" 1794; sermon", 1794),
                                 ("c. 1850", None), (None, None)])
def test_referent_year(s, y):
    assert s1d.referent_year(s) == y


# ----------------------------------------------------------------- Stage 2

C = cfg2()
VOL_FULL = {"genre_assertable": True, "genre_display": "treatise", "occupation_display": "physician",
            "nationality_demonym": "British", "gender": "male", "juvenile": "n", "genre_top": "treatise"}


def test_available_respects_missing_fields():
    v = dict(VOL_FULL, genre_assertable=False, occupation_display=None, nationality_demonym=float("nan"))
    assert set(available(v)) == {"date", "gender"}
    assert available(dict(VOL_FULL, juvenile="y"))["audience"] == "juvenile"


def test_flip_rates_and_cap():
    mc = C["metadata"]
    rng = random.Random(1)
    n = 100_000
    cnt, over = Counter(), 0
    rt = rates(mc, "answer", VOL_FULL)
    av = available(VOL_FULL)
    for _ in range(n):
        f = flip(av, dict(rt, gender=0.0), 99, rng)       # uncapped: raw rates
        cnt.update(f)
        over += len(flip(av, rt, mc["max_fields"], rng)) > 3
    assert over == 0
    for f, want in (("date", 0.75), ("genre", 0.4), ("occupation", 0.2), ("nationality", 0.2)):
        assert abs(cnt[f] / n - want) < 0.01
    assert rates(mc, "performance", VOL_FULL)["genre"] == 0.9
    assert rates(mc, "answer", dict(VOL_FULL, genre_top="travel"))["nationality"] == 0.3
    assert rates(mc, "answer", dict(VOL_FULL, juvenile="y"))["audience"] == 0.8


def test_template_zero_weights():
    tc = C["templates"]
    w = template_weights(tc, "performance", ["date", "genre"])
    assert w["header_past"] == 0 and w["period_voiced"] == 0 and w["persona"] > 0
    w = template_weights(tc, "answer", [])
    assert {k for k, v in w.items() if v} == {"integrated_present", "period_voiced"}
    w = template_weights(tc, "answer", ["genre"])
    assert w["persona"] == 0 and w["period_voiced"] == 1 and w["source_attributed"] == 2


def test_century_parts_and_phrasing():
    dc = C["dates"]
    assert century_part(1850, dc) == "the middle of the nineteenth century"
    assert century_part(1833, dc) is None and century_part(1835, dc) is None
    assert century_part(1836, dc) == "the middle of the nineteenth century"
    assert century_part(1900, dc) is None and century_part(1931, dc) is None
    assert century_part(1925, dc) == "the early twentieth century"
    rng = random.Random(0)
    kinds = Counter()
    for _ in range(20_000):
        k, p = phrase_date(1887, dc, rng)
        kinds[k] += 1
        if k == "around":
            y = int(p.split()[-1])
            assert abs(y - 1887) in (2, 3)
        if k == "decade":
            assert p == "the 1880s"
    assert abs(kinds["exact"] / 20_000 - 0.5) < 0.015
    k, p = phrase_date(1834, dict(dc, weights={"century_part": 1}), rng)
    assert (k, p) == ("decade", "the 1830s")


def _opps(n, types=("description", "narration", "rule")):
    return [{"opp_id": f"B{i}_p:{i % 3}", "passage_id": f"B{i}_p", "barcode": f"B{i}",
             "answer_type": types[i % len(types)], "anchor": "a", "span": [1, 2],
             "context_span": None, "standalone": "yes", "period_contrast": None,
             "question": "q?", "fit": "strong", "referent_date": "1870", "referent_year": 1870,
             "publication_date": 1870} for i in range(n)]


def test_build_specs_band_and_reproducibility():
    modes = render.approved_types(production=True)
    opps = _opps(3000)
    vols = {f"B{i}": dict(VOL_FULL) if i % 2 else {"juvenile": "n"} for i in range(3000)}
    specs, info = build(opps, vols, C, modes)
    lo, hi = C["metadata"]["no_metadata_band"]
    share = sum(not x["metadata"] for x in specs) / len(specs)
    assert lo <= share <= hi and info["no_metadata"]["after"] == round(share, 4)
    for x in specs:
        assert len(x["metadata"]) <= 3
        if not x["metadata"]:
            assert x["template"] in ("integrated_present", "period_voiced")
        if "date" in x["metadata"]:
            assert x["template"] != "period_voiced"
        if x["response_mode"] == "performance":
            assert x["template"] != "header_past"
        assert set(x["metadata"]) <= set(available(vols[x["barcode"]]))
    again, _ = build(list(reversed(opps)), vols, C, modes)
    assert [x["spec_id"] for x in again] == [x["spec_id"] for x in specs]
    assert again == specs
    cs = cells(specs, 1)
    assert len({tuple(x["cell"]) for x in cs}) == len(cs)
    assert all(x["cell"] == [x["template"], x["answer_type"]] for x in cs)


def test_band_blanks_when_too_few_empty():
    mc = C["metadata"]
    specs = [{"_fields": ["date"]} for _ in range(1000)]
    ctx = [({"date": "referent"}, {f: 0.0 for f in FIELDS}) for _ in range(1000)]
    info = adjust_band(specs, ctx, mc, random.Random(0))
    assert info == {"before": 0.0, "after": 0.075}
