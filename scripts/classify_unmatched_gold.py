#!/usr/bin/env python3
"""Classify Phase E unmatched gold rows (gold-noise vs V3 gaps)."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

_GEN = re.compile(r"\b(jr|sr|ii|iii|iv|2nd|3rd|4th)\b", re.I)
_US = re.compile(r"^(u\.?\s*s\.?\s*|us\s+)", re.I)


def norm(s: str) -> str:
    n = (s or "").strip().lower()
    n = re.sub(r"\b(honorable|hon\.?|judge|magistrate|chief|senior|district)\b", "", n, flags=re.I)
    n = re.sub(r"[^\w\s\-\']", " ", n)
    return re.sub(r"\s+", " ", n).strip()


def align(s: str) -> str:
    n = norm(s)
    n = _US.sub("", n).strip()
    n = _GEN.sub("", n)
    n = n.replace("'", "").replace("'", "")
    return re.sub(r"\s+", " ", n).strip()


def classify(gold_raw: str, gold_nn: str, v3_names: set[str]) -> str:
    g_align = align(gold_nn or gold_raw)
    v3_align = {align(v) for v in v3_names}

    raw_l = (gold_raw or "").lower()
    if "settlement" in gold_nn or "(settlement" in raw_l:
        return "gold_noise_settlement_span"
    if "unassigned" in gold_nn or gold_nn.startswith("none "):
        return "gold_noise_unassigned"
    if not v3_names:
        return "v3_extraction_gap_empty_ucid"
    if g_align in v3_align:
        # would align after trivial norm
        if _GEN.search(gold_raw or "") or any(_GEN.search(v) for v in v3_names):
            return "norm_gap_generational_suffix"
        if _US.search(gold_nn) or _US.search(gold_raw or ""):
            return "norm_gap_us_prefix"
        if "sr " in gold_nn or raw_l.startswith("sr."):
            return "norm_gap_senior_honorific"
        if "-" in (gold_nn or "") or any("-" in v for v in v3_names):
            return "norm_gap_hyphenation"
        # double middle / initial packing
        if re.search(r"\b[a-z]\s+[a-z]\s+", gold_nn) or " l c " in f" {gold_nn} ":
            return "norm_gap_middle_initials"
        return "norm_gap_alignable_other"
    # surname-only or truncated on V3
    g_toks = g_align.split()
    if g_toks and any(align(v) == g_toks[-1] for v in v3_names):
        return "v3_extraction_gap_surname_only_or_truncated"
    if g_toks and any(g_toks[-1] in align(v).split() for v in v3_names):
        return "v3_partial_name_overlap"
    return "v3_extraction_gap_missing_header"


def main() -> int:
    run = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/runs/final_v3_14b_colab"
    sel = [json.loads(l) for l in (ROOT / "data/gold/SEL_pilot1000.jsonl").open()]
    ments = [json.loads(l) for l in (run / "mentions" / "judges_mentions.jsonl").open()]
    byu: dict[str, set[str]] = defaultdict(set)
    for m in ments:
        nn = (m.get("normalized_name") or "").strip()
        if nn:
            byu[m.get("ucid") or ""].add(nn)

    v3_exact = set()
    for m in ments:
        ucid = m.get("ucid") or ""
        nn = norm(m.get("normalized_name"))
        if ucid and nn:
            v3_exact.add(f"{ucid}||{nn}")

    rows = []
    for r in sel:
        ucid = r.get("ucid") or ""
        raw = r.get("Extracted_Entity") or ""
        parent = r.get("Parent_Entity") or ""
        nn = norm(parent or raw)
        if not ucid or not nn:
            continue
        if f"{ucid}||{nn}" in v3_exact:
            continue
        # also skip if align_norm would exact-match (post-fix alignment)
        v3s = byu.get(ucid) or set()
        if align(nn) and align(nn) in {align(v) for v in v3s}:
            cls = classify(raw, nn, v3s)
        else:
            cls = classify(raw, nn, v3s)
        rows.append(
            {
                "ucid": ucid,
                "raw": raw,
                "gold_nn": nn,
                "source": r.get("_extracted_from"),
                "SJID": r.get("SJID"),
                "class": cls,
                "v3_on_ucid": sorted(v3s)[:15],
            }
        )

    counts = Counter(r["class"] for r in rows)
    out_dir = run / "reports" / "phase_e"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "unmatched_gold_classification.json").write_text(
        json.dumps({"n": len(rows), "counts": dict(counts), "rows": rows}, indent=2)
    )
    md = ["# Unmatched gold classification", "", f"n={len(rows)}", "", "| Class | Count |", "|-------|------:|"]
    for k, v in counts.most_common():
        md.append(f"| {k} | {v} |")
    md.append("")
    md.append("## Notes")
    md.append("")
    md.append("- `norm_gap_*`: trivial alignment/normalize fixes (Jr/II, US prefix, Sr honorific, hyphens, middle initials).")
    md.append("- `gold_noise_*`: research_dev/header defects — do not treat as V3 errors.")
    md.append("- `v3_extraction_gap_*`: header judge present in gold but missing/truncated in V3 pool.")
    md.append("")
    (out_dir / "unmatched_gold_classification.md").write_text("\n".join(md))
    print(json.dumps({"n": len(rows), "counts": dict(counts)}, indent=2))
    print("Wrote", out_dir / "unmatched_gold_classification.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
