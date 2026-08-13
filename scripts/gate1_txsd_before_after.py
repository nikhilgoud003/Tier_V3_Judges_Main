#!/usr/bin/env python3
"""GATE 1: before/after entity states for txsd recall-fix groups."""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BEFORE = ROOT / "data/runs/judges_generalization_test_txsd"
AFTER = ROOT / "data/runs/judges_generalization_test_txsd_recall_fix"
OUT = AFTER / "reports" / "GATE1_BEFORE_AFTER.md"

GROUPS = {
    "Hanks": ("hanks",),
    "Smith": ("smith",),  # stephen / s smith — filter below
    "Hanovice/Palermo": ("hanovice", "palermo"),
    "Jack": ("jack",),
    "Tagle": ("tagle",),
    "Guillermo": ("guillermo",),
    "Dorina": ("dorina",),
}


def load_jsonl(p: Path) -> list[dict]:
    if not p.exists():
        return []
    return [json.loads(l) for l in p.open() if l.strip()]


def ents_for(run: Path) -> list[dict]:
    return load_jsonl(run / "clusters" / "judges_entities.jsonl")


def ments_for(run: Path) -> list[dict]:
    return load_jsonl(run / "mentions" / "judges_mentions.jsonl")


def quar_for(run: Path) -> list[dict]:
    return load_jsonl(run / "mentions" / "quarantine_name_validity.jsonl")


def match_group(e: dict, needles: tuple[str, ...]) -> bool:
    blob = " ".join(
        [e.get("normalized_name") or ""] + list(e.get("name_variants") or [])
    ).lower()
    return any(n in blob for n in needles)


def smith_filter(e: dict) -> bool:
    blob = " ".join(
        [e.get("normalized_name") or ""] + list(e.get("name_variants") or [])
    ).lower()
    if "smith" not in blob:
        return False
    # keep stephen / s smith / wm smith; drop unrelated smiths if any
    toks = set(blob.replace("-", " ").split())
    return bool(toks & {"stephen", "stehen", "s", "wm"}) or "s smith" in blob


def summarize_ents(ents: list[dict], label: str, extra_filter=None) -> list[dict]:
    rows = []
    for e in ents:
        if extra_filter and not extra_filter(e):
            continue
        rows.append(
            {
                "entity_id": e.get("entity_id"),
                "normalized_name": e.get("normalized_name"),
                "n_mentions": e.get("n_mentions"),
                "n_ucids": len(e.get("ucids") or []),
                "variants": e.get("name_variants") or [],
                "fjc_nids": e.get("fjc_nids") or [],
                "fjc_match_methods": e.get("fjc_match_methods") or [],
            }
        )
    rows.sort(key=lambda r: (-(r["n_mentions"] or 0), r["normalized_name"] or ""))
    return rows


def md_rows(rows: list[dict]) -> str:
    if not rows:
        return "_none_\n"
    lines = [
        "| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |",
        "|--------|-----------|--:|------:|----------|----------|-----------|",
    ]
    for r in rows:
        lines.append(
            f"| `{r['entity_id']}` | `{r['normalized_name']}` | {r['n_mentions']} | "
            f"{r['n_ucids']} | {', '.join(f'`{v}`' for v in r['variants'])} | "
            f"{r['fjc_nids'] or '—'} | {', '.join(r['fjc_match_methods']) or '—'} |"
        )
    return "\n".join(lines) + "\n"


def strip_tails(qrows: list[dict]) -> dict:
    tails = ("appearances", "recused", "dispositive", "remanded", "deft")
    hit = [q for q in qrows if any(t in (q.get("normalized_name") or "") for t in tails)]
    return {"n_quarantine_total": len(qrows), "n_tail_class": len(hit)}


def mega_stats(ents: list[dict], name: str) -> dict:
    hits = [e for e in ents if (e.get("normalized_name") or "") == name]
    also = [
        e
        for e in ents
        if name in (e.get("normalized_name") or "") or any(name in v for v in (e.get("name_variants") or []))
    ]
    return {
        "exact_entities": [
            {
                "id": e.get("entity_id"),
                "n": e.get("n_mentions"),
                "ucids": len(e.get("ucids") or []),
                "variants": e.get("name_variants"),
            }
            for e in hits
        ],
        "any_mention_entities": [
            {
                "id": e.get("entity_id"),
                "name": e.get("normalized_name"),
                "n": e.get("n_mentions"),
                "ucids": len(e.get("ucids") or []),
                "variants": e.get("name_variants"),
            }
            for e in also
        ],
    }


def main() -> int:
    before_e = ents_for(BEFORE)
    after_e = ents_for(AFTER)
    if not after_e:
        print("AFTER entities missing — cascade not finished?", file=sys.stderr)
        return 1
    before_q = quar_for(BEFORE)
    after_q = quar_for(AFTER)
    after_sum = {}
    sp = AFTER / "reports" / "pilot_summary.json"
    if sp.exists():
        after_sum = json.loads(sp.read_text())

    lines = [
        "# GATE 1 — txsd recall-fix before/after",
        "",
        f"**Before:** `{BEFORE}` (untouched generalization test)",
        f"**After:** `{AFTER}` (A–E fixes: FAISS root-map, compound surname, "
        f"`min_name_tokens:2` on office_court, FJC alias match, stripper tails)",
        "",
        "## Headline",
        "",
        f"| | Before | After |",
        f"|--|-------:|------:|",
        f"| Mentions kept | {len(ments_for(BEFORE))} | {len(ments_for(AFTER))} |",
        f"| Entities | {len(before_e)} | {len(after_e)} |",
        f"| Name-validity quarantine | {len(before_q)} | {len(after_q)} |",
        f"| Tail-class quarantine (Appearances/recused/Dispositive/Deft remanded) | "
        f"{strip_tails(before_q)['n_tail_class']} | {strip_tails(after_q)['n_tail_class']} |",
        "",
    ]
    t0 = ((after_sum.get("summary") or {}).get("tier0") or {})
    t2 = ((after_sum.get("summary") or {}).get("tier2") or {})
    t3 = ((after_sum.get("summary") or {}).get("tier3") or {})
    fjc = t0.get("fjc_link") or {}
    lines += [
        "## After cascade stats",
        "",
        f"- Tier0 rules_fired: `{t0.get('rules_fired')}`",
        f"- exact_name_office_court fires: `{ (t0.get('rules_fired') or {}).get('exact_name_office_court', 0) }`",
        f"- Tier2 candidates: `{t2.get('candidate_pairs')}` auto_merges=`{t2.get('auto_merges')}` ambiguous=`{t2.get('ambiguous')}`",
        f"- Tier3: calls=`{t3.get('llm_calls')}` errors=`{t3.get('errors')}`",
        f"- FJC link: exact court `{fjc.get('linked_court_unique')}` + global `{fjc.get('linked_global_unique')}` "
        f"+ alias court `{fjc.get('linked_court_unique_alias')}` + alias global `{fjc.get('linked_global_unique_alias')}` "
        f"/ unlinked `{fjc.get('unlinked')}`",
        "",
    ]

    for label, needles in GROUPS.items():
        extra = smith_filter if label == "Smith" else (lambda e, n=needles: match_group(e, n))
        b = summarize_ents(before_e, label, extra)
        a = summarize_ents(after_e, label, extra)
        lines += [
            f"## {label}",
            "",
            "### Before",
            "",
            md_rows(b),
            "",
            "### After",
            "",
            md_rows(a),
            "",
        ]

    g_before = mega_stats(before_e, "guillermo")
    g_after = mega_stats(after_e, "guillermo")
    d_before = mega_stats(before_e, "dorina")
    d_after = mega_stats(after_e, "dorina")
    lines += [
        "## Mega-entity resolution note",
        "",
        "Guillermo/Dorina had **zero full-name mentions** in this sample (only `office_name` "
        "on docket NER hits). Office-name `ucid_anchor` was **deferred**. Expected after C: "
        "no cross-UCID single-token glue; per-UCID short-name entities (or still unattached). "
        "Not a fix failure if they do not attach to Guillermo R. Garcia / Dorina Ramos.",
        "",
        f"- Guillermo before: `{g_before}`",
        f"- Guillermo after: `{g_after}`",
        f"- Dorina before: `{d_before}`",
        f"- Dorina after: `{d_after}`",
        "",
    ]

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
