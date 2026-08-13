#!/usr/bin/env python3
"""Re-run full cascade on existing 16,670 mentions using Tier3 cache (barrier-fix semantics)."""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.cluster import cluster_mentions
from engine.config_loader import load_config, resolve_path
from engine.rdf_emit import emit_ttl
from engine.tiers import run_cascade


def main() -> int:
    t0 = time.time()
    cfg = load_config(ROOT / "configs/judges.yaml")
    ments_path = resolve_path(cfg, cfg["io"]["mentions_out"])
    ments = [json.loads(l) for l in ments_path.open()]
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

    t3 = summary.get("tier3") or {}
    reports = resolve_path(cfg, cfg["io"]["reports_dir"])
    reports.mkdir(parents=True, exist_ok=True)

    # Spot-check: barrier-overruled merges
    by_id = res["by_id"]
    spot = []
    for l in resolve_path(cfg, cfg["io"]["decisions_out"]).open():
        d = json.loads(l)
        if d.get("decision") != "MERGE_TIER3":
            continue
        ev = d.get("evidence") or {}
        if not ev.get("barrier"):
            continue
        if "barrier_overruled_by_llm" not in set(d.get("signals") or []):
            continue
        ma, mb = by_id.get(d["mention_id_a"], {}), by_id.get(d["mention_id_b"], {})
        spot.append(
            {
                "confidence": d.get("confidence"),
                "rationale": d.get("rationale"),
                "cache_key": d.get("cache_key"),
                "profile_a": {
                    "normalized_name": ma.get("normalized_name"),
                    "court": ma.get("court"),
                    "ucid": ma.get("ucid"),
                    "year": ma.get("year"),
                    "fjc_nid": ma.get("fjc_nid"),
                    "role": ma.get("role"),
                    "docket_source": ma.get("docket_source"),
                    "profile": (ma.get("profile") or "")[:300],
                },
                "profile_b": {
                    "normalized_name": mb.get("normalized_name"),
                    "court": mb.get("court"),
                    "ucid": mb.get("ucid"),
                    "year": mb.get("year"),
                    "fjc_nid": mb.get("fjc_nid"),
                    "role": mb.get("role"),
                    "docket_source": mb.get("docket_source"),
                    "profile": (mb.get("profile") or "")[:300],
                },
                "same_court": ma.get("court") == mb.get("court"),
                "same_ucid": ma.get("ucid") == mb.get("ucid"),
                "shared_fjc_nid": ev.get("shared_fjc_nid"),
            }
        )
        if len(spot) >= 10:
            break

    baseline = {
        "run": "e2e_16670_barrier_fix_from_cache",
        "elapsed_sec": round(time.time() - t0, 1),
        "n_mentions": len(ments),
        "n_entities": len(entities),
        "entities_before_fix": 2790,
        "tier3": {
            "merges": t3.get("merges"),
            "no_match": t3.get("no_match"),
            "uncertain": t3.get("uncertain"),
            "uncertain_model_said": t3.get("uncertain_model_said"),
            "uncertain_threshold_converted": t3.get("uncertain_threshold_converted"),
            "uncertain_barrier_abstain": t3.get("uncertain_barrier_abstain"),
            "uncertain_other": t3.get("uncertain_other"),
            "barrier_llm_overrides": t3.get("barrier_llm_overrides"),
            "llm_calls": t3.get("llm_calls"),
            "cache_hits": t3.get("cache_hits"),
            "barrier_llm_min_confidence": t3.get("barrier_llm_min_confidence"),
            "abstain_confidence_below": t3.get("abstain_confidence_below"),
        },
        "summary": summary,
        "spot_check_barrier_merges_n": len(spot),
    }
    (reports / "baseline_barrier_fix.json").write_text(json.dumps(baseline, indent=2))
    (reports / "barrier_merge_spotcheck.json").write_text(json.dumps(spot, indent=2))

    md = [
        "# Corrected baseline (barrier-fix, cache replay)",
        "",
        f"Entities: **{len(entities)}** (was 2790)",
        f"LLM calls: **{t3.get('llm_calls')}** | cache hits: **{t3.get('cache_hits')}**",
        "",
        "| Outcome | Count |",
        "|---------|------:|",
        f"| MATCH (MERGE_TIER3) | {t3.get('merges')} |",
        f"| NO_MATCH | {t3.get('no_match')} |",
        f"| UNCERTAIN total | {t3.get('uncertain')} |",
        f"| — model said UNCERTAIN | {t3.get('uncertain_model_said')} |",
        f"| — threshold conf&lt;60 | {t3.get('uncertain_threshold_converted')} |",
        f"| — barrier below LLM min | {t3.get('uncertain_barrier_abstain')} |",
        f"| — other | {t3.get('uncertain_other')} |",
        f"| Barrier overruled (MATCH≥{t3.get('barrier_llm_min_confidence')}) | {t3.get('barrier_llm_overrides')} |",
        "",
    ]
    (reports / "baseline_barrier_fix.md").write_text("\n".join(md))
    print("BASELINE_OK", flush=True)
    print(json.dumps({k: baseline[k] for k in baseline if k != "summary"}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
