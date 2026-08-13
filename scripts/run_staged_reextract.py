#!/usr/bin/env python3
"""Staged re-extract: name-gate only, then name-gate+validity. Report counts."""
from __future__ import annotations

import json
import os
import shutil
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.config_loader import load_config
from engine.extract import extract_mentions


def count_lines(p: Path) -> int:
    if not p.exists():
        return 0
    return sum(1 for _ in p.open())


def main() -> int:
    json_dir = ROOT / "data/json/pilot_1000"
    reports = ROOT / "data/reports"
    reports.mkdir(parents=True, exist_ok=True)
    stage_dir = reports / "stage_extracts"
    stage_dir.mkdir(parents=True, exist_ok=True)

    before = count_lines(ROOT / "data/reports/archive_stage_original/judges_mentions.jsonl")
    if before == 0:
        before = 16670

    # --- Stage B: name-gate (regex fix) only ---
    os.environ["TIER_V3_OUTPUT_DIR"] = str(stage_dir / "name_gate")
    (stage_dir / "name_gate").mkdir(parents=True, exist_ok=True)
    cfg = load_config(ROOT / "configs/judges.yaml")
    cfg.setdefault("name_validity", {})["enabled"] = False
    # extract_mentions reloads config from path — write temp config
    import yaml

    cfg_path_b = stage_dir / "judges_name_gate_only.yaml"
    raw = yaml.safe_load((ROOT / "configs/judges.yaml").read_text())
    raw["name_validity"]["enabled"] = False
    cfg_path_b.write_text(yaml.dump(raw, sort_keys=False))
    print("=== Stage B: name-gate only ===", flush=True)
    ments_b = extract_mentions(str(cfg_path_b), json_dir=str(json_dir), write=True)
    n_b = len(ments_b)
    shutil.copy(
        stage_dir / "name_gate" / "mentions" / "judges_mentions.jsonl",
        stage_dir / "mentions_name_gate_only.jsonl",
    )

    # --- Stage C: name-gate + validity ---
    os.environ["TIER_V3_OUTPUT_DIR"] = str(stage_dir / "name_gate_validity")
    (stage_dir / "name_gate_validity").mkdir(parents=True, exist_ok=True)
    raw["name_validity"]["enabled"] = True
    cfg_path_c = stage_dir / "judges_name_gate_validity.yaml"
    cfg_path_c.write_text(yaml.dump(raw, sort_keys=False))
    print("=== Stage C: name-gate + validity ===", flush=True)
    # Clear env so live paths also get updated OR write to live
    # User expects live mentions updated — extract once more to default paths
    del os.environ["TIER_V3_OUTPUT_DIR"]
    raw_live = yaml.safe_load((ROOT / "configs/judges.yaml").read_text())
    assert raw_live["name_validity"]["enabled"] is True
    ments_c = extract_mentions(str(ROOT / "configs/judges.yaml"), json_dir=str(json_dir), write=True)
    n_c = len(ments_c)

    q_path = ROOT / "data/mentions/quarantine_name_validity.jsonl"
    quarantined = [json.loads(l) for l in q_path.open()] if q_path.exists() else []
    by_reason: Counter = Counter()
    for q in quarantined:
        for r in q.get("quarantine_reason") or q.get("name_validity_reasons") or []:
            by_reason[r.split(":")[0]] += 1

    import random

    rng = random.Random(20260804)
    sample = rng.sample(quarantined, min(30, len(quarantined))) if quarantined else []

    report = {
        "n_mentions_original": before,
        "n_mentions_name_gate_only": n_b,
        "n_mentions_name_gate_validity": n_c,
        "n_quarantined": len(quarantined),
        "quarantine_by_reason": dict(by_reason.most_common()),
        "delta_original_to_name_gate": before - n_b,
        "delta_name_gate_to_validity": n_b - n_c,
        "sample30_quarantined": [
            {
                "normalized_name": s.get("normalized_name"),
                "raw_name": s.get("raw_name"),
                "reasons": s.get("quarantine_reason") or s.get("name_validity_reasons"),
                "ucid": s.get("ucid"),
                "docket_source": s.get("docket_source"),
                "prefix_category": s.get("prefix_category"),
                "extraction_method": s.get("extraction_method"),
            }
            for s in sample
        ],
    }
    (reports / "name_validity_reextract_report.json").write_text(json.dumps(report, indent=2))
    md = [
        "# Re-extract report (name-gate ± validity)",
        "",
        f"| Stage | Mentions |",
        f"|-------|--------:|",
        f"| Original (archived) | **{before}** |",
        f"| Name-gate only (regex fix) | **{n_b}** |",
        f"| Name-gate + validity gate | **{n_c}** |",
        f"| Quarantined (validity) | **{len(quarantined)}** |",
        "",
        "## Quarantine by reason",
        "",
        "| Reason | Count |",
        "|--------|------:|",
    ]
    for r, c in by_reason.most_common():
        md.append(f"| {r} | {c} |")
    md += ["", "## Sample 30 quarantined (over-filter check)", ""]
    for i, s in enumerate(sample, 1):
        md.append(
            f"{i}. `{s.get('normalized_name')}` — {s.get('quarantine_reason') or s.get('name_validity_reasons')} "
            f"| {s.get('docket_source')}/{s.get('prefix_category') or s.get('extraction_method')} | {s.get('ucid')}"
        )
    (reports / "name_validity_reextract_report.md").write_text("\n".join(md))
    print(json.dumps({k: report[k] for k in report if k != "sample30_quarantined"}, indent=2))
    print(f"Wrote {reports / 'name_validity_reextract_report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
