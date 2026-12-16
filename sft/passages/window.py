"""Passage windowing shared by Stage 1a (discovery) and Stage 1b (production).

Moved out of stage1a/extract_passages.py (plan: sft/stage1b-2-plan.md, 1.1). Behaviour that is
new in 1b (paragraph snapping) is switched on by config, and is off in stage1a.yaml, so the
discovery passages regenerate unchanged.
"""
from __future__ import annotations

import math
import random
import re
from functools import lru_cache

import numpy as np
import pandas as pd

ABBREVS = ["mr", "mrs", "dr", "st", "rev", "viz", "i.e", "e.g", "vol", "chap", "no", "messrs",
           "esq", "capt", "col", "gen", "lieut", "prof", "hon", "sir", "fig", "pp", "ch", "art",
           "sec", "jan", "feb", "aug", "sept", "oct", "nov", "dec", "co", "ibid", "cf", "ult",
           "inst", "jun", "sen", "jr", "sr", "ft", "in", "lb", "oz", "u.s", "n.y", "&c", "etc"]


@lru_cache(maxsize=1)
def sentence_tokenizer():
    from nltk.tokenize import PunktTokenizer
    tok = PunktTokenizer("english")
    tok._params.abbrev_types.update(ABBREVS)
    return tok


@lru_cache(maxsize=1)
def dictionary() -> frozenset:
    with open("/usr/share/dict/words") as f:
        return frozenset(w.strip().lower() for w in f)


HYPHEN = re.compile(r"(?<=[a-z])- (?=[a-z])")
WORD = re.compile(r"[A-Za-z]+")


def clean(text: str) -> str:
    """Rejoin words broken across lines ("ex- ample") and normalize whitespace."""
    return HYPHEN.sub("", " ".join(text.split()))


def in_dict(w: str, d: frozenset) -> bool:
    w = w.lower()
    if w in d or len(w) <= 2:
        return True
    for suf, rep in (("s", ""), ("es", ""), ("ed", ""), ("ed", "e"), ("ing", ""), ("ing", "e"),
                     ("ly", ""), ("ies", "y"), ("ied", "y"), ("er", ""), ("est", "")):
        if w.endswith(suf) and w[: -len(suf)] + rep in d:
            return True
    return False


def features(text: str, bpbs: list[float] | None = None) -> dict:
    """Rule features of a stretch of text (no thresholds applied)."""
    chars = re.sub(r"\s", "", text)
    letters = [ch for ch in chars if ch.isalpha()]
    words = WORD.findall(text)
    d = dictionary()
    bpbs = [b for b in (bpbs or []) if not math.isnan(b)]
    return {
        "digit_density": round(sum(ch.isdigit() for ch in chars) / max(len(chars), 1), 4),
        "caps_share": round(sum(ch.isupper() for ch in letters) / max(len(letters), 1), 4),
        "dict_rate": round(sum(in_dict(w, d) for w in words) / max(len(words), 1), 4),
        "mean_bpb": round(float(np.mean(bpbs)), 4) if bpbs else None,
    }


def flags(paras: list[dict], vol_p90: float, fc: dict) -> dict:
    """Rule features for a window, and which thresholds it fails. Every rule is reported in
    `fails`; which of them reject a window is the caller's choice (1b: `reject_on`)."""
    text = " ".join(p["text"] for p in paras)
    f = features(text, [p["bpb"] for p in paras])
    f = {"digit_density": f["digit_density"], "caps_share": f["caps_share"],
         "dict_rate": f["dict_rate"],
         "shortpara_share": round(sum(len(p["text"].split()) < 8 for p in paras) / len(paras), 4),
         "mean_bpb": f["mean_bpb"]}
    fails = []
    if f["digit_density"] > fc["max_digit_density"]:
        fails.append("digits")
    if f["caps_share"] > fc["max_caps_share"]:
        fails.append("caps")
    if f["dict_rate"] < fc["min_dict_rate"]:
        fails.append("dict")
    if f["shortpara_share"] > fc["max_shortpara_share"]:
        fails.append("shortpara")
    if fc.get("bpb_above_volume_p90") and f["mean_bpb"] is not None and vol_p90 \
            and f["mean_bpb"] > vol_p90:
        fails.append("bpb")
    f["fails"] = fails
    return f


def _snap(paras: list[dict], parts: list, pc: dict) -> list:
    """Align a window's end with a paragraph break when one is close (plan 1.3).

    Extend to the end of the current paragraph if it ends within `para_snap` more sentences
    and the caps allow; otherwise cut back to the last break if it lies within the last
    `para_snap` sentences and the window stays long enough; otherwise leave it."""
    k = pc.get("para_snap", 0)
    if not k or not parts:
        return parts
    last_i, last = parts[-1]
    full = paras[last_i]["sents"]
    rest = full[len(last):]
    if not rest:                                     # already ends on a paragraph break
        return parts
    ns = sum(len(x) for _, x in parts)
    words = sum(len(s.split()) for _, x in parts for s in x)
    if len(rest) <= k and ns + len(rest) <= pc["max_sentences"] and \
            words + sum(len(s.split()) for s in rest) < pc["max_words"]:
        return parts[:-1] + [(last_i, list(full))]
    if len(parts) > 1 and len(last) <= k:
        ns2 = ns - len(last)
        w2 = words - sum(len(s.split()) for s in last)
        if ns2 >= pc["min_sentences"] and w2 >= pc["min_words"]:
            return parts[:-1]
    return parts


def windows(paras: list[dict], pc: dict, rng: random.Random) -> list[tuple[int, int, list]]:
    """Random candidate windows: (start, end_exclusive, [(para_idx, sentences)]).

    A window starts at a paragraph and takes sentences, paragraph by paragraph, until it
    has target_sentences and at least min_words (so passages of short sentences run
    longer), stopping early at max_sentences or before max_words. The last paragraph may
    be cut at a sentence boundary, unless `para_snap` moves the cut to a nearby paragraph
    break. A window needs min_sentences and min_words to count."""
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
            parts = _snap(paras, parts, pc)
            out.append((s, parts[-1][0] + 1, parts))
    return out


def join_parts(parts: list) -> tuple[list[str], list[int]]:
    """Flatten window parts into (sentences, para_breaks)."""
    sents, breaks = [], []
    for j, (_, ss) in enumerate(parts):
        if j:
            breaks.append(len(sents))
        sents.extend(ss)
    return sents, breaks


def ends_on_break(paras: list[dict], parts: list) -> bool:
    last_i, last = parts[-1]
    return len(last) == len(paras[last_i]["sents"])


TITLE_CUT = re.compile(r"\s*(?:[;:]\s|\s\.\.\.\s|,\s+or,\s|,\s+(?:in which|being|containing|comprising|embracing|including|designed|illustrated|with)\b)")


def short_title(t: str) -> str:
    """Main title only, as in the codebook's worked examples: cut at the first colon or
    semicolon ("Witch hill: a history of Salem witchcraft" -> "Witch hill")."""
    t = t.strip()
    main = TITLE_CUT.split(t, maxsplit=1)[0].strip().rstrip(" /:;,.")
    return main or t.rstrip(" /:;,.")


def meta_block(row) -> dict:
    """Display metadata, in the exact codebook vocabulary. Blank fields are omitted later."""
    def s(x):
        return "" if pd.isna(x) else str(x)
    return {
        "title": short_title(s(row.title)),
        "date": str(int(row.date)) if not pd.isna(row.date) else "",
        "gender": s(row.gender),
        "nationality": s(row.nationality_demonym),
        "occupation": s(row.occupation_display),
        "genre": s(row.genre_display) if bool(row.genre_assertable) else "",
        "audience": "juvenile" if s(row.juvenile) == "y" else "",
    }
