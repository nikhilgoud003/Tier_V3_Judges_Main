#!/usr/bin/env python3
"""Full E2E baseline on existing 16,670 post-NER mentions (FJC + abstention)."""
from __future__ import annotations
import json, time, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.config_loader import load_config, resolve_path
from engine.tiers import run_cascade
from engine.cluster import cluster_mentions
from engine.rdf_emit import emit_ttl

def main() -> int:
    t0 = time.time()
    cfg = load_config(ROOT / "configs/judges.yaml")
    ments = [json.loads(l) for l in open(resolve_path(cfg, cfg["io"]["mentions_out"]))]
    print(f"LOADED mentions={len(ments)} pid={os.getpid()}", flush=True)
    assert len(ments) == 16670, len(ments)
    res = run_cascade(ments, cfg, enable_tier3=True)
    summary = res["summary"]
    print("CASCADE_DONE", flush=True)
    print(json.dumps(summary, indent=2), flush=True)
    entities = cluster_mentions(res["components"], res["by_id"], cfg, res["uf"])
    print(f"ENTITIES {len(entities)}", flush=True)
    ttl = emit_ttl(entities, ments, resolve_path(cfg, cfg["io"]["decisions_out"]), cfg)
    print(f"TTL {ttl}", flush=True)
    t3, t0s, t2 = summary.get("tier3") or {}, summary.get("tier0") or {}, summary.get("tier2") or {}
    baseline = {
        "run": "e2e_16670_post_ner_fjc_abstention",
        "elapsed_sec": round(time.time() - t0, 1),
        "n_mentions": len(ments),
        "n_entities": len(entities),
        "per_tier_decision_counts": {
            "tier0_merges": t0s.get("merges"),
            "tier2_auto_merges": t2.get("auto_merges"),
            "tier2_ambiguous": t2.get("ambiguous_pairs") or t3.get("ambiguous_pairs_in"),
            "tier3_merges": t3.get("merges"),
            "tier3_no_match": t3.get("no_match"),
            "tier3_uncertain": t3.get("uncertain"),
            "tier3_skip_already_merged": t3.get("pairs_skipped_already_merged"),
            "tier3_skip_budget": t3.get("pairs_skipped_budget"),
            "tier3_skip_not_same_block": t3.get("pairs_skipped_not_same_block"),
            "tier3_errors": t3.get("errors"),
        },
        "uncertain_abstention": {
            "uncertain_count": t3.get("uncertain"),
            "abstain_confidence_below": t3.get("abstain_confidence_below"),
        },
        "adjudication_rates": {
            "pct_ambiguous_pairs_adjudicated": t3.get("pct_ambiguous_pairs_adjudicated"),
            "pct_candidate_pairs_adjudicated": t3.get("pct_candidate_pairs_adjudicated"),
            "pct_ambiguous_pairs_accounted": t3.get("pct_ambiguous_pairs_accounted"),
            "unaccounted_pairs": t3.get("unaccounted_pairs"),
            "adjudicated_pairs": t3.get("adjudicated_pairs"),
            "ambiguous_pairs_in": t3.get("ambiguous_pairs_in"),
            "tier2_candidate_pairs": t3.get("tier2_candidate_pairs"),
            "llm_calls": t3.get("llm_calls"),
            "cache_hits": t3.get("cache_hits"),
            "max_calls": t3.get("max_calls"),
        },
        "summary": summary,
    }
    reports = resolve_path(cfg, cfg["io"]["reports_dir"])
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "baseline_e2e_16670.json").write_text(json.dumps(baseline, indent=2))
    (reports / "baseline_table.md").write_text(
        f"""# Baseline table — full E2E (16,670 mentions)\n\nPost-NER · FJC on · abstention conf<{t3.get('abstain_confidence_below')}>\n\n| Metric | Value |\n|--------|------:|\n| Mentions | {len(ments)} |\n| Entities | {len(entities)} |\n| Tier0 merges | {t0s.get('merges')} |\n| Tier2 auto-merges | {t2.get('auto_merges')} |\n| Tier2 candidate pairs | {t3.get('tier2_candidate_pairs')} |\n| Ambiguous-band pairs | {t3.get('ambiguous_pairs_in')} |\n| Tier3 MATCH | {t3.get('merges')} |\n| Tier3 NO_MATCH | {t3.get('no_match')} |\n| Tier3 UNCERTAIN/abstention | {t3.get('uncertain')} |\n| SKIP_ALREADY_MERGED | {t3.get('pairs_skipped_already_merged')} |\n| SKIP_BUDGET | {t3.get('pairs_skipped_budget')} |\n| % ambiguous adjudicated | {t3.get('pct_ambiguous_pairs_adjudicated')} |\n| % candidate pairs adjudicated | {t3.get('pct_candidate_pairs_adjudicated')} |\n| % ambiguous accounted | {t3.get('pct_ambiguous_pairs_accounted')} |\n| LLM calls / cache hits | {t3.get('llm_calls')} / {t3.get('cache_hits')} |\n| Elapsed sec | {baseline['elapsed_sec']} |\n"""
    )
    print("BASELINE_OK", flush=True)
    print(json.dumps({k: baseline[k] for k in baseline if k != "summary"}, indent=2), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
