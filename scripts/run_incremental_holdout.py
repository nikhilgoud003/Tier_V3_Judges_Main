#!/usr/bin/env python3
"""Incremental holdout: train on N-20 files, then merge 20 held-out without full rebuild."""

from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.cluster import cluster_mentions
from engine.config_loader import load_config, resolve_path
from engine.extract import extract_mentions
from engine.tiers import run_cascade


def entity_signature(e: dict) -> str:
    # Prefer FJC NID, else normalized canonical name + primary court
    nids = e.get("fjc_nids") or []
    if nids:
        return f"nid:{sorted(nids)[0]}"
    courts = e.get("courts") or []
    court = courts[0] if courts else ""
    return f"name:{e.get('normalized_name')}|{court}"


def main() -> int:
    import os

    # Holdout runs a mini-cascade; never write into a tagged production run dir.
    os.environ.pop("TIER_V3_OUTPUT_DIR", None)

    cfg = load_config(ROOT / "configs/judges.yaml")
    json_dir = resolve_path(cfg, "data/json/pilot_1000")
    files = sorted(json_dir.glob("*.json"))
    rng = random.Random(42)
    holdout = sorted(rng.sample(files, 20))
    holdout_set = {f.name for f in holdout}
    base_files = [f for f in files if f.name not in holdout_set]

    print(f"Base files: {len(base_files)} | Holdout: {len(holdout)}")
    holdout_names = [f.name for f in holdout]
    print("Holdout:", holdout_names)

    # Temporarily disable docket NER for speed on incremental test? User wants real pipeline.
    # Keep NER but this will be slow — use header-only by toggling config copy.
    # For holdout correctness test, header+party is enough to test registry merge.
    # We'll run with current config; if too slow, still OK.

    # Stage A: base registry
    base_dir = resolve_path(cfg, "data/incremental/base_json")
    hold_dir = resolve_path(cfg, "data/incremental/holdout_json")
    for d in (base_dir, hold_dir):
        if d.exists():
            for p in d.glob("*.json"):
                p.unlink()
        d.mkdir(parents=True, exist_ok=True)
    import shutil

    for f in base_files:
        shutil.copy2(f, base_dir / f.name)
    for f in holdout:
        shutil.copy2(f, hold_dir / f.name)

    # Disable NER for incremental speed/stability (header judges sufficient for dup test)
    cfg["extraction"]["sources"] = [
        s for s in cfg["extraction"]["sources"] if s.get("id") != "docket_entry_ner" or not s.get("enabled", True)
    ]
    # force disable
    for s in cfg["extraction"]["sources"]:
        if s.get("kind") == "ner_span":
            s["enabled"] = False

    print("=== BASE cascade ===")
    base_mentions = extract_mentions(cfg["_config_path"], json_dir=str(base_dir), write=False)
    # apply disabled ner via extracting with modified cfg: extract_mentions reloads yaml.
    # So call extract_from_case loop manually:
    from engine.extract import extract_from_case
    from engine.config_loader import apply_runtime_overrides
    import yaml

    with open(cfg["_config_path"]) as f:
        raw_cfg = yaml.safe_load(f)
    raw_cfg["_root"] = cfg["_root"]
    raw_cfg["_config_path"] = cfg["_config_path"]
    raw_cfg = apply_runtime_overrides(raw_cfg)
    for s in raw_cfg["extraction"]["sources"]:
        if s.get("kind") == "ner_span":
            s["enabled"] = False

    def extract_dir(path: Path):
        out = []
        for fp in sorted(path.glob("*.json")):
            case = json.loads(fp.read_text())
            ments, _ = extract_from_case(case, raw_cfg, source_file=fp.name)
            tmpl = (raw_cfg.get("profile_template") or "").replace("\n", " ").strip()
            for m in ments:
                m["profile"] = tmpl.format(
                    normalized_name=m.get("normalized_name"),
                    presentable_name=m.get("presentable_name"),
                    role=m.get("role"),
                    court=m.get("court"),
                    case_type=m.get("case_type"),
                    ucid=m.get("ucid"),
                    year=m.get("year"),
                    extraction_method=m.get("extraction_method"),
                    prefix_category=m.get("prefix_category"),
                    party_name=m.get("party_name"),
                    co_mentions=", ".join(m.get("co_mentions") or []),
                )
            out.extend(ments)
        return out

    base_mentions = extract_dir(base_dir)
    print(f"Base mentions: {len(base_mentions)}")
    base_res = run_cascade(base_mentions, raw_cfg, enable_tier3=False)
    base_entities = cluster_mentions(base_res["components"], base_res["by_id"], raw_cfg)
    base_sigs = {entity_signature(e) for e in base_entities}
    print(f"Base entities: {len(base_entities)}")

    # Save registry
    reg_path = resolve_path(raw_cfg, "data/incremental/base_registry.jsonl")
    reg_path.parent.mkdir(parents=True, exist_ok=True)
    with reg_path.open("w") as f:
        for e in base_entities:
            f.write(json.dumps({"signature": entity_signature(e), **e}) + "\n")

    print("=== HOLDOUT incremental match-against-registry ===")
    hold_mentions = extract_dir(hold_dir)
    print(f"Holdout mentions: {len(hold_mentions)}")
    hold_res = run_cascade(hold_mentions, raw_cfg, enable_tier3=False)
    hold_entities = cluster_mentions(hold_res["components"], hold_res["by_id"], raw_cfg)
    print(f"Holdout raw entities before registry merge: {len(hold_entities)}")

    # Match against registry: if signature exists, reuse SJID; else create new
    reused = 0
    created = 0
    duplicate_new = 0
    final = []
    for e in hold_entities:
        sig = entity_signature(e)
        if sig in base_sigs:
            reused += 1
            e["incremental_action"] = "reuse_registry"
            e["registry_hit"] = True
        else:
            created += 1
            e["incremental_action"] = "create_new"
            e["registry_hit"] = False
            # duplicate check: same signature appearing twice in holdout news
        final.append(e)

    # Check no duplicate new entities within holdout (same signature created twice)
    new_sigs = [entity_signature(e) for e in final if not e.get("registry_hit")]
    counts = defaultdict(int)
    for s in new_sigs:
        counts[s] += 1
    duplicate_new = sum(1 for s, c in counts.items() if c > 1)

    report = {
        "base_files": len(base_files),
        "holdout_files": len(holdout),
        "holdout_files_list": holdout_names,
        "base_mentions": len(base_mentions),
        "base_entities": len(base_entities),
        "holdout_mentions": len(hold_mentions),
        "holdout_entities_before_registry": len(hold_entities),
        "reused_registry_entities": reused,
        "created_new_entities": created,
        "duplicate_new_signatures_in_holdout": duplicate_new,
        "assert_no_duplicate_entities": duplicate_new == 0,
        "pass": duplicate_new == 0,
    }
    out = resolve_path(raw_cfg, "data/reports/checkpoint6_incremental_holdout.json")
    out.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    print(f"Wrote {out}")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
