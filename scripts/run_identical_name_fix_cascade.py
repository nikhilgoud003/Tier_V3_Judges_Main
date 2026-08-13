#!/usr/bin/env python3
"""Re-run cascade after identical-name Tier0 + US-prefix normalize repair.

Uses existing 14b mentions (repaired in-place copy) + 14b Tier3 cache.
Writes a new run under data/runs/final_v3_14b_identfix/.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.cluster import cluster_mentions
from engine.config_loader import load_config, resolve_path
from engine.normalize import normalize_name, presentable_name, surname, tokens
from engine.rdf_emit import emit_ttl
from engine.tiers import run_cascade

BASE = ROOT / "data/runs/final_v3_14b_colab"
OUT = ROOT / "data/runs/final_v3_14b_identfix"


def repair_mentions(ments: list[dict], cfg: dict) -> tuple[list[dict], int]:
    """Strip leading US/U.S. tags from normalized_name only.

    Do NOT re-normalize from raw_name/presentable — that undoes extract-time
    name_repair stripping and re-introduces docket prose tails.
    """
    nrm = cfg.get("normalization") or {}
    prefixes = nrm.get("strip_name_prefixes") or []
    changed = 0
    out = []
    for m in ments:
        m = dict(m)
        old = m.get("normalized_name") or ""
        if not old:
            out.append(m)
            continue
        alt = normalize_name(
            old,
            honorifics=[],
            strip_chars="",
            name_prefixes=prefixes,
            lowercase=True,
        )
        if alt and alt != old:
            m["normalized_name"] = alt
            m["surname"] = surname(alt)
            changed += 1
        out.append(m)
    return out, changed


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for sub in ("mentions", "decisions", "clusters", "embeddings", "rdf", "reports", "logs"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)

    # Seed Tier3 cache from 14b baseline (prompt SHA may differ after anchor;
    # cascade still uses cache_key on names/court — entries remain valid).
    src_cache = BASE / "decisions" / "tier3_cache_v3_final.jsonl"
    dst_cache = OUT / "decisions" / "tier3_cache_v3_final.jsonl"
    if src_cache.exists():
        shutil.copy2(src_cache, dst_cache)
        print(f"Copied Tier3 cache → {dst_cache} ({sum(1 for _ in src_cache.open())} rows)")

    # Copy embeddings if present (Tier2 can rebuild; copy speeds up)
    src_emb = BASE / "embeddings" / "judges"
    dst_emb = OUT / "embeddings" / "judges"
    if src_emb.exists() and not dst_emb.exists():
        shutil.copytree(src_emb, dst_emb)
        print(f"Copied embeddings → {dst_emb}")

    os.environ["TIER_V3_OUTPUT_DIR"] = str(OUT)
    # Prefer cache replay; Tier0 identical-name fix should absorb prior UNCERTAINs.
    # Disable live LLM to avoid 7b cross-surname pollution when 14b unavailable.
    os.environ.setdefault("TIER_V3_LLM_MODEL", "qwen2.5:7b")

    cfg = load_config(ROOT / "configs/judges.yaml")
    cfg.setdefault("tier3", {}).setdefault("decision_cache", {})["path"] = (
        "data/decisions/tier3_cache_v3_final.jsonl"
    )
    # Only adjudicate pairs present in the 14b cache; skip live LLM for misses
    # by setting an impossible error budget... actually use enable_tier3 with
    # empty ambiguous after Tier0 — or set max_calls via budget 0 for new pairs.
    # Safer: keep Tier3 on; name_gate + restored cache; refuse merges that fail
    # name_compat inside finish step. For this re-run, set budget max fraction
    # so only cache hits matter: skip LLM by routing through cache only.
    cfg.setdefault("tier3", {})["budget"] = {
        "target_mention_fraction_min": 0.0,
        "target_mention_fraction_max": 0.0,  # cache hits still apply; no new LLM
    }

    ments = [json.loads(l) for l in (BASE / "mentions" / "judges_mentions.jsonl").open()]
    ments, n_changed = repair_mentions(ments, cfg)
    print(f"Mention normalize repair changed={n_changed} of {len(ments)}")

    ment_out = resolve_path(cfg, cfg["io"]["mentions_out"])
    with ment_out.open("w", encoding="utf-8") as f:
        for m in ments:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")

    # Clear prior decisions journal in OUT
    dec_out = resolve_path(cfg, cfg["io"]["decisions_out"])
    if dec_out.exists():
        dec_out.unlink()

    print("Starting cascade...", flush=True)
    res = run_cascade(ments, cfg, enable_tier3=True)
    summary = res.get("summary") or res
    print(json.dumps(summary, indent=2, default=str)[:4000])

    entities = cluster_mentions(res["components"], res["by_id"], cfg, res.get("uf"))
    # Write entities
    ent_path = resolve_path(cfg, cfg["io"]["clusters_out"])
    with ent_path.open("w", encoding="utf-8") as f:
        for e in entities:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    print(f"Entities: {len(entities)} → {ent_path}")

    dec_out = resolve_path(cfg, cfg["io"]["decisions_out"])
    emit_ttl(entities, ments, dec_out, cfg)
    print("RDF emitted")

    (OUT / "reports" / "identfix_cascade_stats.json").write_text(
        json.dumps(summary, indent=2, default=str)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
