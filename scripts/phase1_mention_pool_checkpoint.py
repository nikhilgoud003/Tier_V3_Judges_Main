#!/usr/bin/env python3
"""Phase 1 checkpoint: re-extract + quarantine/survivor samples. STOP for human review."""
from __future__ import annotations

import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.config_loader import load_config
from engine.docket_ner import extract_judges_from_docket_text
from engine.extract import extract_mentions
from engine.name_validity import (
    DEFAULT_PROCEDURAL_STOPWORDS,
    classify_name_validity,
    load_fjc_name_sets,
)
from engine.preflight import preflight_ollama
from engine.config_loader import ollama_endpoint


MUST_QUARANTINE = [
    "motion", "assignment", "consent", "jurisdiction", "judges", "refer",
    "pursuant", "unassigned", "form", "notice", "re", "eu", "jr",
    "of t", "by g", "in t", "is a", "to w", "are v", "without f",
    "signs t", "terminating t", "update i", "consent f", "assignment t",
]


def main() -> int:
    cfg = load_config(ROOT / "configs/judges.yaml")
    # Preflight (even for extract-only — documents Phase 0 gate)
    pf = preflight_ollama(
        endpoint=ollama_endpoint(cfg),
        llm_model=(cfg.get("tier3") or {}).get("model", "qwen2.5:7b"),
        embed_model=((cfg.get("tier2") or {}).get("ollama") or {}).get("model") or "nomic-embed-text",
    )
    print("PHASE0_PREFLIGHT_OK", json.dumps({k: pf[k] for k in ("ok", "embed_dim", "generate_ping")}))

    # Unit tests for capture bug
    for phrase in [
        "Magistrate Judge Consent Form",
        "Notice of Judge Assignment To",
        "Signed by Judge X",
        "Referred to Judge Y",
        "Pursuant to",
    ]:
        spans = extract_judges_from_docket_text(phrase)
        assert spans == [], f"BUG: {phrase!r} → {spans}"
    print("CAPTURE_BUG_UNIT_OK")

    honorifics = (cfg.get("normalization") or {}).get("strip_honorifics") or []
    strip_chars = (cfg.get("normalization") or {}).get("strip_chars") or ""
    fjc_s, fjc_f = load_fjc_name_sets(ROOT / "data/judges_fjc.csv", honorifics, strip_chars)
    for nn in MUST_QUARANTINE:
        ok, reasons = classify_name_validity(
            nn, stopwords=DEFAULT_PROCEDURAL_STOPWORDS, fjc_surnames=fjc_s, fjc_full_names=fjc_f
        )
        assert not ok, f"Gate missed {nn!r} reasons={reasons}"
    print("NAME_VALIDITY_MUST_QUARANTINE_OK", len(MUST_QUARANTINE))

    assert (cfg.get("name_validity") or {}).get("enabled") is True

    json_dir = ROOT / "data/json/pilot_1000"
    print("EXTRACT_START", flush=True)
    ments = extract_mentions(str(ROOT / "configs/judges.yaml"), json_dir=str(json_dir), write=True)
    q_path = ROOT / "data/mentions/quarantine_name_validity.jsonl"
    quar = [json.loads(l) for l in q_path.open()] if q_path.exists() else []

    by_reason: Counter = Counter()
    for q in quar:
        for r in q.get("quarantine_reason") or q.get("name_validity_reasons") or []:
            by_reason[r.split(":")[0]] += 1

    line_surv = [m for m in ments if m.get("docket_source") == "line_entry"]
    rng = random.Random(20260804)
    sample_q = rng.sample(quar, min(30, len(quar))) if quar else []
    sample_s = rng.sample(line_surv, min(30, len(line_surv))) if line_surv else []

    reports = ROOT / "data/reports"
    reports.mkdir(parents=True, exist_ok=True)
    payload = {
        "phase": 1,
        "status": "AWAITING_HUMAN_REVIEW",
        "preflight": {k: pf[k] for k in ("ok", "embed_dim", "generate_ping", "endpoint")},
        "n_mentions": len(ments),
        "n_quarantined": len(quar),
        "n_line_entry_surviving": len(line_surv),
        "quarantine_by_reason": dict(by_reason.most_common()),
        "sample30_quarantined": [
            {
                "normalized_name": q.get("normalized_name"),
                "raw_name": q.get("raw_name"),
                "reasons": q.get("quarantine_reason") or q.get("name_validity_reasons"),
                "ucid": q.get("ucid"),
                "docket_source": q.get("docket_source"),
                "method": q.get("prefix_category") or q.get("extraction_method"),
            }
            for q in sample_q
        ],
        "sample30_surviving_line_entry": [
            {
                "normalized_name": m.get("normalized_name"),
                "raw_name": m.get("raw_name"),
                "ucid": m.get("ucid"),
                "method": m.get("prefix_category") or m.get("extraction_method"),
                "name_validity_reasons": m.get("name_validity_reasons"),
            }
            for m in sample_s
        ],
    }
    (reports / "phase1_mention_pool_checkpoint.json").write_text(json.dumps(payload, indent=2))

    md = [
        "# Phase 1 checkpoint — mention pool (STOP for review)",
        "",
        "**Do not start Phase 2 until these samples are approved.**",
        "",
        f"- Mentions kept: **{len(ments)}**",
        f"- Quarantined: **{len(quar)}**",
        f"- Surviving line_entry: **{len(line_surv)}**",
        f"- Preflight: OK (embed_dim={pf.get('embed_dim')}, gen=`{pf.get('generate_ping')}`)",
        "",
        "## Quarantine by reason",
        "",
        "| Reason | Count |",
        "|--------|------:|",
    ]
    for r, c in by_reason.most_common():
        md.append(f"| {r} | {c} |")
    md += ["", "## Sample 30 QUARANTINED (expect garbage / truncations)", ""]
    for i, q in enumerate(sample_q, 1):
        md.append(
            f"{i}. `{q.get('normalized_name')}` — {q.get('quarantine_reason') or q.get('name_validity_reasons')} "
            f"| {q.get('docket_source')}/{q.get('prefix_category') or q.get('extraction_method')} | `{q.get('ucid')}`"
        )
    md += ["", "## Sample 30 SURVIVING line_entry (expect real judge names)", ""]
    for i, m in enumerate(sample_s, 1):
        md.append(
            f"{i}. `{m.get('normalized_name')}` / raw={m.get('raw_name')!r} "
            f"| {m.get('prefix_category') or m.get('extraction_method')} | `{m.get('ucid')}`"
        )
    md += [
        "",
        "---",
        "Reply **approve Phase 2** to archive caches and run the fresh clean cascade.",
        "Artifacts: `data/mentions/judges_mentions.jsonl`, `data/mentions/quarantine_name_validity.jsonl`",
    ]
    (reports / "phase1_mention_pool_checkpoint.md").write_text("\n".join(md))
    print(json.dumps({k: payload[k] for k in payload if not k.startswith("sample")}, indent=2))
    print(f"Wrote {reports / 'phase1_mention_pool_checkpoint.md'}")
    print("PHASE1_STOP_AWAITING_HUMAN_REVIEW")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
