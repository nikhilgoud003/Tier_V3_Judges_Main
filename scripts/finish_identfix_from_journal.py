#!/usr/bin/env python3
"""Finish identfix run: rebuild UF from decisions journal → cluster → RDF → gates."""

from __future__ import annotations

import json
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.cluster import cluster_mentions
from engine.config_loader import load_config, resolve_path
from engine.rdf_emit import emit_ttl
from engine.tiers import UnionFind

OUT = ROOT / "data/runs/final_v3_14b_identfix"
MERGE = {
    "MERGE_TIER0",
    "MERGE_TIER2",
    "MERGE_TIER3",
    "MERGE_UCID_ANCHOR",
}


def main() -> int:
    os.environ["TIER_V3_OUTPUT_DIR"] = str(OUT)
    cfg = load_config(ROOT / "configs/judges.yaml")
    ments = [json.loads(l) for l in (OUT / "mentions" / "judges_mentions.jsonl").open()]
    by_id = {m["mention_id"]: m for m in ments}
    uf = UnionFind()
    for m in ments:
        uf.add(m["mention_id"])

    dec_path = OUT / "decisions" / "decisions.jsonl"
    stats = Counter()
    methods = Counter()
    for line in dec_path.open():
        d = json.loads(line)
        stats[d.get("decision")] += 1
        if d.get("decision") in MERGE:
            a, b = d.get("mention_id_a"), d.get("mention_id_b")
            if a and b and a in by_id and b in by_id:
                uf.union(a, b)
                methods[d.get("method") or "?"] += 1

    entities = cluster_mentions(uf.components(), by_id, cfg, uf)
    ent_path = resolve_path(cfg, cfg["io"]["clusters_out"])
    with ent_path.open("w", encoding="utf-8") as f:
        for e in entities:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")

    ttl = emit_ttl(entities, ments, dec_path, cfg)
    summary = {
        "n_mentions": len(ments),
        "n_entities": len(entities),
        "decision_counts": dict(stats),
        "merge_methods": dict(methods.most_common(20)),
        "tier0_exact_name_court": methods.get("tier0.exact_name_court", 0),
        "ttl": str(ttl),
        "entities_path": str(ent_path),
    }
    (OUT / "reports").mkdir(parents=True, exist_ok=True)
    (OUT / "reports" / "identfix_finish.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
