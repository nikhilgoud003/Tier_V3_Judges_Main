#!/usr/bin/env python3
"""Replay Tier0→Tier2 from a saved embedding pack and fingerprint the output.

No Ollama calls: the FAISS pack is rebuilt from vectors.npy/id_map.jsonl of an
existing run, so repeated invocations differ only in process-level nondeterminism
(hash seed, thread count). Used to prove the Tier2 candidate set is reproducible.

Usage:
  python scripts/check_tier2_determinism.py RUN_DIR [--scratch DIR]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--scratch", default="/tmp/tier2_det")
    args = ap.parse_args()

    run_dir = Path(args.run_dir)
    scratch = Path(args.scratch)
    scratch.mkdir(parents=True, exist_ok=True)
    os.environ["TIER_V3_OUTPUT_DIR"] = str(scratch)

    import numpy as np

    from engine import tiers
    from engine.config_loader import load_config
    from engine.embeddings import build_faiss_ip_index

    emb_dir = run_dir / "embeddings" / "judges"
    vectors = np.ascontiguousarray(np.load(emb_dir / "vectors.npy"), dtype=np.float32)
    ids = [json.loads(l)["mention_id"] for l in (emb_dir / "id_map.jsonl").open() if l.strip()]
    assert len(ids) == vectors.shape[0], (len(ids), vectors.shape)

    def fake_pack(mentions, cfg):
        return {
            "index": build_faiss_ip_index(vectors),
            "vectors": vectors,
            "ids": ids,
            "id_to_row": {mid: i for i, mid in enumerate(ids)},
            "backend": "ollama+faiss(replayed)",
        }

    tiers.build_ollama_faiss_pack = fake_pack

    cfg = load_config(str(ROOT / "configs" / "judges.yaml"))
    mentions = [
        json.loads(l)
        for l in (run_dir / "mentions" / "judges_mentions.jsonl").open()
        if l.strip()
    ]

    result = tiers.run_cascade(mentions, cfg, enable_tier3=False)

    journal = scratch / "decisions" / "decisions.jsonl"
    rows = [json.loads(l) for l in journal.open() if l.strip()]
    pair_rows = sorted(
        f"{r.get('method')}|{r.get('decision')}|" + "|".join(sorted([r.get("mention_id_a") or "", r.get("mention_id_b") or ""]))
        for r in rows
        if r.get("mention_id_a") and r.get("mention_id_b")
    )
    fp = hashlib.sha256("\n".join(pair_rows).encode()).hexdigest()

    t2 = result.get("tier2", {})
    out = {
        "hash_seed": os.environ.get("PYTHONHASHSEED", "<random>"),
        "faiss_threads": os.environ.get("TIER_V3_FAISS_THREADS", "1"),
        "candidate_pairs": t2.get("candidate_pairs"),
        "auto_merges": t2.get("auto_merges"),
        "ambiguous": t2.get("ambiguous"),
        "blocked_by_barrier": t2.get("blocked_by_barrier"),
        "name_gate": t2.get("name_gate"),
        "tier0_merges": (result.get("tier0") or {}).get("merges"),
        "tier1_blocks": result.get("tier1_blocks"),
        "pair_decision_fingerprint": fp,
        "n_pair_rows": len(pair_rows),
    }
    print("DETERMINISM_RESULT " + json.dumps(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
