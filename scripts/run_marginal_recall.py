#!/usr/bin/env python3
"""Tier2 marginal-recall experiment: Ollama nomic-embed-text + FAISS vs Tier0."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.config_loader import load_config, resolve_path
from engine.tiers import (
    UnionFind,
    build_ollama_faiss_pack,
    build_profile_blocks,
    invert_blocks,
    run_cascade,
    tier0_merge_groups,
    tier2_candidates,
)
from engine.fjc import link_mentions_to_fjc, load_fjc_index
from engine.provenance import DecisionJournal


def main() -> int:
    cfg = load_config(ROOT / "configs/judges.yaml")
    mentions_path = resolve_path(cfg, cfg["io"]["mentions_out"])
    mentions = [json.loads(l) for l in mentions_path.open()]
    print(f"Loaded {len(mentions)} mentions")

    # Optional subsample via --limit
    limit = None
    if len(sys.argv) > 1 and sys.argv[1].startswith("--limit="):
        limit = int(sys.argv[1].split("=", 1)[1])
        mentions = mentions[:limit]
        print(f"Subsample limit={limit}")

    # Link FJC + Tier0 only
    honorifics = (cfg.get("normalization") or {}).get("strip_honorifics") or []
    strip_chars = (cfg.get("normalization") or {}).get("strip_chars") or ""
    fjc_path = resolve_path(cfg, "data/judges_fjc.csv")
    crosswalk = resolve_path(cfg, "data/external/fjc_court_crosswalk.json")
    fjc_index = load_fjc_index(fjc_path, crosswalk, honorifics, strip_chars)
    link_stats = link_mentions_to_fjc(mentions, fjc_index)
    print("FJC link", link_stats)

    journal = DecisionJournal(resolve_path(cfg, "data/decisions/marginal_recall_decisions.jsonl"))
    uf = UnionFind()
    t0 = tier0_merge_groups(mentions, cfg, journal, uf)
    print("Tier0", t0)

    mention_blocks = build_profile_blocks(mentions, cfg)
    blocks = invert_blocks(mention_blocks)

    # Rapidfuzz baseline candidates
    rf_pairs = tier2_candidates(mentions, mention_blocks, blocks, uf, cfg, embed_pack=None)
    print(f"rapidfuzz Tier0-missed candidate pairs: {len(rf_pairs)}")

    # Ollama+FAISS
    pack = build_ollama_faiss_pack(mentions, cfg)
    if pack is None:
        print("FAILED to build Ollama/FAISS pack")
        return 1
    emb_pairs = tier2_candidates(mentions, mention_blocks, blocks, uf, cfg, embed_pack=pack)
    print(f"ollama+faiss Tier0-missed candidate pairs: {len(emb_pairs)}")

    rf_set = {tuple(sorted((a, b))) for a, b, _ in rf_pairs}
    emb_set = {tuple(sorted((a, b))) for a, b, _ in emb_pairs}
    only_emb = emb_set - rf_set
    only_rf = rf_set - emb_set
    both = emb_set & rf_set

    by_id = {m["mention_id"]: m for m in mentions}
    emb_sim = {tuple(sorted((a, b))): sim for a, b, sim in emb_pairs}
    only_emb_rows = []
    for a, b in sorted(only_emb):
        ma, mb = by_id[a], by_id[b]
        only_emb_rows.append(
            {
                "mention_id_a": a,
                "mention_id_b": b,
                "sim": emb_sim.get(tuple(sorted((a, b)))),
                "profile_a": {
                    "normalized_name": ma.get("normalized_name"),
                    "presentable_name": ma.get("presentable_name"),
                    "court": ma.get("court"),
                    "ucid": ma.get("ucid"),
                    "role": ma.get("role"),
                    "docket_source": ma.get("docket_source"),
                    "year": ma.get("year"),
                    "fjc_nid": ma.get("fjc_nid"),
                    "profile": ma.get("profile"),
                },
                "profile_b": {
                    "normalized_name": mb.get("normalized_name"),
                    "presentable_name": mb.get("presentable_name"),
                    "court": mb.get("court"),
                    "ucid": mb.get("ucid"),
                    "role": mb.get("role"),
                    "docket_source": mb.get("docket_source"),
                    "year": mb.get("year"),
                    "fjc_nid": mb.get("fjc_nid"),
                    "profile": mb.get("profile"),
                },
            }
        )

    out = {
        "n_mentions": len(mentions),
        "tier0_merges": t0.get("merges"),
        "rapidfuzz_marginal_pairs": len(rf_pairs),
        "ollama_faiss_marginal_pairs": len(emb_pairs),
        "overlap_pairs": len(both),
        "only_embedding": len(only_emb),
        "only_rapidfuzz": len(only_rf),
        "embedding_backend": pack.get("backend"),
        "definition": "marginal = same-block pairs with sim>=min not already merged by Tier0",
        "only_embedding_pairs": only_emb_rows,
    }
    reports = resolve_path(cfg, cfg["io"]["reports_dir"])
    reports.mkdir(parents=True, exist_ok=True)
    path = reports / "tier2_marginal_recall.json"
    path.write_text(json.dumps(out, indent=2))
    print(json.dumps({k: v for k, v in out.items() if k != "only_embedding_pairs"}, indent=2))
    print(f"Wrote {path} (only_embedding_pairs={len(only_emb_rows)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
