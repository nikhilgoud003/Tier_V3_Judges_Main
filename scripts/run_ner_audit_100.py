#!/usr/bin/env python3
"""100-sample stratified NER audit: validity + span quality.

Supersedes the prior 50-sample extraction-validity-only audit (49TP/1FP).
"""
from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def docket_snip(json_dir: Path, m: dict, window: int = 160) -> str:
    fp = json_dir / (m.get("source_file") or "")
    if not fp.exists():
        return "(missing json)"
    try:
        case = json.loads(fp.read_text(encoding="utf-8"))
    except Exception as e:
        return f"(err {e})"
    docket = case.get("docket") or []
    idx = m.get("docket_index")
    raw = (m.get("raw_name") or "").strip()
    if isinstance(idx, int) and 0 <= idx < len(docket):
        text = (docket[idx].get("docket_text") or "").replace("\n", " ")
        if raw and raw.lower() in text.lower():
            i = text.lower().find(raw.lower())
            return text[max(0, i - 40) : i + len(raw) + 80].strip()
        return text[:window]
    return f"(source={m.get('docket_source')}; case={case.get('case_id')})"


def stratum_of(m: dict) -> str:
    ds = m.get("docket_source") or ""
    meth = (m.get("prefix_category") or m.get("extraction_method") or "").lower()
    if ds in {"case_header", "header"} or "header" in (m.get("extraction_method") or ""):
        return "header"
    if ds in {"case_parties", "party"} or "party" in (m.get("extraction_method") or ""):
        return "party"
    if "regex_judge_title" in meth:
        return "docket_regex_judge_title"
    if "spacy" in meth:
        return "docket_spacy_person"
    if ds == "line_entry":
        return "docket_other"
    return "other"


def auto_grade(m: dict, snip: str) -> dict:
    """Heuristic pre-labels for the audit packet — human should still review.

    validity: is this a judge-person mention at all?
    span_quality: is the span the full intended name (not truncated/procedural)?
    """
    nn = (m.get("normalized_name") or "").strip().lower()
    toks = nn.split()
    procedural = {
        "consent", "assignment", "form", "pursuant", "jurisdiction", "motion",
        "judges", "judge", "re", "jr", "of", "for", "the", "by", "to", "and",
    }
    validity = "TP"
    span = "GOOD"
    notes = []
    if not nn or nn in procedural or (len(toks) == 1 and nn in procedural | {"jkl"}):
        validity = "FP"
        span = "BAD"
        notes.append("procedural/non-person")
    elif len(toks) == 2 and len(toks[1].rstrip(".")) == 1:
        validity = "TP_WEAK"
        span = "TRUNCATED"
        notes.append("single-char second token — likely truncation")
    elif any(t in procedural for t in toks) and len(toks) <= 2:
        validity = "FP"
        span = "BAD"
        notes.append("procedural token")
    elif snip and (m.get("raw_name") or "") and (m.get("raw_name") or "").lower() not in snip.lower():
        # header paths often lack docket snip match
        if m.get("docket_source") == "line_entry":
            notes.append("raw not found in docket snip")
    return {"validity_auto": validity, "span_auto": span, "notes": notes}


def main() -> int:
    ments = [json.loads(l) for l in (ROOT / "data/mentions/judges_mentions.jsonl").open()]
    json_dir = ROOT / "data/json/pilot_1000"
    by_s: dict[str, list] = defaultdict(list)
    for m in ments:
        by_s[stratum_of(m)].append(m)

    # Target allocation (~100)
    plan = {
        "header": 20,
        "party": 20,
        "docket_regex_judge_title": 30,
        "docket_spacy_person": 25,
        "docket_other": 5,
    }
    rng = random.Random(20260804)
    sample = []
    for s, n in plan.items():
        pool = by_s.get(s) or []
        take = min(n, len(pool))
        sample.extend((s, m) for m in rng.sample(pool, take))
    # top up to 100 from largest pools
    have = {id(m) for _, m in sample}
    while len(sample) < 100:
        added = False
        for s in ["docket_regex_judge_title", "docket_spacy_person", "header", "party"]:
            for m in by_s.get(s) or []:
                if id(m) not in have:
                    sample.append((s, m))
                    have.add(id(m))
                    added = True
                    break
            if len(sample) >= 100:
                break
        if not added:
            break

    rows = []
    for i, (s, m) in enumerate(sample[:100], 1):
        snip = docket_snip(json_dir, m)
        grade = auto_grade(m, snip)
        rows.append(
            {
                "i": i,
                "stratum": s,
                "mention_id": m.get("mention_id"),
                "raw_name": m.get("raw_name"),
                "normalized_name": m.get("normalized_name"),
                "ucid": m.get("ucid"),
                "docket_source": m.get("docket_source"),
                "extraction_method": m.get("extraction_method"),
                "prefix_category": m.get("prefix_category"),
                "snippet": snip,
                **grade,
                # empty human fields
                "validity_human": "",
                "span_quality_human": "",  # GOOD | TRUNCATED | OVERSPAN | BAD
            }
        )

    from collections import Counter

    auto_v = Counter(r["validity_auto"] for r in rows)
    auto_s = Counter(r["span_auto"] for r in rows)
    strata = Counter(r["stratum"] for r in rows)

    reports = ROOT / "data/reports"
    payload = {
        "n": len(rows),
        "seed": 20260804,
        "supersedes": "ner_audit_sample50 (extraction-validity only; 49TP/1FP)",
        "stratum_counts": dict(strata),
        "auto_validity_counts": dict(auto_v),
        "auto_span_counts": dict(auto_s),
        "note": "Auto grades are heuristics for triage; fill validity_human / span_quality_human.",
        "samples": rows,
    }
    (reports / "ner_audit_sample100.json").write_text(json.dumps(payload, indent=2))

    md = [
        "# NER audit — 100 stratified samples (validity + span quality)",
        "",
        "**Supersedes** `ner_audit_sample50` (49 TP / 1 FP extraction-validity-only).",
        "",
        f"Strata: `{dict(strata)}`",
        f"Auto validity: `{dict(auto_v)}` | Auto span: `{dict(auto_s)}`",
        "",
        "For each item fill: validity = TP/FP | span = GOOD/TRUNCATED/OVERSPAN/BAD",
        "",
    ]
    for r in rows:
        md += [
            f"## {r['i']}. [{r['stratum']}] `{r['normalized_name']}`",
            f"- raw: {r['raw_name']}",
            f"- ucid: `{r['ucid']}` | method: `{r['extraction_method']}` / `{r['prefix_category']}`",
            f"- snippet: _{r['snippet']}_",
            f"- auto: validity={r['validity_auto']} span={r['span_auto']} {r['notes']}",
            f"- human: validity=____  span=____",
            "",
        ]
    (reports / "ner_audit_sample100.md").write_text("\n".join(md))
    print(json.dumps({"n": len(rows), "strata": dict(strata), "auto_v": dict(auto_v), "auto_s": dict(auto_s)}, indent=2))
    print(f"Wrote {reports / 'ner_audit_sample100.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
