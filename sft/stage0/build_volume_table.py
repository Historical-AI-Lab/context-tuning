"""Stage 0: join, normalize and gate the per-volume metadata for the SFT experiment.

    python sft/stage0/build_volume_table.py

Inputs (all local; PRO-G40 not needed):
    wikimeta/full_record_list_calibrated.csv   dates, author facts, author_prob terms
    wikimeta/author_gender.csv                 gender sidecar
    genre/metadata_slim_genre.parquet          Phase 2 genre / audience, OCR, duplicates
    GPT-1914/chronologic/booksample/...        benchmark sources (via getET/select_barcodes.py)
    sft/vocab/{nationality,occupation}_map.tsv hand-edited maps
    sft/config/stage0.yaml                     thresholds

Output: sft/work/volumes.parquet, one row per volume with enriched text. `gate` is
'keep' or the first reason the volume was dropped; `split` is 'eval' / 'dev' for kept
volumes. Display fields (date, genre_display, gender, nationality_demonym,
occupation_display, audience) hold exactly the strings prompts will show.

Plan: sft/stage0-1a-plan.md, Part 2.
"""
from __future__ import annotations

import os
import hashlib
import sys
from collections import Counter

import pandas as pd

from common import (CALIBRATED, GENDER, GENRE, ROOT, VOCAB, WORK, author_prob, load_config,
                    norm_barcode, parse_qid_list, to_int)
from rules import (dup_groups, genre_confidence, genre_display, load_nationality_map,
                   load_occupation_map, load_rule_genres, pair_cap, pick_nationality,
                   pick_occupation, resolve_date, serial_year)

GENRE_COLS = ["barcode", "title_src", "author_src", "ocr_score_gen",
              "likely_duplicates_barcodes_gen", "genre_json", "genre_top", "genre_sub",
              "genre_evidence", "juvenile", "page_count_src", "date_types_src"]


def benchmark_barcodes(roots) -> set:
    cache = os.path.join(WORK, "benchmark_barcodes.txt")
    if os.path.exists(cache):
        with open(cache) as f:
            return {ln.strip() for ln in f if ln.strip()}
    sys.path.insert(0, os.path.join(ROOT, "getET"))
    from select_barcodes import compute_benchmark_excluded  # noqa: E402

    bcs, marg = compute_benchmark_excluded(list(roots))
    for k, v in marg.items():
        print(f"  benchmark source {k}: {v.get('count')}", file=sys.stderr)
    bcs = {norm_barcode(b) for b in bcs}
    with open(cache, "w") as f:
        f.write("\n".join(sorted(bcs)) + "\n")
    return bcs


def load_hathifile(cfg) -> dict:
    """htid (lower case) -> Hathifile row, from hathifiles/stream_hathifile.py output."""
    path = os.path.join(ROOT, cfg["dates"]["hathifile"])
    if not os.path.exists(path):
        print(f"WARNING: {path} missing; serial volumes get no date", file=sys.stderr)
        return {}
    h = pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False, quoting=3,
                    usecols=["htid", "description", "rights_date_used"])
    return {k.lower(): r for k, r in zip(h.htid, h.to_dict("records"))}


def clean_title(t) -> str:
    t = str(t or "").strip()
    for sep in (" / ", " ; by ", ", by "):
        if sep in t:
            t = t.split(sep)[0]
    return t.rstrip(" .,:;/").strip()


def main():
    cfg = load_config()
    os.makedirs(WORK, exist_ok=True)

    g = pd.read_parquet(GENRE, columns=GENRE_COLS)
    g["bc"] = g.barcode.map(norm_barcode)
    cal = pd.read_csv(CALIBRATED, dtype=str, keep_default_na=False)
    cal["bc"] = cal.barcode.map(norm_barcode)
    cal = cal.drop_duplicates("bc")
    gen = pd.read_csv(GENDER, dtype=str, keep_default_na=False)
    gen["bc"] = gen.barcode.map(norm_barcode)
    df = g.drop(columns=["barcode"]).merge(cal, on="bc", how="left") \
          .merge(gen[["bc", "author_gender", "gender_source"]], on="bc", how="left")
    print(f"volumes with text: {len(df):,}; missing calibrated row: {df.htid.isna().sum()}")

    natmap = load_nationality_map(os.path.join(VOCAB, "nationality_map.tsv"))
    occmap = load_occupation_map(os.path.join(VOCAB, "occupation_map.tsv"))
    rule_genres = load_rule_genres()
    bench = benchmark_barcodes(cfg["benchmark_roots"])
    hathi = load_hathifile(cfg)
    min_ap = cfg["min_author_prob"]

    recs = df.to_dict("records")
    aps = [author_prob({k: ("" if v is None or (isinstance(v, float) and v != v) else v)
                        for k, v in r.items()}) for r in recs]

    # Corpus frequency of period terms among reliable authors (tie-break in the pick rule).
    term_freq = Counter()
    for r, ap in zip(recs, aps):
        if ap is not None and ap >= min_ap:
            for t in {occmap[lab].term for lab in parse_qid_list(r.get("occupations"))
                      if lab in occmap and not occmap[lab].drop}:
                term_freq[t] += 1

    out = []
    for r, ap in zip(recs, aps):
        reliable = ap is not None and ap >= min_ap
        fpub = to_int(r.get("fpub_final"))
        p_fpub = pd.to_numeric(r.get("p_fpub"), errors="coerce")
        p_fpub = None if pd.isna(p_fpub) else float(p_fpub)
        h_birth, h_death = to_int(r.get("hathi_birth_year")), to_int(r.get("hathi_death_year"))
        w_birth = to_int(r.get("wd_birth_year")) if reliable else None
        w_death = to_int(r.get("wd_death_year")) if reliable else None
        if cfg["dates"]["prefer_hathi_death"]:
            death, death_src = (h_death, "hathi") if h_death is not None else (w_death, "wikidata")
            birth = h_birth if h_birth is not None else w_birth
        else:
            death, death_src = (w_death, "wikidata") if w_death is not None else (h_death, "hathi")
            birth = w_birth if w_birth is not None else h_birth
        if death is None:
            death_src = ""
        date, date_status = resolve_date(fpub, p_fpub, birth, death, cfg)

        # Continuing resources: date1 (and so fpub_final) is the serial's first year,
        # not this volume's (505 Congressional Record volumes were all dated 1873). The
        # volume year comes from the Hathifile enumeration or rights date instead; the
        # author-life rules do not apply to serial runs.
        serial = str(r.get("date_types_src") or "").startswith("Continuing resource")
        hrow = hathi.get(str(r.get("htid") or "").lower(), {})
        enumcron = hrow.get("description", "")
        # A "serial" with no enumeration at all is usually a miscoded monograph
        # (Pragmatism, Barchester towers): keep the ordinary date rules for it.
        if serial and hrow and not enumcron.strip():
            serial = False
        if serial:
            date, date_status = None, "serial_date"
            if cfg["dates"]["serial_dates"] == "hathifile" and hrow:
                y, src = serial_year(enumcron, hrow.get("rights_date_used"), to_int(r.get("pub_year")))
                if y is not None:
                    d = cfg["dates"]
                    date, date_status = ((y, f"serial_{src}") if d["year_min"] <= y <= d["year_max"]
                                         else (None, "out_of_range"))

        top, sub = r.get("genre_top") or "none", r.get("genre_sub") or ""
        gconf = genre_confidence(r.get("genre_json"), top, r.get("genre_evidence"), rule_genres)

        gender = r.get("author_gender") if r.get("author_gender") in ("male", "female") else ""
        translation = str(r.get("is_translation")) == "True"
        if reliable and not translation:
            code, dem, nat_status = pick_nationality(parse_qid_list(r.get("citizenships")), natmap, cfg)
            occ = pick_occupation(parse_qid_list(r.get("occupations")), occmap, top, gender,
                                  term_freq, cfg)
        else:
            code, dem, nat_status = "", "", ("translation" if translation else "unreliable_author")
            occ = pick_occupation([], occmap, top, gender, term_freq, cfg)

        wc = to_int(r.get("txt_wordcount"))
        n_tokens = int(wc * cfg["tokens_per_word"]) if wc else None
        ocr = pd.to_numeric(r.get("ocr_score_gen"), errors="coerce")

        if r["bc"] in bench:
            gate = "benchmark"
        elif date is None:
            gate = date_status
        elif pd.isna(ocr) or ocr <= cfg["ocr_min"]:
            gate = "low_ocr"
        else:
            gate = "keep"

        dups = r.get("likely_duplicates_barcodes_gen")
        dups = [norm_barcode(x) for x in dups] if dups is not None and len(dups) else []
        author_display = (r.get("author_label") if reliable and r.get("author_label")
                          else r.get("idi_author") or r.get("author_src") or "")
        out.append({
            "barcode": r["bc"], "htid": r.get("htid") or "",
            "title": clean_title(r.get("title_src")), "author_display": author_display,
            "author_prob": ap, "author_reliable": reliable,
            "fpub_final": fpub, "edition_year": to_int(r.get("pub_year")), "p_fpub": p_fpub,
            "birth_year": birth, "death_year": death, "death_source": death_src,
            "date": date, "date_status": date_status,
            "genre_top": top, "genre_sub": sub, "genre_conf": gconf,
            "genre_assertable": gconf >= cfg["genre"]["assert_min_conf"],
            "genre_display": genre_display(top, sub, cfg["genre"]["display_overrides"]),
            "serial": serial, "enumcron": enumcron,
            "hathi_rights_date": hrow.get("rights_date_used", ""),
            "juvenile": r.get("juvenile") or "n",
            "audience": "juvenile" if r.get("juvenile") == "y" else "",
            "gender": gender, "gender_source": r.get("gender_source") or "",
            "is_translation": translation,
            "nationality_code": code, "nationality_demonym": dem, "nationality_status": nat_status,
            "citizenships_raw": r.get("citizenships") or "",
            **occ,
            "occupations_raw": r.get("occupations") or "",
            "n_tokens": n_tokens, "pair_cap": pair_cap(n_tokens),
            "ocr_score": None if pd.isna(ocr) else float(ocr),
            "work_cluster_id": r.get("work_cluster_id") or "",
            "_dups": dups, "gate": gate,
        })
    vol = pd.DataFrame(out)

    # ---- volume dedup among volumes that passed every other gate ----------------------
    # Work clusters are keyed with the SFT date: reprints share the first-publication
    # year, so they still merge, while a serial run (Congressional record, state law
    # reports: one OL work, hundreds of dated volumes) stays separate. Title-only
    # fallback clusters with no author ("t:poems|") are too coarse and are skipped.
    kept = vol[vol.gate == "keep"]
    ckey = [f"{c}|{d}" if c and not (c.startswith("t:") and c.endswith("|")) else ""
            for c, d in zip(kept.work_cluster_id, kept.date)]
    groups = dup_groups(kept.barcode.tolist(), kept._dups.tolist(), ckey)
    vol["dup_group"] = vol.barcode.map(groups).fillna("")
    k = vol[vol.gate == "keep"].copy()
    k["_ocr"] = k.ocr_score.fillna(0)
    k = k.sort_values(["dup_group", "genre_conf", "_ocr", "barcode"],
                      ascending=[True, False, False, True])
    losers = set(k[k.duplicated("dup_group")].barcode)
    vol.loc[vol.barcode.isin(losers), "gate"] = "duplicate"
    vol["dup_group_size"] = vol.dup_group.map(vol[vol.dup_group != ""].dup_group.value_counts()).fillna(0).astype(int)

    # ---- eval reservation (D5) ---------------------------------------------------------
    # Membership by a seeded hash of the barcode, not a draw from the kept list, so a
    # rebuild that changes the kept set (new gates, new maps) moves as few eval volumes
    # as possible: a kept volume is eval iff its hash ranks among the lowest n.
    keep = vol[vol.gate == "keep"].barcode
    h = keep.map(lambda b: hashlib.sha1(f"{cfg['seed']}:{b}".encode()).hexdigest())
    eval_ids = set(keep[h.rank(method="first") <= cfg["eval"]["n_volumes"]])
    vol["split"] = ""
    vol.loc[vol.gate == "keep", "split"] = "dev"
    vol.loc[vol.barcode.isin(eval_ids), "split"] = "eval"

    vol = vol.drop(columns=["_dups"])
    path = os.path.join(WORK, "volumes.parquet")
    vol.to_parquet(path, index=False)
    print(vol.gate.value_counts().to_string())
    print(f"wrote {path}: {len(vol):,} rows, {(vol.gate == 'keep').sum():,} kept, "
          f"{len(eval_ids)} eval")


if __name__ == "__main__":
    main()
