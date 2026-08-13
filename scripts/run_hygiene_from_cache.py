#!/usr/bin/env python3
"""Quarantine honorific/fragment mentions, same-UCID for low-info, cache-replay cascade."""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.cluster import cluster_mentions, _entity_record
from engine.config_loader import load_config, resolve_path
from engine.mention_hygiene import classify_mention, is_fragment_literal, is_honorific_only
from engine.rdf_emit import emit_ttl
from engine.tiers import load_common_surnames, run_cascade


def annotate_barrier_sample(decisions_path: Path, by_id: dict, reports: Path) -> dict:
    spot = []
    for line in decisions_path.open(encoding="utf-8"):
        d = json.loads(line)
        if d.get("decision") != "MERGE_TIER3":
            continue
        if "barrier_overruled_by_llm" not in set(d.get("signals") or []):
            continue
        ma, mb = by_id.get(d["mention_id_a"], {}), by_id.get(d["mention_id_b"], {})
        na = (ma.get("normalized_name") or "").strip().lower()
        nb = (mb.get("normalized_name") or "").strip().lower()
        hygiene_a = classify_mention(ma) if ma else "missing"
        hygiene_b = classify_mention(mb) if mb else "missing"
        junk = (
            is_honorific_only(na)
            or is_honorific_only(nb)
            or is_fragment_literal(na)
            or is_fragment_literal(nb)
            or na in {"jr", "sr"}
            or nb in {"jr", "sr"}
        )
        same_ucid = ma.get("ucid") == mb.get("ucid") and bool(ma.get("ucid"))
        if junk:
            quality = "QUARANTINE_CANDIDATE"
        elif same_ucid and (hygiene_a == "same_ucid_only" or hygiene_b == "same_ucid_only"):
            quality = "SAME_UCID_FRAGMENT"
        elif same_ucid:
            quality = "GOODISH_SAME_UCID"
        else:
            quality = "SUSPECT_CROSS_UCID"
        spot.append(
            {
                "quality": quality,
                "confidence": d.get("confidence"),
                "same_court": ma.get("court") == mb.get("court"),
                "same_ucid": same_ucid,
                "shared_fjc": bool(ma.get("fjc_nid") and ma.get("fjc_nid") == mb.get("fjc_nid")),
                "name_a": na,
                "name_b": nb,
                "hygiene_a": hygiene_a,
                "hygiene_b": hygiene_b,
                "ucid_a": ma.get("ucid"),
                "ucid_b": mb.get("ucid"),
                "rationale": (d.get("rationale") or "")[:220],
            }
        )
    counts = {}
    for s in spot:
        counts[s["quality"]] = counts.get(s["quality"], 0) + 1
    out = {
        "n_barrier_overrides_in_journal": len(spot),
        "quality_counts": counts,
        "sample10": spot[:10],
        "note": "Post-hygiene re-annotation; quarantine/same_ucid should shrink overrides.",
    }
    (reports / "barrier_merge_spotcheck_post_hygiene.json").write_text(json.dumps(out, indent=2))
    return out


def main() -> int:
    t0 = time.time()
    cfg = load_config(ROOT / "configs/judges.yaml")
    cfg.setdefault("mention_hygiene", {})["enabled"] = True

    ments_path = ROOT / "data/mentions/judges_mentions.jsonl"
    ments = [json.loads(l) for l in ments_path.open(encoding="utf-8")]
    print(f"LOADED mentions={len(ments)} pid={os.getpid()}", flush=True)
    assert len(ments) == 16670, len(ments)

    common_path = ROOT / "data/external/common_surnames.txt"
    common = load_common_surnames(common_path)

    res = run_cascade(ments, cfg, enable_tier3=True)
    summary = res["summary"]
    print("CASCADE_DONE", flush=True)
    print(json.dumps(summary, indent=2), flush=True)

    entities = cluster_mentions(res["components"], res["by_id"], cfg, res["uf"])
    # Attach quarantined mentions as singleton entities (not cascade-merged).
    prefix = (cfg.get("clustering") or {}).get("id_prefix", "SJ")
    serial = len(entities)
    quarantined = res.get("quarantined") or []
    for q in quarantined:
        entities.append(
            _entity_record(
                prefix,
                serial,
                [q],
                cfg,
                split_reason="mention_hygiene_quarantine",
                sentinel="Quarantined",
            )
        )
        serial += 1
        res["by_id"][q["mention_id"]] = q

    # Rewrite clusters with quarantine singletons included
    out_clusters = resolve_path(cfg, cfg["io"]["clusters_out"])
    with out_clusters.open("w", encoding="utf-8") as f:
        for e in entities:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")

    all_ments = list(res["by_id"].values())
    ttl = emit_ttl(entities, all_ments, resolve_path(cfg, cfg["io"]["decisions_out"]), cfg)
    print(f"ENTITIES {len(entities)} (cascade={summary.get('n_entities_cascade')} quarantined={len(quarantined)})", flush=True)
    print(f"TTL {ttl}", flush=True)

    reports = resolve_path(cfg, cfg["io"]["reports_dir"])
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "mentions_quarantined.jsonl").write_text(
        "\n".join(json.dumps(q, ensure_ascii=False) for q in quarantined) + ("\n" if quarantined else "")
    )

    t3 = summary.get("tier3") or {}
    annotate = annotate_barrier_sample(resolve_path(cfg, cfg["io"]["decisions_out"]), res["by_id"], reports)

    baseline = {
        "run": "e2e_16670_hygiene_from_cache",
        "elapsed_sec": round(time.time() - t0, 1),
        "n_mentions_in": len(ments),
        "n_mentions_cascade": summary.get("n_mentions"),
        "n_quarantined": len(quarantined),
        "hygiene_counts": summary.get("mention_hygiene"),
        "n_entities": len(entities),
        "n_entities_cascade": summary.get("n_entities_cascade"),
        "entities_before_hygiene": 2181,
        "tier3": {
            "merges": t3.get("merges"),
            "no_match": t3.get("no_match"),
            "uncertain": t3.get("uncertain"),
            "barrier_llm_overrides": t3.get("barrier_llm_overrides"),
            "llm_calls": t3.get("llm_calls"),
            "cache_hits": t3.get("cache_hits"),
            "pairs_skipped_hygiene": t3.get("pairs_skipped_hygiene"),
        },
        "summary": summary,
        "barrier_reannotation": {
            "n_overrides": annotate.get("n_barrier_overrides_in_journal"),
            "quality_counts": annotate.get("quality_counts"),
        },
    }
    (reports / "baseline_hygiene_from_cache.json").write_text(json.dumps(baseline, indent=2))
    md = [
        "# Hygiene pass (cache replay)",
        "",
        f"Input mentions: **{len(ments)}**",
        f"Hygiene: `{summary.get('mention_hygiene')}`",
        f"Cascade pool: **{summary.get('n_mentions')}** | quarantined: **{len(quarantined)}**",
        f"Entities: **{len(entities)}** (was 2181 before hygiene)",
        f"LLM calls: **{t3.get('llm_calls')}** | cache hits: **{t3.get('cache_hits')}**",
        f"Barrier overrides remaining: **{annotate.get('n_barrier_overrides_in_journal')}** → {annotate.get('quality_counts')}",
        "",
    ]
    (reports / "baseline_hygiene_from_cache.md").write_text("\n".join(md))
    print("HYGIENE_OK", flush=True)
    print(json.dumps({k: baseline[k] for k in baseline if k != "summary"}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
