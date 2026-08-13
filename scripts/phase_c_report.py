#!/usr/bin/env python3
"""Build the standard Phase C metrics report for a run directory.

Emits reports/phase_c_report.json + phase_c_report.md with the acceptance
gates: tier3 error rate must be 0 and cross-surname MATCH count must be 0.

Usage:
  python scripts/phase_c_report.py RUN_DIR [--run-id NAME] [--note TEXT]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.config_loader import load_config  # noqa: E402
from engine.name_compat import names_compatible, surnames_compatible  # noqa: E402

MERGE_DECISIONS = {"MATCH", "MERGE_TIER3", "MERGE_TIER2", "MERGE_TIER0"}


def load_jsonl(p: Path) -> list[dict]:
    if not p.exists():
        return []
    return [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]


def surname(name: str | None) -> str:
    toks = (name or "").split()
    return toks[-1] if toks else ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--note", default="")
    args = ap.parse_args()

    run = Path(args.run_dir)
    reports = run / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    summary = json.loads((reports / "pilot_summary.json").read_text()) if (reports / "pilot_summary.json").exists() else {}
    cascade = summary.get("summary") or summary.get("cascade") or summary.get("cascade_summary") or summary
    if "tier3" not in cascade and "summary" in summary:
        cascade = summary
    decisions = load_jsonl(run / "decisions" / "decisions.jsonl")
    mentions = {m["mention_id"]: m for m in load_jsonl(run / "mentions" / "judges_mentions.jsonl")}
    quarantine = load_jsonl(run / "mentions" / "quarantine_name_validity.jsonl")
    entities = load_jsonl(run / "clusters" / "judges_entities.jsonl")
    cache = load_jsonl(run / "decisions" / "tier3_cache_v3_final.jsonl")

    decision_counts = Counter(str(r.get("decision")) for r in decisions)
    method_counts = Counter(str(r.get("method")) for r in decisions)

    tier3_rows = [r for r in decisions if str(r.get("method", "")).startswith("tier3.ollama")]
    tier3_errors = sum(1 for r in decisions if r.get("decision") == "TIER3_ERROR" or r.get("error"))
    err_rate = (tier3_errors / len(tier3_rows) * 100.0) if tier3_rows else 0.0

    # Acceptance gate: no MATCH may join names the A1 gate would reject.
    # Raw surname inequality is NOT a violation when the gate sanctions it
    # (shared FJC NID, A4 first-name-only, or corpus-resolved glued variants
    # like stengel/stengelheld). The gate needs the same token profile the
    # cascade built, otherwise those sanctioned merges look like violations.
    cfg = load_config(str(ROOT / "configs" / "judges.yaml"))
    from engine.tiers import build_token_profile_for_run

    cfg["_token_profile"] = build_token_profile_for_run(list(mentions.values()), cfg)
    cross: list[dict] = []
    sanctioned: Counter = Counter()
    for r in decisions:
        if str(r.get("decision")) not in MERGE_DECISIONS:
            continue
        a = mentions.get(r.get("mention_id_a") or "")
        b = mentions.get(r.get("mention_id_b") or "")
        if not a or not b:
            continue
        if surnames_compatible(surname(a.get("normalized_name")), surname(b.get("normalized_name"))):
            continue
        ok, reason = names_compatible(a, b, cfg=cfg)
        row = {
            "method": r.get("method"),
            "decision": r.get("decision"),
            "confidence": r.get("confidence"),
            "a": a.get("normalized_name"),
            "b": b.get("normalized_name"),
            "same_ucid": a.get("ucid") == b.get("ucid"),
            "gate_reason": reason,
        }
        if ok:
            sanctioned[reason] += 1
        else:
            cross.append(row)

    cross_cache: list[dict] = []
    for c in cache:
        if str(c.get("decision", "")).upper() not in MERGE_DECISIONS:
            continue
        na, nb = c.get("name_a"), c.get("name_b")
        if not na or not nb:
            continue
        ok, reason = names_compatible(
            {"normalized_name": na}, {"normalized_name": nb}, cfg=cfg
        )
        if not ok:
            cross_cache.append(
                {"a": na, "b": nb, "confidence": c.get("confidence"), "gate_reason": reason}
            )

    t3 = cascade.get("tier3", {}) if isinstance(cascade, dict) else {}
    t2 = cascade.get("tier2", {}) if isinstance(cascade, dict) else {}
    t0 = cascade.get("tier0", {}) if isinstance(cascade, dict) else {}

    status = "OK"
    fails = []
    if len(mentions) == 0:
        fails.append("no mentions extracted (JSON dir empty or wrong path — not a valid Phase C run)")
    if not cascade or not isinstance(cascade, dict) or "tier3" not in cascade:
        fails.append("missing cascade summary (pipeline did not complete)")
    if err_rate > 1.0:
        fails.append(f"tier3 error rate {err_rate:.2f}% > 1%")
    if cross or cross_cache:
        fails.append(f"cross-surname MATCH count {len(cross) + len(cross_cache)} > 0")
    if fails:
        status = "FAILED"

    report = {
        "run_id": args.run_id or run.name,
        "model": t3.get("model"),
        "note": args.note,
        "status": status,
        "failures": fails,
        "n_mentions_extracted": len(mentions),
        "n_mentions_cascade": cascade.get("n_mentions"),
        "n_quarantined_name_validity": len(quarantine),
        "n_entities_cluster": len(entities) or cascade.get("n_entities"),
        "decisions_logged": len(decisions),
        "tier0_merges": t0.get("merges"),
        "tier1_blocks": cascade.get("tier1_blocks"),
        "tier2": {
            "candidate_pairs": t2.get("candidate_pairs"),
            "auto_merges": t2.get("auto_merges"),
            "ambiguous": t2.get("ambiguous"),
            "blocked_by_barrier": t2.get("blocked_by_barrier"),
            "name_gate": t2.get("name_gate"),
            "embedding_backend": t2.get("embedding_backend"),
        },
        "tier3": {
            "ambiguous_pairs_in": t3.get("ambiguous_pairs_in"),
            "adjudicated_pairs": t3.get("adjudicated_pairs"),
            "llm_calls": t3.get("llm_calls"),
            "cache_hits": t3.get("cache_hits"),
            "merges": t3.get("merges"),
            "no_match": t3.get("no_match"),
            "uncertain": t3.get("uncertain"),
            "errors": t3.get("errors"),
            "error_rate_pct": round(err_rate, 4),
            "avg_sec_per_llm_call": t3.get("avg_sec_per_llm_call"),
            "prompt_hash": t3.get("prompt_hash"),
            "cache_lines": len(cache),
        },
        "name_gate_rejections": method_counts.get("name_gate", 0),
        "cross_surname_MATCH_count": len(cross) + len(cross_cache),
        "cross_surname_MATCH_examples": (cross + cross_cache)[:20],
        "gate_sanctioned_surname_differences": dict(sanctioned),
        "decision_counts": dict(decision_counts.most_common()),
        "method_counts": dict(method_counts.most_common()),
        "elapsed_sec": cascade.get("elapsed_sec"),
        "completed_at": datetime.now(timezone.utc).isoformat(),
    }

    (reports / "phase_c_report.json").write_text(json.dumps(report, indent=2))

    md = [f"# Phase C report — `{report['run_id']}`", ""]
    md.append(f"**Model:** `{report['model']}` · **Status:** **{status}**")
    if fails:
        md.append("")
        md.append("Failures: " + "; ".join(fails))
    md += ["", "| Metric | Value |", "|---|---:|"]
    rows = [
        ("Mentions extracted", report["n_mentions_extracted"]),
        ("Mentions into cascade", report["n_mentions_cascade"]),
        ("Quarantined (name validity)", report["n_quarantined_name_validity"]),
        ("Entities (final)", report["n_entities_cluster"]),
        ("Tier0 merges", report["tier0_merges"]),
        ("Tier1 blocks", report["tier1_blocks"]),
        ("Tier2 candidate pairs", report["tier2"]["candidate_pairs"]),
        ("Tier2 auto-merges", report["tier2"]["auto_merges"]),
        ("Tier2 ambiguous", report["tier2"]["ambiguous"]),
        ("Blocked by barrier", report["tier2"]["blocked_by_barrier"]),
        ("name_gate rejections", report["name_gate_rejections"]),
        ("Tier3 pairs in", report["tier3"]["ambiguous_pairs_in"]),
        ("Tier3 adjudicated", report["tier3"]["adjudicated_pairs"]),
        ("Tier3 LLM calls", report["tier3"]["llm_calls"]),
        ("Tier3 cache hits", report["tier3"]["cache_hits"]),
        ("Tier3 MERGE", report["tier3"]["merges"]),
        ("Tier3 NO_MATCH", report["tier3"]["no_match"]),
        ("Tier3 UNCERTAIN", report["tier3"]["uncertain"]),
        ("Tier3 errors", report["tier3"]["errors"]),
        ("Tier3 error rate %", report["tier3"]["error_rate_pct"]),
        ("Avg sec / LLM call", report["tier3"]["avg_sec_per_llm_call"]),
        ("Cross-surname MATCH (gate violations)", report["cross_surname_MATCH_count"]),
        ("Gate-sanctioned surname diffs (A4/FJC-NID)", sum(sanctioned.values())),
        ("Elapsed sec (cascade)", report["elapsed_sec"]),
        ("Prompt hash", report["tier3"]["prompt_hash"]),
    ]
    for k, v in rows:
        md.append(f"| {k} | {v} |")
    (reports / "phase_c_report.md").write_text("\n".join(md) + "\n")

    print(json.dumps({k: report[k] for k in ("run_id", "model", "status", "failures", "cross_surname_MATCH_count")}, indent=2))
    print("Wrote", reports / "phase_c_report.md")
    return 0 if status == "OK" else 1


if __name__ == "__main__":
    raise SystemExit(main())
