import json
import os
import random
import sys
from collections import Counter

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
SFT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SFT, "stage1b"))

from common1b import cfg, check_frozen, file_sha256  # noqa: E402
from heads import strip_heads  # noqa: E402
from minhash import near_duplicates  # noqa: E402
from window import clean, ends_on_break, windows  # noqa: E402


def _old_windows(paras, pc, rng):
    """The Stage 1a windowing as it was before the move to passages/window.py."""
    n = len(paras)
    out, tried = [], set()
    for _ in range(pc["candidates_per_book"] * 3):
        if len(out) >= pc["candidates_per_book"] or len(tried) >= n:
            break
        s = rng.randrange(n)
        if s in tried:
            continue
        tried.add(s)
        parts, words, ns, e, done = [], 0, 0, s, False
        while e < n and not done:
            keep = []
            for x in paras[e]["sents"]:
                w = len(x.split())
                if words + w > pc["max_words"] or ns >= pc["max_sentences"]:
                    done = True
                    break
                keep.append(x)
                words += w
                ns += 1
                if ns >= pc["target_sentences"] and words >= pc["min_words"]:
                    done = True
                    break
            if keep:
                parts.append((e, keep))
                e += 1
            if not keep:
                break
        if ns >= pc["min_sentences"] and words >= pc["min_words"]:
            out.append((s, e, parts))
    return out


def _random_paras(seed, n=60):
    r = random.Random(seed)
    return [{"sents": [("w " * r.randint(4, 40)).strip() + "." for _ in range(r.randint(1, 9))]}
            for _ in range(n)]


def test_windows_unchanged_without_snap():
    sys.path.insert(0, os.path.join(SFT, "stage1a"))
    from common1a import cfg as cfg1a
    pc = cfg1a()["passages"]
    assert not pc.get("para_snap")
    for seed in range(30):
        paras = _random_paras(seed)
        assert windows(paras, pc, random.Random(seed)) == _old_windows(paras, pc, random.Random(seed))


PC = {"target_sentences": 16, "min_words": 250, "max_sentences": 24, "max_words": 900,
      "min_sentences": 12, "candidates_per_book": 1, "para_snap": 3}
S = ("word " * 20).strip() + "."          # 20 words


def test_snap_extends_to_paragraph_end():
    paras = [{"sents": [S] * 10}, {"sents": [S] * 8}]        # target falls 2 before the end
    w = [x for x in windows(paras, dict(PC, candidates_per_book=2), random.Random(0)) if x[0] == 0]
    s, e, parts = w[0]
    assert sum(len(x) for _, x in parts) == 18 and ends_on_break(paras, parts)


def test_snap_cuts_back_to_break():
    paras = [{"sents": [S] * 14}, {"sents": [S] * 10}]       # target is 2 into paragraph 2
    w = [x for x in windows(paras, dict(PC, candidates_per_book=2), random.Random(0)) if x[0] == 0]
    s, e, parts = w[0]
    assert sum(len(x) for _, x in parts) == 14 and e == 1 and ends_on_break(paras, parts)


def test_snap_leaves_distant_breaks():
    paras = [{"sents": [S] * 8}, {"sents": [S] * 20}]        # break 8 back, end 12 ahead
    w = [x for x in windows(paras, dict(PC, candidates_per_book=2), random.Random(0)) if x[0] == 0]
    s, e, parts = w[0]
    assert sum(len(x) for _, x in parts) == 16 and not ends_on_break(paras, parts)


def test_snap_respects_caps():
    paras = [{"sents": [S] * 10}, {"sents": [S] * 9}]        # extending would pass max_words
    pc = dict(PC, max_words=330, min_words=250)               # 16 x 20 = 320 < 330 < 18 x 20
    w = [x for x in windows(paras, dict(pc, candidates_per_book=2), random.Random(0)) if x[0] == 0]
    s, e, parts = w[0]
    assert sum(len(x) for _, x in parts) == 16


HEADS = [
    ("place a Vicar Apo- 224 SYRIANS AND ROMAN CATHOLICS COME TO OPEN RUPTURE. stolic in his see.",
     "place a Vicar Apostolic in his see."),
    ("its face value, 144 THE CITIZEN AND THE JURY and looks for further evidence.",
     "its face value, and looks for further evidence."),
    ("an iron deter- MENTAL AND PHYSICAL LABOR GIVE POWER. 83 mination, and comes",
     "an iron determination, and comes"),
    ("A Vicar Apo- 224 stolic was sent.", "A Vicar Apostolic was sent."),
]
KEEP = [
    "He served in the CIVIL WAR 1861 and after.",
    "WATCH NO. 4255 was found in the case.",
    "CHAPTER XVII. 1734 was a year of trouble.",
    "lo sno dnioqga 1. BE IT ENACTED by the Senate and General Assembly.",
    "a large part of the excess K L FIGURE 6. of bromine evaporated.",
    "the formula, subtract- 2 eq. carbonic acid from it.",
    "met according to adjournment. SATURDAY, MAY 22, it was opened with prayer.",
    "letters: April 20, April 22, May 20 THE STANDARD of wages.",
    "MALICE, PRESUMPTION OF. See CRIMINAL LAW, 8. and so on.",
    "CORPORA AMYLACEA, ii, 694 CORPUS LUTEUM, ii, 695 and so on.",
    "Paid in, $121,871 COST, EARNINGS, EXPENSES, ETC. and more.",
    "Royal Bone Phosphate ANALYSES OF LICENSED FERTILIZERS NITROGEN 0.18 0.42 0.19",
    "Sentences as Models. By A. C. WEBB. 25 cts. THE MODEL ETYMOLOGY.",
    "Continued. 995 MORRIS, WILLIAM. News from Nowhere.",
    "the county. QUESTIONS AND EXERCISES 1. Bound accurately the county.",
    "e. g. Isaiah ix. 5, 7, and 2 SAMUEL XXIV. 1-5. Houb.",
    "HAPPY the souls to Jesus joined. C. WESLEY. 854 HAPPY the souls",
    "the excess of FAIRS ACT. 31 & 32 VICT. CAP. 51. SUMMARY.",
]


@pytest.mark.parametrize("text,want", HEADS)
def test_heads_removed(text, want):
    out, rem = strip_heads([text])
    assert clean(out[0]) == want and rem


@pytest.mark.parametrize("text", KEEP)
def test_heads_kept(text):
    out, rem = strip_heads([text])
    assert out[0] == text and not rem


def test_lone_capital_after_head_stays():
    out, rem = strip_heads(["located within one block. Page 48 EMPLOYEES OF THE PLANT A very large portion"])
    assert out[0].endswith("A very large portion")


def test_rule_a_recurrence():
    paras = [f"Some text here. {n} THE HISTORY OF ROME More text follows." for n in (2, 4, 6)]
    out, rem = strip_heads(paras)
    assert all("HISTORY" not in p for p in out) and {r["rule"] for r in rem} == {"A"}
    out, rem = strip_heads(paras[:2])                  # two occurrences: not a running head
    assert not rem


def test_minhash_finds_reprint():
    base = " ".join(f"word{i}" for i in range(300))
    texts = [base, base.replace("word5 ", "wordx "), " ".join(f"other{i}" for i in range(300))]
    pairs = near_duplicates(texts)
    assert [(i, j) for i, j, _ in pairs] == [(0, 1)]


def test_check_frozen(tmp_path):
    p, h = tmp_path / "p.jsonl", tmp_path / "p.sha256"
    p.write_text('{"a": 1}\n')
    h.write_text(file_sha256(str(p)) + "  p.jsonl\n")
    assert check_frozen(str(p), str(h))
    p.write_text('{"a": 2}\n')
    with pytest.raises(SystemExit):
        check_frozen(str(p), str(h))


def test_volume_passage_end_to_end():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "extract_1b", os.path.join(SFT, "stage1b", "extract_passages.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    volume_passage = mod.volume_passage
    c = cfg()
    sent = "The cabbage is a plant that grows near the sea coast of England and Scotland."
    paras = []
    for i in range(40):
        body = " ".join([sent] * 6)
        if i == 20:
            body = body.replace("coast of", "coast 88 THE GARDENER'S MANUAL of", 1)
        paras.append(f'<p data-language="eng" data-bpb="1.0">{body}</p>')
    stats = Counter()
    r = volume_passage("TEST1", "".join(paras), 2.0, {"title": "T"}, c, stats)
    assert r["passage_id"] == "TEST1_p" and 12 <= len(r["sentences"]) <= 24
    assert r["ends_on_break"] and not r["flags"]["fails"]
    assert stats["heads_removed"] == 1
    assert all("GARDENER" not in s for s in r["sentences"])
    assert json.dumps(r)
