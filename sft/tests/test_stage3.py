import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
SFT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SFT, "stage3"))

import checks3  # noqa: E402
import common3  # noqa: E402
import fewshot  # noqa: E402
import run_questions as rq  # noqa: E402

C = common3.cfg()


def spec(**kw):
    base = {"spec_id": "X_p:1", "passage_id": "X_p", "answer_type": "argument",
            "response_mode": "answer", "template": "integrated_present", "metadata": {},
            "date_phrasing": None, "referent_year": 1872, "publication_date": 1872,
            "referent_date": "1872", "proposed_question": "Why?", "period_contrast": None,
            "span": [2, 3], "context_span": None, "seed": 12345}
    base.update(kw)
    return base


def ex(i, at, t, pid=None, meta=None):
    return {"ex_id": f"3a:{i}", "answer_type": at, "template": t, "passage_id": pid or f"P{i}",
            "metadata": {"date": "1880"} if meta is None else meta, "question": f"Q{i}?",
            "header_style": None}


# ----------------------------------------------------------------- few-shot

POOL = ([ex(i, "argument", "persona") for i in range(5)]
        + [ex(10 + i, "verse", "integrated_present") for i in range(5)]
        + [ex(20, "argument", "integrated_present")]
        + [ex(30, "rule", "period_voiced", meta={})])


def test_fewshot_counts_no_duplicates_deterministic():
    sp = spec(metadata={"date": "1872"})
    a = fewshot.choose(sp, POOL)
    assert len(a) == 6 and len({e["ex_id"] for e in a}) == 6
    assert sum(e["answer_type"] == "argument" for e in a) >= 3
    assert sum(e["template"] == "integrated_present" for e in a) >= 3
    assert a == fewshot.choose(sp, POOL)


def test_fewshot_excludes_own_passage():
    sp = spec(passage_id="P20")
    assert all(e["passage_id"] != "P20" for e in fewshot.choose(sp, POOL))


def test_fewshot_adds_no_metadata_example():
    a = fewshot.choose(spec(metadata={}), POOL)
    assert any(not e["metadata"] for e in a)
    b = fewshot.choose(spec(metadata={"date": "1872"}), POOL)
    assert all(e["metadata"] for e in b)


def test_fewshot_thin_stratum():
    a = fewshot.choose(spec(answer_type="letter", metadata={"date": "1872"}), POOL)
    assert len(a) == 3


def test_render_dict_example_splits_header():
    e = dict(ex(1, "rule", "header_past"), header_style="dict",
             question="{date: 1835}\nWho declares the punishment of treason?")
    out = fewshot.render_examples([e])
    assert "header (added by code): {date: 1835}" in out
    assert "question: Who declares" in out


# ----------------------------------------------------------------- checks

def chk(sp, q):
    return checks3.check(sp, q, C)


@pytest.mark.parametrize("phrase,gran,q", [
    ("1872", "exact", "What did an 1872 treatise say?"),
    ("the 1870s", "decade", "How would a book of the 1870s explain it?"),
    ("around 1873", "around", "In a sermon published around 1873, why?"),
    ("around 1910", "around", "You speak around the year 1910. Why?"),
    ("the late nineteenth century", "century_part", "How would a late-nineteenth-century writer judge it?"),
    ("the middle of the nineteenth century", "century_part", "In the mid-nineteenth century, why?"),
    ("the 1900s", "decade", "How would an essay of the first decade of the twentieth century judge it?"),
])
def test_sampled_date_variants_pass(phrase, gran, q):
    p, _ = chk(spec(metadata={"date": phrase}, date_phrasing=gran), q)
    assert p == []


def test_sampled_date_missing_or_sharpened():
    p, _ = chk(spec(metadata={"date": "the 1870s"}, date_phrasing="decade"), "Why is it so?")
    assert p
    p, w = chk(spec(metadata={"date": "the 1870s"}, date_phrasing="decade"),
               "According to an 1872 book of the 1870s, why?")
    assert p == [] and any("near a sampled" in x for x in w)


def test_unsampled_date_answer_vs_performance():
    q = "How would an 1872 treatise explain the tides?"
    assert chk(spec(), q)[0]                                         # answer type: problem
    assert chk(spec(), "How would a treatise of the 1870s explain it?")[0]
    p, w = chk(spec(answer_type="letter", response_mode="performance"),
               "Write a letter of 1872 from a governor.")
    assert p == [] and w                                             # performance: warning
    p, w = chk(spec(answer_type="short fact"), "In 1872, who governed Alsace?")
    assert p == [] and w
    assert chk(spec(), "Why did Vespucci visit Noronha in 1503?") == ([], [])  # subject date


def test_header_styles():
    hp = None
    for seed in range(100):                       # find one spec of each style
        sp = spec(template="header_past", seed=seed, metadata={"date": "1872"},
                  date_phrasing="exact")
        hp = hp or {}
        hp.setdefault(common3.header_style(sp), sp)
    prose, dct = hp["prose"], hp["dict"]
    assert chk(prose, "Context: a book of 1872.\nWhy?")[0] == []
    assert chk(prose, "Why did it happen in 1872?")[0]
    assert chk(dct, "Why did it happen?")[0] == []                   # date comes from header
    assert chk(dct, "{date: 1872}\nWhy?")[0]
    assert chk(dct, "Context: 1872.\nWhy?")[0]


def test_period_contrast_warning():
    sp = spec(answer_type="short fact", period_contrast="France",
              proposed_question="Which nation governed Alsace?")
    assert any("contrast" in w for w in chk(sp, "Did France or Germany govern Alsace?")[1])


def test_3a_examples_mostly_pass():
    specs = {s["spec_id"]: s for s in common3.read_jsonl(common3.SPECS)}
    rows = common3.read_jsonl(common3.EXAMPLES)
    if not rows:
        pytest.skip("no 3a examples")
    bad = []
    for r in rows:
        q = r["question"]
        if r.get("header_style") == "dict" and q.startswith("{"):
            q = q.split("\n", 1)[1]
        if chk(specs[r["spec_id"]], q)[0]:
            bad.append(r["question"])
    assert len(bad) <= 0.03 * len(rows), bad


# ----------------------------------------------------------------- requests

def test_custom_id_roundtrip_and_format():
    import re
    ids = [s["spec_id"] for s in common3.read_jsonl(common3.SPECS)]
    for k in ids:
        cid = k.replace(":", "__")
        assert re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", cid), k
        assert cid.replace("__", ":") == k


def test_request_states_only_sampled_metadata():
    p = {"sentences": [f"Sentence {i}." for i in range(1, 6)], "para_breaks": [2],
         "meta": {"title": "SECRET TITLE", "genre": "poetry"}}
    sp = spec(metadata={"date": "the 1870s"}, date_phrasing="decade",
              template="source_attributed")
    msg = rq.render_user(sp, p, [])
    assert "metadata to state: date: the 1870s" in msg
    assert "SECRET TITLE" not in msg and "poetry" not in msg
    assert "[span begins] #2" in msg and "#3 Sentence 3. [span ends]" in msg
    msg0 = rq.render_user(spec(), p, [])
    assert "(none: state nothing about the source)" in msg0


def test_pending_resends_problems_once():
    att = {"a": [{"problems": ["x"]}], "b": [{"problems": ["x"]}, {"problems": ["x"]}],
           "c": [{"problems": []}]}
    assert rq.pending(["a", "b", "c", "d"], att) == ["a", "d"]
