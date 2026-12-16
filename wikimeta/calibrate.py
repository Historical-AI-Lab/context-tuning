#!/usr/bin/env python3
"""
calibrate.py
============
Phase D of the validation process: turn the raw component scores in
full_record_list.csv into *calibrated probabilities*, using the manually
annotated validation_sample_annotated.csv as ground truth.

For each judgment you annotated (author_correct, edition_correct, fpub_correct)
this fits a logistic-regression model on the relevant score columns, reports
which columns are most informative and how well the model separates
right/wrong (AUC + a reliability curve), then applies the model to every row of
full_record_list.csv to add calibrated-probability columns (p_author,
p_edition, p_fpub). Finally it prints a precision/recall table so you can pick a
threshold that yields the 40k–70k books you want at your desired precision.

Usage:
    # after filling in validation_sample_annotated.csv
    python wikimeta/calibrate.py
    python wikimeta/calibrate.py --sample wikimeta/validation_sample_annotated.csv \
        --full wikimeta/full_record_list.csv --out wikimeta/full_record_list_calibrated.csv

Requires scikit-learn, numpy, matplotlib (all present in this environment).
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

import numpy as np

from matchlib import fpub_estimate as _fp_est

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    _HAVE_PLT = True
except ImportError:                                # pragma: no cover
    _HAVE_PLT = False

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import cross_val_predict

HERE = Path(__file__).resolve().parent

# Which raw columns feed each correctness model. Kept small — with ~100–200
# labels, a handful of features avoids over-fitting.
FEATURES = {
    "author_correct": [
        "ol_author_sim", "author_qid_bridge", "match_confidence",
        "match_margin", "ol_title_align",
    ],
    "edition_correct": [
        "ol_title_align", "ol_title_evidence", "ol_title_idf_shared",
        "ol_author_sim", "tier_oclc", "tier_lccn", "tier_qid", "year_agree",
    ],
    # precision of the OL author identity — feeds recover_via_ol_qid. Judged
    # separately from edition_correct (same-work?) so a right-book/wrong-person
    # row (translator, editor, anthology) doesn't contaminate the date/dedup
    # calibration.
    "ol_author_correct": [
        "ol_author_sim", "ol_title_evidence", "ol_title_align",
        "has_ol_qid", "tier_oclc", "tier_lccn", "tier_title",
        "year_agree", "ol_title_idf_shared",
    ],
}
# First-pub date is calibrated by *distance* (see fit_fpub), not as one of the
# binary targets above, but reuses the same featurize() columns. p_edition
# quality enters here only as a gated interaction (year_agree_x_olin,
# evidence_x_olin) with the deterministic ol_in_fpub flag, never as a linear
# main effect — p_edition itself already did its job deciding fpub_final.
FPUB_FEATURES = [
    "fpub_spread", "tier_oclc", "age_too_old",
    "year_agree_x_olin", "evidence_x_olin", "title_anthology",
    "text_pvalue",
]
# Pruned against repeated-stratified-CV AUC (100 folds, not a single noisy
# split) on the ~150-label sample, since more annotation wasn't expected at the
# time: age_too_young / has_birth never appeared in any top feature subset and
# had unstable/wrong-signed coefficients; has_work and fpub_n_attest actively
# hurt AUC here (0.793 -> 0.831 mean once both dropped) despite being
# informative for the old binary fpub_correct target — they don't transfer to
# the distance-based label. Left in featurize() (has_birth also gates the age
# hinges) so screening still reports all of them.
#
# title_anthology added after the sample grew to 208 rows: 11 flagged titles
# split 3 reliable / 8 unreliable (Fisher's exact p=0.00013 vs the unflagged
# rate of 164/197 reliable) — kept as a logistic feature rather than a
# name_collapse-style deterministic veto, since that 3-of-11 split (not
# near-0/near-all) is exactly the kind of moderate, well-estimated-by-a-
# coefficient signal logistic regression is for; a hard veto is reserved for
# near-deterministic signals like name_collapse.
#
# text_pvalue added after the sample grew to 250 rows (see
# validation_sample_second_topup.csv / integrate_second_topup.py), once the
# full-text pubdate classifier's per-volume output became available
# (pubdate/score_corpus.py -> corpus_predictions.csv, joined by
# attach_text_predictions()). Screened via screen_fpub_features() (--screen)
# against three siblings computed the same way in featurize() but NOT added
# here: text_delta_q50, text_delta_interval (|fpub_final - text-model
# quantiles|) and text_delta_q50_x_logwc (delta scaled by log(wordcount), to
# test whether text evidence should count more when more text was available
# -- it didn't). Of the five text candidates, only text_pvalue showed a
# strong, stable, correctly-signed coefficient (+0.62 mean, 99% sign-
# consistent across 100 CV folds); mean AUC was flat rather than improved
# (0.851 -> 0.850), which on a 250-row sample most likely reflects the
# baseline already being strong (0.85) and few text/metadata-disagreement
# cases in the sample, not an absence of signal. has_text was ~0 coefficient,
# 54% sign-consistent (uninformative — text coverage is ~100% of the corpus,
# so there's almost no variance to key on). Revisit this screen once more
# annotated reprint/mismatch cases are added.
PROB_COL = {"author_correct": "p_author",
            "edition_correct": "p_edition",
            "ol_author_correct": "p_ol_author",
            "fpub": "p_fpub"}

# Post-calibration policy knobs -------------------------------------------------
VETO_P_AUTHOR = 0.02     # cap p_author when name_collapse fires (see name_collapse)
FPUB_FINAL_COL = "fpub_final"   # emitted first-pub date after the ol_reverted policy


def _num(v, default=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def _name_tokens(s):
    """Count alphabetic name tokens (initials count), so 'Jones, L. H.' -> 3."""
    return len(re.findall(r"[A-Za-z]+", s or ""))


def name_collapse(row) -> float:
    """1.0 when the Wikidata author match collapses a surname+forename record
    down to a bare surname / mononym — e.g. 'Clegg, John Trafford.' -> 'Clegg'.
    Empirically an almost-certain wrong-author signal. Does not fire on a blank
    label (that is the no-match / recovery population, not a collapse) or when
    the match merely reorders/expands the name."""
    orig = _name_tokens(row.get("idi_author"))
    label = _name_tokens(row.get("author_label"))
    return 1.0 if (orig >= 2 and label == 1) else 0.0


AGE_TOO_YOUNG = 15   # writing before this age is implausible
AGE_TOO_OLD = 90     # writing after this age is implausible (but not impossible:
                     # posthumous editions of a classic can carry a correct date)

# Title signals a multi-work anthology ("Collected Works", "Writings of X",
# "Waverley novels") whose catalogued/estimated date often reflects one
# constituent edition rather than true first publication. Deliberately just
# these three nouns, not a broader vocabulary (e.g. not "poems", "essays") —
# see calibrate.py's caller for the empirical case.
TITLE_ANTHOLOGY_RE = re.compile(r"\b(works|writings|novels)\b", re.IGNORECASE)


def title_anthology(row) -> float:
    return 1.0 if TITLE_ANTHOLOGY_RE.search(row.get("title", "") or "") else 0.0


# Full-text pubdate-classifier columns attached from corpus_predictions.csv
# (pubdate/score_corpus.py). Namespaced with a txt_ prefix because the
# predictions file also carries barcode/htid/pub_year/fpub_estimate columns
# that must not clobber full_record_list's own values of the same name.
TEXT_PRED_COLS = {
    "text_status": "txt_status",
    "q50_raw": "txt_q50_raw",
    "q05_conformal": "txt_q05_conf",
    "q95_conformal": "txt_q95_conf",
    "conformal_pvalue": "txt_pvalue",
    "wordcount": "txt_wordcount",
}


def attach_text_predictions(full_rows, path):
    """Join corpus_predictions.csv onto full_rows by htid, writing the
    namespaced txt_* columns (see TEXT_PRED_COLS). Rows with no match, or
    whose text_status != 'ok', get empty txt_* values -- featurize() treats
    that as "no usable text prediction" via has_text. Prints coverage."""
    try:
        pred_rows = list(csv.DictReader(open(path, encoding="utf-8")))
    except FileNotFoundError:
        print(f"\n[text] {path} not found -- skipping text-model features "
              f"(all rows will have has_text=0).")
        return
    by_htid = {r.get("htid", "").strip().lower(): r for r in pred_rows}

    matched = ok = 0
    for r in full_rows:
        h = (r.get("htid") or "").strip().lower()
        p = by_htid.get(h)
        if p is None:
            for dst in TEXT_PRED_COLS.values():
                r[dst] = ""
            continue
        matched += 1
        if p.get("text_status") == "ok":
            ok += 1
        for src, dst in TEXT_PRED_COLS.items():
            r[dst] = p.get(src, "")
    print(f"\n[text] {path}: {len(pred_rows):,} predictions loaded; "
          f"matched {matched:,}/{len(full_rows):,} full records by htid "
          f"({ok:,} with text_status=='ok')")


def featurize(row) -> dict:
    """Derive the modelling features (incl. engineered ones) from a data row."""
    tier = row.get("match_tier", "")
    life = row.get("fpub_life", "")
    pub = _num(row.get("pub_year"), np.nan)
    edy = _num(row.get("ol_edition_year"), np.nan)
    year_agree = 1.0 if (not np.isnan(pub) and not np.isnan(edy)
                         and abs(pub - edy) <= 2) else 0.0
    ol_in_fpub = _num(row.get("ol_in_fpub"), 0.0)

    birth = _num(row.get("wd_birth_year"), np.nan)
    if np.isnan(birth):
        birth = _num(row.get("hathi_birth_year"), np.nan)
    has_birth = 0.0 if np.isnan(birth) else 1.0
    fpub_for_age = _num(row.get(FPUB_FINAL_COL), np.nan)
    if np.isnan(fpub_for_age):
        fpub_for_age = _num(row.get("fpub_estimate"), np.nan)
    if has_birth and not np.isnan(fpub_for_age):
        age = fpub_for_age - birth
        age_too_young = max(0.0, AGE_TOO_YOUNG - age)
        age_too_old = max(0.0, age - AGE_TOO_OLD)
    else:
        age_too_young = 0.0
        age_too_old = 0.0

    # Full-text pubdate-classifier signals (see attach_text_predictions /
    # TEXT_PRED_COLS). Delta baseline is fpub_for_age -- the same fpub_final
    # (falling back to fpub_estimate) value fit_fpub's label measures distance
    # to, so these deltas stay aligned with what the model is actually judging.
    # Usable only when the corpus scorer reported text_status=='ok'; otherwise
    # neutral-filled (has_text=0 lets the logistic offset those rows).
    q50_raw = _num(row.get("txt_q50_raw"), np.nan)
    usable_text = (row.get("txt_status") == "ok") and not np.isnan(q50_raw)
    if usable_text:
        text_pvalue = _num(row.get("txt_pvalue"), 0.5)
        text_delta_q50 = abs(fpub_for_age - q50_raw) if not np.isnan(fpub_for_age) else 0.0
        q05c = _num(row.get("txt_q05_conf"), np.nan)
        q95c = _num(row.get("txt_q95_conf"), np.nan)
        if not np.isnan(fpub_for_age) and not np.isnan(q05c) and not np.isnan(q95c):
            text_delta_interval = max(abs(fpub_for_age - q05c), abs(fpub_for_age - q95c))
        else:
            text_delta_interval = 0.0
        has_text = 1.0
    else:
        text_pvalue = 0.5
        text_delta_q50 = 0.0
        text_delta_interval = 0.0
        has_text = 0.0

    # Evidence-weighted variant: the theory is that a text-model disagreement
    # is more trustworthy the more text it was actually computed from. wordcount
    # is missing for ~40% of corpus rows (all in_training_set==True/OOF rows,
    # plus a chunk of fresh-scored ones); those get 0 like the no-text case
    # rather than a guessed magnitude.
    wc = _num(row.get("txt_wordcount"), np.nan)
    if usable_text and not np.isnan(wc) and wc > 0:
        text_delta_q50_x_logwc = text_delta_q50 * np.log(wc)
    else:
        text_delta_q50_x_logwc = 0.0

    return {
        "ol_author_sim": _num(row.get("ol_author_sim")),
        "author_qid_bridge": 1.0 if row.get("author_qid_bridge") == "True" else 0.0,
        "match_confidence": _num(row.get("match_confidence")),
        "match_margin": _num(row.get("match_margin")),
        "ol_title_align": _num(row.get("ol_title_align")),
        "ol_title_evidence": _num(row.get("ol_title_evidence")),
        "ol_title_idf_shared": _num(row.get("ol_title_idf_shared")),
        "has_ol_qid": 1.0 if (row.get("ol_author_qids") or "").strip() else 0.0,
        "has_work": 1.0 if (row.get("fpub_work") or "").strip() else 0.0,
        "fpub_n_attest": _num(row.get("fpub_n_attest")),
        "fpub_spread": _num(row.get("fpub_spread")),
        "tier_oclc": 1.0 if tier == "oclc" else 0.0,
        "tier_lccn": 1.0 if tier == "lccn" else 0.0,
        "tier_qid": 1.0 if tier == "qid" else 0.0,
        "tier_title": 1.0 if tier == "title" else 0.0,
        "year_agree": year_agree,
        "life_plausible": 1.0 if life == "plausible" else 0.0,
        "life_posthumous": 1.0 if life == "posthumous" else 0.0,
        "name_collapse": name_collapse(row),
        "age_too_young": age_too_young,
        "age_too_old": age_too_old,
        "has_birth": has_birth,
        "ol_in_fpub": ol_in_fpub,
        "year_agree_x_olin": year_agree * ol_in_fpub,
        "evidence_x_olin": _num(row.get("ol_title_evidence")) * ol_in_fpub,
        "text_pvalue": text_pvalue,
        "text_delta_q50": text_delta_q50,
        "text_delta_interval": text_delta_interval,
        "has_text": has_text,
        "text_delta_q50_x_logwc": text_delta_q50_x_logwc,
        "title_anthology": title_anthology(row),
    }


def fit_model(labeled, target):
    """Fit logistic regression for one correctness target.

    `labeled` is a list of (feature_row, judgment_row) pairs: features are read
    from the authoritative full_record_list row (joined on htid), labels from
    the annotated sample row — so the model never depends on which columns the
    annotation sheet happens to carry. Returns (model, feature_names) or None.
    """
    feats = FEATURES[target]
    X, y = [], []
    for feat_row, judg in labeled:
        label = (judg.get(target) or "").strip()
        if label not in ("0", "1"):
            continue
        f = featurize(feat_row)
        X.append([f[name] for name in feats])
        y.append(int(label))
    X, y = np.array(X, dtype=float), np.array(y, dtype=int)
    if len(y) < 20 or len(set(y)) < 2:
        print(f"  [{target}] only {len(y)} usable labels "
              f"({sum(y)} positive) — need >=20 and both classes; skipping.")
        return None

    model = LogisticRegression(max_iter=1000, C=1.0)
    model.fit(X, y)

    # cross-validated probabilities for honest AUC + reliability
    n_splits = min(5, sum(y), len(y) - sum(y))
    try:
        cv_p = cross_val_predict(LogisticRegression(max_iter=1000),
                                 X, y, cv=max(2, n_splits),
                                 method="predict_proba")[:, 1]
        auc = roc_auc_score(y, cv_p)
    except ValueError:
        cv_p, auc = model.predict_proba(X)[:, 1], float("nan")

    print(f"\n[{target}]  n={len(y)}  positive={sum(y)}  CV-AUC={auc:.3f}")
    coefs = sorted(zip(feats, model.coef_[0]), key=lambda kv: -abs(kv[1]))
    print("  informative features (|coef| desc):")
    for name, c in coefs:
        print(f"    {c:+7.3f}  {name}")
    _reliability(target, y, cv_p)
    return model, feats


def _reliability(target, y, p, bins=5):
    print("  reliability (predicted vs observed):")
    edges = np.linspace(0, 1, bins + 1)
    xs, ys = [], []
    for i in range(bins):
        m = (p >= edges[i]) & (p < edges[i + 1] if i < bins - 1 else p <= 1.0)
        if m.sum() == 0:
            continue
        pred, obs = p[m].mean(), y[m].mean()
        xs.append(pred); ys.append(obs)
        print(f"    p≈{edges[i]:.1f}-{edges[i+1]:.1f}  n={m.sum():>3}  "
              f"pred={pred:.2f}  observed={obs:.2f}")
    if _HAVE_PLT and xs:
        plt.figure(figsize=(4, 4))
        plt.plot([0, 1], [0, 1], "k--", lw=1)
        plt.plot(xs, ys, "o-")
        plt.xlabel("predicted P(correct)"); plt.ylabel("observed fraction")
        plt.title(f"reliability: {target}")
        out = HERE / f"reliability_{target}.png"
        plt.tight_layout(); plt.savefig(out, dpi=110); plt.close()
        print(f"    saved {out}")


def _year(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


REVERT_P_EDITION = 0.5   # below this predicted p_edition, distrust the OL edition date


def _fpub_policies(feat_row, judg_row):
    """Return {policy: estimated_year} for one row.
      baseline       — the fpub_estimate the annotator judged against (frozen in
                       the sample row, i.e. pre-work).
      work_corrected — fpub_estimate_wf from the full record (earliest-plausible
                       fold-in of the work date, capped never-later).
      work_trump     — pure override: fpub_work when present, else baseline.
      no_ol          — robust-min over {idi, wd} only, dropping the OL edition
                       year entirely (reconstructed from the stored components).
      ol_reverted    — no_ol when the edition match is untrustworthy (predicted
                       p_edition < REVERT_P_EDITION), else baseline. Requires
                       apply_models() to have populated p_edition on feat_row.
      trust_wd       — the Wikidata first-pub year when present and earlier than
                       baseline (counters the corroboration rule discarding a
                       lone-early true date), else baseline.
    """
    baseline = _year(judg_row.get("fpub_estimate"))
    if baseline is None:                       # sample lacked it; fall back
        baseline = _year(feat_row.get("fpub_estimate"))
    wf = _year(feat_row.get("fpub_estimate_wf"))
    work = _year(feat_row.get("fpub_work"))
    idi = _year(feat_row.get("fpub_idi"))
    wd = _year(feat_row.get("fpub_wd"))
    no_ol = _fp_est(idi, wd, []).year
    if no_ol is None:
        no_ol = baseline
    p_edition = feat_row.get("p_edition")
    revert = p_edition is not None and _num(p_edition, 1.0) < REVERT_P_EDITION
    return {
        "baseline": baseline,
        "work_corrected": wf if wf is not None else baseline,
        "work_trump": work if work is not None else baseline,
        "no_ol": no_ol,
        "ol_reverted": no_ol if revert else baseline,
        "trust_wd": wd if (wd is not None
                           and (baseline is None or wd < baseline)) else baseline,
    }


def fpub_ab_report(labeled, tol):
    """Distance A/B: for annotated rows with a true_fpub, compare the error of
    each estimate policy. This is the 'both calibrations' deliverable — the
    dates as annotated (baseline) vs. corrected with work data, plus the
    OL-revert and trust-wd policies. Call *after* apply_models() so the
    ol_reverted policy can see the predicted p_edition."""
    import statistics
    rows = []
    for feat, judg in labeled:
        tf = _year(judg.get("true_fpub"))
        if tf is None:
            continue
        rows.append((tf, _fpub_policies(feat, judg)))
    print("\n" + "=" * 66)
    print(f"FIRST-PUB DISTANCE A/B  (n={len(rows)} rows with true_fpub)")
    print("=" * 66)
    if not rows:
        print("  No annotated rows carry true_fpub yet — fill true_fpub to run\n"
              "  the distance comparison. (Binary fpub_correct still usable.)")
        return
    pols = ["baseline", "work_corrected", "work_trump",
            "no_ol", "ol_reverted", "trust_wd"]
    print(f"  {'policy':<15}{'medErr':>7}{'meanErr':>9}"
          f"{'±0':>6}{'±1':>6}{'±2':>6}{'±5':>6}{'±9':>6}{'±10':>6}")
    for p in pols:
        errs = [abs(pol[p] - tf) for tf, pol in rows if pol[p] is not None]
        if not errs:
            continue
        hit = lambda k: sum(1 for e in errs if e <= k) / len(errs)
        print(f"  {p:<15}{statistics.median(errs):>7.1f}"
              f"{statistics.mean(errs):>9.2f}"
              f"{hit(0):>6.0%}{hit(1):>6.0%}{hit(2):>6.0%}"
              f"{hit(5):>6.0%}{hit(9):>6.0%}{hit(10):>6.0%}")
    # where does each alternative actually change the outcome vs baseline?
    for p in ("work_corrected", "work_trump", "no_ol", "ol_reverted", "trust_wd"):
        fix = worse = same = changed = 0
        for tf, pol in rows:
            b, w = pol["baseline"], pol[p]
            if b is None or w is None:
                continue
            if w != b:
                changed += 1
                db, dw = abs(b - tf), abs(w - tf)
                fix += dw < db
                worse += dw > db
                same += dw == db
        print(f"  {p} vs baseline: changed {changed} "
              f"→ {fix} improved, {worse} worsened, {same} equal")


# Candidate text-model features from attach_text_predictions/featurize(), not
# yet part of FPUB_FEATURES. screen_fpub_features() decides which (if any)
# earn a place; only survivors should be added to FPUB_FEATURES by hand.
TEXT_FEATURES = ["text_pvalue", "text_delta_q50", "text_delta_interval", "has_text",
                  "text_delta_q50_x_logwc"]


def _fpub_xy(labeled, tol, feature_names):
    """Build (X, y) for the fpub distance-vs-tol label, for an arbitrary
    feature-name list. Shared by fit_fpub and screen_fpub_features so the
    label logic (distance-from-true_fpub, falling back to binary
    fpub_correct) lives in exactly one place. Returns (X, y, label_source)."""
    X, y = [], []
    n_distance = 0
    for feat, judg in labeled:
        tf = _year(judg.get("true_fpub"))
        est = (_year(feat.get(FPUB_FINAL_COL))
               or _year(feat.get("fpub_estimate_wf"))
               or _year(judg.get("fpub_estimate")))
        if tf is not None and est is not None:
            label = 1 if abs(est - tf) <= tol else 0
            n_distance += 1
        else:
            b = (judg.get("fpub_correct") or "").strip()   # fallback
            if b not in ("0", "1"):
                continue
            label = int(b)
        f = featurize(feat)
        X.append([f[name] for name in feature_names])
        y.append(label)
    X, y = np.array(X, dtype=float), np.array(y, dtype=int)
    src = f"distance |err|≤{tol}" if n_distance >= 20 else "binary fpub_correct (fallback)"
    return X, y, src


def fit_fpub(labeled, tol):
    """Calibrated date-confidence: P(|error| ≤ tol) for the *adopted* first-pub
    date (fpub_final, the ol_reverted policy), from featurize() columns. Falls
    back to the binary fpub_correct label if too few rows carry true_fpub.
    Requires add_fpub_final() to have run first so feat rows carry fpub_final.
    Returns (model, FPUB_FEATURES) or None."""
    X, y, src = _fpub_xy(labeled, tol, FPUB_FEATURES)
    if len(y) < 20 or len(set(y)) < 2:
        print(f"\n[fpub] only {len(y)} usable labels ({sum(y)} positive) — "
              f"need >=20 and both classes; skipping p_fpub.")
        return None
    model = LogisticRegression(max_iter=1000)
    model.fit(X, y)
    try:
        cv_p = cross_val_predict(LogisticRegression(max_iter=1000), X, y,
                                 cv=max(2, min(5, sum(y), len(y) - sum(y))),
                                 method="predict_proba")[:, 1]
        auc = roc_auc_score(y, cv_p)
    except ValueError:
        cv_p, auc = model.predict_proba(X)[:, 1], float("nan")
    print(f"\n[fpub]  n={len(y)}  positive={sum(y)}  CV-AUC={auc:.3f}  "
          f"target={src}")
    for name, c in sorted(zip(FPUB_FEATURES, model.coef_[0]), key=lambda kv: -abs(kv[1])):
        print(f"    {c:+7.3f}  {name}")
    _reliability("fpub", y, cv_p)
    return model, FPUB_FEATURES


def screen_fpub_features(labeled, tol, n_splits=5, n_repeats=20, seed=0):
    """Empirically test whether the TEXT_FEATURES candidates earn a place in
    FPUB_FEATURES, before hardcoding any of them in. Mirrors the repeated-CV
    screening already used once to prune FPUB_FEATURES itself (see its module
    comment: "Pruned against repeated-stratified-CV AUC, 100 folds"). Reports
    mean±std AUC for the metadata-only baseline, baseline+each text feature
    alone, baseline+all four, and each leave-one-out from the full set — plus
    per-text-feature coefficient mean/std and fold-to-fold sign-consistency."""
    from sklearn.model_selection import RepeatedStratifiedKFold

    baseline = list(FPUB_FEATURES)
    full_set = baseline + TEXT_FEATURES
    candidates = {"baseline (metadata only)": baseline,
                  "+ all text features": full_set}
    for tf in TEXT_FEATURES:
        candidates[f"+ {tf} only"] = baseline + [tf]
    for tf in TEXT_FEATURES:
        candidates[f"- {tf} (leave-one-out)"] = [f for f in full_set if f != tf]

    print("\n" + "=" * 70)
    print(f"FPUB FEATURE SCREEN  (tol=±{tol}, {n_repeats}x{n_splits}-fold CV)")
    print("=" * 70)
    rkf = RepeatedStratifiedKFold(n_splits=n_splits, n_repeats=n_repeats, random_state=seed)
    for name, feats in candidates.items():
        X, y, src = _fpub_xy(labeled, tol, feats)
        if len(y) < 20 or len(set(y)) < 2:
            print(f"  {name:<30} skipped (n={len(y)})")
            continue
        aucs = []
        for train_idx, test_idx in rkf.split(X, y):
            if len(set(y[train_idx])) < 2 or len(set(y[test_idx])) < 2:
                continue
            m = LogisticRegression(max_iter=1000)
            m.fit(X[train_idx], y[train_idx])
            p = m.predict_proba(X[test_idx])[:, 1]
            aucs.append(roc_auc_score(y[test_idx], p))
        aucs = np.array(aucs)
        print(f"  {name:<30} AUC {aucs.mean():.3f} ± {aucs.std():.3f}  "
              f"(n_folds={len(aucs)}, label={src})")

    print("\n  text-feature coefficient stability (baseline + single feature, per fold):")
    for tf in TEXT_FEATURES:
        feats = baseline + [tf]
        X, y, _ = _fpub_xy(labeled, tol, feats)
        if len(y) < 20 or len(set(y)) < 2:
            continue
        coefs = []
        for train_idx, _ in rkf.split(X, y):
            if len(set(y[train_idx])) < 2:
                continue
            m = LogisticRegression(max_iter=1000)
            m.fit(X[train_idx], y[train_idx])
            coefs.append(m.coef_[0][-1])   # tf is the last feature in feats
        coefs = np.array(coefs)
        sign_consistency = max((coefs > 0).mean(), (coefs < 0).mean())
        print(f"    {tf:<20} coef {coefs.mean():+.4f} ± {coefs.std():.4f}  "
              f"sign-consistent {sign_consistency:.0%}")


def apply_models(full_rows, models):
    for r in full_rows:
        f = featurize(r)
        for target, (model, feats) in models.items():
            x = np.array([[f[name] for name in feats]], dtype=float)
            p = round(float(model.predict_proba(x)[0, 1]), 4)
            # deterministic veto: a surname-only Wikidata match is an almost-certain
            # wrong author regardless of what the logistic thinks. Only ever lowers.
            if target == "author_correct" and f["name_collapse"]:
                p = min(p, VETO_P_AUTHOR)
            r[PROB_COL[target]] = p


def add_fpub_final(full_rows):
    """Write FPUB_FINAL_COL — the adopted first-pub date under the ol_reverted
    policy: fall back to the no-OL estimate (robust-min over idi/wd only) when the
    edition match is untrustworthy (predicted p_edition < REVERT_P_EDITION), else
    keep the baseline fpub_estimate. Requires apply_models() to have populated
    p_edition. Also writes the two deterministic columns downstream feature
    engineering and selection read instead of re-deriving the matching internals:
      fpub_no_ol   — the robust-min over {fpub_idi, fpub_wd}, dropping the OL year.
      ol_in_fpub   — 1 iff fpub_final != fpub_no_ol, i.e. the OL edition year moved
                     the estimate *and* it was kept (the only regime where the OL
                     edition is load-bearing for the date; covers all three regimes:
                     reverted -> 0, immaterial -> 0, moved & kept -> 1).
    Returns the number of rows actually reverted."""
    reverted = 0
    for r in full_rows:
        base = _year(r.get("fpub_estimate"))
        no_ol = _fp_est(_year(r.get("fpub_idi")), _year(r.get("fpub_wd")), []).year
        if no_ol is None:
            no_ol = base
        revert = _num(r.get("p_edition"), 1.0) < REVERT_P_EDITION
        final = no_ol if revert else base
        if revert and final is not None and final != base:
            reverted += 1
        r[FPUB_FINAL_COL] = final if final is not None else ""
        r["fpub_no_ol"] = no_ol if no_ol is not None else ""
        r["ol_in_fpub"] = 1 if (final is not None and no_ol is not None
                                 and final != no_ol) else 0
    print(f"  {FPUB_FINAL_COL}: reverted {reverted:,} rows to the no-OL estimate "
          f"(p_edition < {REVERT_P_EDITION})")
    return reverted


def fit_correctness_and_fpub_final(full_rows, labeled):
    """Steps 1-2 of build_models_and_apply: fit the three correctness models
    and apply them (populates p_edition, p_author with the name_collapse
    veto), then derive fpub_final (needs p_edition). Split out from
    build_models_and_apply so screen_fpub_features (via --screen) can get
    fpub_final and p_edition populated without also fitting the fpub model
    itself. Returns the correctness-models dict."""
    models = {}
    for target in FEATURES:
        res = fit_model(labeled, target)
        if res:
            models[target] = res
    apply_models(full_rows, models)          # p_author (+veto), p_edition, p_ol_author
    add_fpub_final(full_rows)                 # ol_reverted date, needs p_edition
    return models


def build_models_and_apply(full_rows, labeled, tol):
    """Fit every model and apply it to full_rows, in the order the ol_reverted
    date policy requires:
      1. fit the three correctness models and apply them (populates p_edition,
         and p_author with the name_collapse veto);
      2. derive fpub_final (needs p_edition);
      3. fit p_fpub against fpub_final's correctness and apply it.
    Returns the models dict. Shared by main() and calibration_report.py so the
    report and the emitted CSV always reflect the same pipeline."""
    models = fit_correctness_and_fpub_final(full_rows, labeled)
    res = fit_fpub(labeled, tol)              # calibrated against fpub_final
    if res:
        models["fpub"] = res
        apply_models(full_rows, {"fpub": res})
    return models


def _is_recovery(r):
    return (not (r.get("author_qid") or "").strip()
            and bool((r.get("ol_author_qids") or "").strip()))


def author_prob(r):
    """The applicable author-confidence term for one row: p_author for
    Wikidata-resolved rows, p_ol_author for recovery candidates (no Wikidata
    author but an OL author with a QID), or None if there is no author path at
    all (not retainable). Shared by selection_table() and downstream selection
    scripts so "author confidence" has exactly one definition."""
    if (r.get("author_qid") or "").strip():
        return _num(r.get("p_author"), None) if "p_author" in r else 1.0
    if _is_recovery(r):
        return _num(r.get("p_ol_author"), None) if "p_ol_author" in r else 1.0
    return None            # no author path -> not retainable


def combined_score(r):
    """min(author_prob(r), p_fpub), or None if the row has no author path.
    p_edition is deliberately not a term here — edition quality is fully
    absorbed into p_ol_author (via its added edition-quality features) and
    into p_fpub (via the fpub_final revert plus the gated year_agree_x_olin /
    evidence_x_olin interactions), so it needn't be AND-ed in again."""
    pa = author_prob(r)
    if pa is None:
        return None
    pf = _num(r.get("p_fpub"), 0.0) if "p_fpub" in r else 1.0
    return min(pa, pf)


SELECTION_SCORE_COL = "selection_score"


def add_selection_score(full_rows):
    """Persist combined_score(r) as the selection_score column ('' when the row
    has no author path), so downstream readers don't have to recompute it --
    and don't mistake build_match_rank for it."""
    for r in full_rows:
        c = combined_score(r)
        r[SELECTION_SCORE_COL] = "" if c is None else c   # p_* are already rounded


def selection_table(full_rows):
    """Precision/recall-style view: how many volumes survive at each combined
    probability threshold. A volume needs a trustworthy author *and* date. The
    author term is p_author for Wikidata-resolved rows, or p_ol_author for
    recovery candidates (no Wikidata author, but an OL author with a QID).
    Volumes with no author path at all are not retainable. p_edition is not a
    selection term — edition quality is fully absorbed into p_ol_author (via
    its added edition-quality features) and into p_fpub (via the fpub_final
    revert plus the gated year_agree_x_olin / evidence_x_olin interactions)."""
    print("\n" + "=" * 60)
    print("SELECTION: volumes retained by combined probability threshold")
    print("=" * 60)

    scored = np.array([c for c in (combined_score(r) for r in full_rows) if c is not None])
    if len(scored) == 0:
        return
    n_recov = sum(1 for r in full_rows if _is_recovery(r) and combined_score(r) is not None)
    print(f"  {'threshold':>9}  {'retained':>9}  {'fraction':>8}")
    for t in (0.5, 0.6, 0.7, 0.8, 0.9, 0.95):
        n = int((scored >= t).sum())
        print(f"  {t:>9.2f}  {n:>9,}  {n/len(scored):>7.1%}")
    print(f"  (target 40k–70k; author-bearing volumes scored = {len(scored):,}, "
          f"of which {n_recov:,} via OL-QID recovery)")


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sample", default=str(HERE / "validation_sample_annotated.csv"))
    ap.add_argument("--full", default=str(HERE / "full_record_list.csv"))
    ap.add_argument("--out", default=str(HERE / "full_record_list_calibrated.csv"))
    ap.add_argument("--tol", type=int, default=10,
                    help="first-pub hit tolerance in years (default within 10, "
                         "i.e. |error| <= 10)")
    ap.add_argument("--corpus-preds",
                    default=str(HERE.parent / "pubdate" / "work" / "corpus_predictions.csv"),
                    help="full-text pubdate-classifier output to join by htid "
                         "(pubdate/score_corpus.py); pass '' to skip")
    ap.add_argument("--screen", action="store_true",
                    help="run screen_fpub_features() (repeated-CV AUC comparison "
                         "of TEXT_FEATURES candidates) and exit, instead of "
                         "fitting/applying models or writing --out")
    args = ap.parse_args()

    csv.field_size_limit(10**7)
    reader = csv.DictReader(open(args.full, encoding="utf-8"))
    full_rows = list(reader)
    in_cols = list(reader.fieldnames)
    if "combined_score" in in_cols:
        # legacy name for the build-stage edition-match rank (renamed 2026-11-23
        # because it was repeatedly mistaken for the selection score)
        in_cols[in_cols.index("combined_score")] = "build_match_rank"
        for r in full_rows:
            r["build_match_rank"] = r.pop("combined_score")
    full_by_htid = {r.get("htid", ""): r for r in full_rows}
    print(f"loaded {len(full_rows):,} full records")

    if args.corpus_preds:
        attach_text_predictions(full_rows, args.corpus_preds)

    sample_rows = list(csv.DictReader(open(args.sample, encoding="utf-8")))
    # join annotations to the authoritative full record on htid: labels from the
    # sheet, features from the full file (immune to spreadsheet column drift).
    labeled, missed = [], 0
    for s in sample_rows:
        full = full_by_htid.get(s.get("htid", ""))
        if full is None:
            missed += 1
            continue
        labeled.append((full, s))
    print(f"loaded {len(sample_rows)} sample rows; joined {len(labeled)} on htid"
          + (f" ({missed} unmatched)" if missed else ""))

    if args.screen:
        # need p_edition + fpub_final populated (featurize()'s delta baseline)
        # before the text features mean anything, but skip fitting p_fpub
        # itself -- that's exactly what's under test here.
        fit_correctness_and_fpub_final(full_rows, labeled)
        screen_fpub_features(labeled, args.tol)
        return

    # fit + apply every model in dependency order (correctness -> fpub_final
    # (+ fpub_no_ol, ol_in_fpub) -> p_fpub); the distance A/B then reports with
    # p_edition already populated.
    models = build_models_and_apply(full_rows, labeled, args.tol)
    if not models:
        print("\nNo models could be fit — annotate validation_sample_annotated.csv first.")
        return
    fpub_ab_report(labeled, args.tol)

    add_selection_score(full_rows)
    new_cols = ([c for c in (FPUB_FINAL_COL, "fpub_no_ol", "ol_in_fpub")
                 if c not in in_cols]) \
        + [PROB_COL[t] for t in models if PROB_COL[t] not in in_cols] \
        + [c for c in TEXT_PRED_COLS.values() if c not in in_cols] \
        + [c for c in (SELECTION_SCORE_COL,) if c not in in_cols]
    out_cols = in_cols + new_cols
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=out_cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(full_rows)
    print(f"wrote {args.out}")

    selection_table(full_rows)


if __name__ == "__main__":
    main()
