#!/usr/bin/env python3
"""Version old Tier3 cache; drop entries whose pair involves a quarantined name; re-run cascade."""
from __future__ import annotations

import json
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.cluster import cluster_mentions
from engine.config_loader import load_config, resolve_path
from engine.rdf_emit import emit_ttl
from engine.tiers import run_cascade


def main() -> int:
    cfg = load_config(ROOT / "configs/judges.yaml")
    reports = resolve_path(cfg, cfg["io"]["reports_dir"])
    reports.mkdir(parents=True, exist_ok=True)

    cache_path = resolve_path(
        cfg, (cfg.get("tier3") or {}).get("decision_cache", {}).get("path", "data/decisions/tier3_cache.jsonl")
    )
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    forensics = cache_path.with_name(f"tier3_cache_forensics_{stamp}.jsonl")
    if cache_path.exists():
        shutil.copy2(cache_path, forensics)
        print(f"Forensics cache → {forensics}", flush=True)

    q_path = ROOT / "data/mentions/quarantine_name_validity.jsonl"
    quarantined_names = set()
    if q_path.exists():
        for line in q_path.open(encoding="utf-8"):
            q = json.loads(line)
            nn = (q.get("normalized_name") or "").strip().lower()
            if nn:
                quarantined_names.add(nn)
    print(f"Quarantined distinct names: {len(quarantined_names)}", flush=True)

    # Also treat archive-original garbage names that no longer appear in kept pool
    kept = {
        (json.loads(l).get("normalized_name") or "").strip().lower()
        for l in (ROOT / "data/mentions/judges_mentions.jsonl").open()
    }
    kept.discard("")

    ments = [json.loads(l) for l in (ROOT / "data/mentions/judges_mentions.jsonl").open()]
    by_id = {m["mention_id"]: m for m in ments}

    kept_cache = []
    dropped = 0
    if cache_path.exists():
        for line in cache_path.open(encoding="utf-8"):
            if not line.strip():
                continue
            row = json.loads(line)
            # cache_key embeds profiles; also check decision journal pairing via names in rationale — fragile
            # Prefer: drop if any quarantined name string appears in cache_key
            ck = (row.get("cache_key") or "").lower()
            hit = any(n in ck for n in quarantined_names if len(n) >= 3)
            # Also drop single-char-second-token patterns still in key
            if hit:
                dropped += 1
                continue
            kept_cache.append(row)

    # Rewrite live cache with survivors
    with cache_path.open("w", encoding="utf-8") as f:
        for row in kept_cache:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Cache rewritten: kept={len(kept_cache)} dropped={dropped} (forensics preserved)", flush=True)

    # Pure-garbage clusters in previous run: entities whose ALL mention names are quarantined
    prev_ents = [
        json.loads(l)
        for l in (ROOT / "data/reports/archive_stage_original/judges_entities.jsonl").open()
    ]
    prev_ments = {
        m["mention_id"]: m
        for m in (
            json.loads(l)
            for l in (ROOT / "data/reports/archive_stage_original/judges_mentions.jsonl").open()
        )
    }
    pure_garbage = []
    for e in prev_ents:
        names = []
        for mid in e.get("mention_ids") or []:
            m = prev_ments.get(mid)
            if m:
                names.append((m.get("normalized_name") or "").strip().lower())
        names = [n for n in names if n]
        if names and all(n in quarantined_names or (
            len(n.split()) == 2 and len(n.split()[1]) == 1
        ) or n in {"jr", "form", "consent f", "assignment t", "jurisdiction", "motion", "judges", "re", "jkl", "by j", "pursuant t", "of t", "for a", "the h"}
        for n in names):
            pure_garbage.append(
                {
                    "entity_id": e.get("entity_id"),
                    "normalized_name": e.get("normalized_name"),
                    "n_mentions": e.get("n_mentions"),
                    "names": sorted(set(names))[:12],
                }
            )

    t0 = time.time()
    print(f"CASCADE start mentions={len(ments)}", flush=True)
    res = run_cascade(ments, cfg, enable_tier3=True)
    entities = cluster_mentions(res["components"], res["by_id"], cfg, res["uf"])
    # attach quarantined as singletons? User quarantine at extract — not in cascade pool.
    ttl = emit_ttl(entities, ments, resolve_path(cfg, cfg["io"]["decisions_out"]), cfg)
    summary = res["summary"]
    t3 = summary.get("tier3") or {}

    out = {
        "elapsed_sec": round(time.time() - t0, 1),
        "n_mentions": len(ments),
        "n_entities": len(entities),
        "entities_previous_original": len(prev_ents),
        "n_pure_garbage_prev_entities": len(pure_garbage),
        "pure_garbage_sample": pure_garbage[:30],
        "cache_forensics": str(forensics),
        "cache_kept": len(kept_cache),
        "cache_dropped": dropped,
        "tier3": {
            "merges": t3.get("merges"),
            "uncertain": t3.get("uncertain"),
            "llm_calls": t3.get("llm_calls"),
            "cache_hits": t3.get("cache_hits"),
            "barrier_llm_overrides": t3.get("barrier_llm_overrides"),
        },
        "summary": summary,
    }
    (reports / "cascade_after_name_validity.json").write_text(json.dumps(out, indent=2))
    (reports / "pure_garbage_prev_entities.json").write_text(json.dumps(pure_garbage, indent=2))
    md = [
        "# Cascade after name-validity",
        "",
        f"Mentions: **{len(ments)}** → entities: **{len(entities)}** (was {len(prev_ents)})",
        f"Pure-garbage clusters in previous run: **{len(pure_garbage)}**",
        f"Cache: kept {len(kept_cache)}, dropped {dropped}; forensics `{forensics.name}`",
        f"LLM calls: {t3.get('llm_calls')} | cache hits: {t3.get('cache_hits')}",
        "",
    ]
    (reports / "cascade_after_name_validity.md").write_text("\n".join(md))
    print(json.dumps({k: out[k] for k in out if k not in {"summary", "pure_garbage_sample"}}, indent=2), flush=True)
    print("CASCADE_OK", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
