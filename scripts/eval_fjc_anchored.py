#!/usr/bin/env python3
"""FJC-anchored evaluation (gold-free): NID purity, cohesion, attachment sample.

Outputs:
  data/reports/fjc_anchored_eval.md
  data/reports/fjc_anchored_eval.json
"""
from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.config_loader import load_config, resolve_path
from engine.fjc import link_mentions_to_fjc, load_fjc_index


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def docket_snippet(json_dir: Path, mention: dict, window: int = 180) -> str:
    """Best-effort docket text around a line_entry mention."""
    src = mention.get("source_file") or ""
    fp = json_dir / src
    if not fp.exists():
        # try basename match
        matches = list(json_dir.glob(Path(src).name)) if src else []
        fp = matches[0] if matches else None
    if not fp or not fp.exists():
        return "(docket JSON not found)"
    try:
        case = json.loads(fp.read_text(encoding="utf-8"))
    except Exception as e:
        return f"(JSON load error: {e})"
    docket = case.get("docket") or []
    idx = mention.get("docket_index")
    if idx is None or not isinstance(idx, int) or idx < 0 or idx >= len(docket):
        # fallback: search raw_name in docket texts
        raw = (mention.get("raw_name") or mention.get("normalized_name") or "").strip()
        for entry in docket:
            text = entry.get("docket_text") or ""
            if raw and raw.lower() in text.lower():
                i = text.lower().find(raw.lower())
                lo = max(0, i - window // 3)
                hi = min(len(text), i + len(raw) + window // 3)
                return text[lo:hi].replace("\n", " ").strip()
        return "(no matching docket entry)"
    text = (docket[idx].get("docket_text") or "").replace("\n", " ").strip()
    raw = (mention.get("raw_name") or "").strip()
    if raw and raw.lower() in text.lower():
        i = text.lower().find(raw.lower())
        lo = max(0, i - window // 3)
        hi = min(len(text), i + len(raw) + 2 * window // 3)
        return text[lo:hi].strip()
    if len(text) > window:
        return text[:window] + "…"
    return text


def main() -> int:
    import argparse
    import os

    ap = argparse.ArgumentParser(description="FJC-anchored eval against a Phase C run.")
    ap.add_argument(
        "--run-dir",
        default=None,
        help="Run folder (sets TIER_V3_OUTPUT_DIR). Default: env or config data/ paths.",
    )
    args, _ = ap.parse_known_args()
    if args.run_dir:
        os.environ["TIER_V3_OUTPUT_DIR"] = str(Path(args.run_dir).resolve())

    cfg = load_config(ROOT / "configs/judges.yaml")
    reports = resolve_path(cfg, cfg["io"]["reports_dir"])
    reports.mkdir(parents=True, exist_ok=True)
    json_dir = resolve_path(cfg, "data/json/pilot_1000")
    if os.environ.get("TIER_V3_JSON_DIR"):
        json_dir = Path(os.environ["TIER_V3_JSON_DIR"])

    entities = load_jsonl(resolve_path(cfg, cfg["io"]["clusters_out"]))
    mentions = load_jsonl(resolve_path(cfg, cfg["io"]["mentions_out"]))
    by_id = {m["mention_id"]: m for m in mentions}

    if not entities or not mentions:
        print(
            json.dumps(
                {
                    "error": "empty entities/mentions — wrong --run-dir?",
                    "run_dir": os.environ.get("TIER_V3_OUTPUT_DIR"),
                },
                indent=2,
            )
        )
        return 1

    # Re-link FJC (mentions JSONL does not persist nids)
    honorifics = (cfg.get("normalization") or {}).get("strip_honorifics") or []
    strip_chars = (cfg.get("normalization") or {}).get("strip_chars") or ""
    fjc_path = resolve_path(cfg, "data/judges_fjc.csv")
    crosswalk = resolve_path(cfg, "data/external/fjc_court_crosswalk.json")
    fjc_index = load_fjc_index(fjc_path, crosswalk, honorifics, strip_chars)
    link_stats = link_mentions_to_fjc(mentions, fjc_index)
    # refresh by_id refs (link mutates in place)
    by_id = {m["mention_id"]: m for m in mentions}

    mid_to_ent: dict[str, dict] = {}
    for e in entities:
        for mid in e.get("mention_ids") or []:
            mid_to_ent[mid] = e

    # --- (a) NID purity ---
    # Prefer live re-aggregation from linked mentions over stale entity.fjc_nids
    impure: list[dict] = []
    anchored_entities = 0
    for e in entities:
        mids = e.get("mention_ids") or []
        nid_to_mids: dict[str, list[str]] = defaultdict(list)
        for mid in mids:
            m = by_id.get(mid)
            if not m:
                continue
            nid = m.get("fjc_nid")
            if nid:
                nid_to_mids[str(nid)].append(mid)
        nids = sorted(nid_to_mids.keys())
        if not nids:
            continue
        anchored_entities += 1
        if len(nids) < 2:
            continue
        evidence = []
        for nid in nids:
            for mid in nid_to_mids[nid][:5]:
                m = by_id[mid]
                evidence.append(
                    {
                        "fjc_nid": nid,
                        "mention_id": mid,
                        "normalized_name": m.get("normalized_name"),
                        "raw_name": m.get("raw_name"),
                        "ucid": m.get("ucid"),
                        "court": m.get("court"),
                        "docket_source": m.get("docket_source"),
                        "profile": (m.get("profile") or "")[:240],
                    }
                )
        impure.append(
            {
                "entity_id": e.get("entity_id"),
                "sjid": e.get("sjid"),
                "canonical_name": e.get("canonical_name"),
                "normalized_name": e.get("normalized_name"),
                "fjc_nids": nids,
                "n_mentions": e.get("n_mentions"),
                "evidence": evidence,
            }
        )

    purity_pct = (
        round(100.0 * (anchored_entities - len(impure)) / anchored_entities, 2)
        if anchored_entities
        else None
    )

    # --- (b) NID cohesion ---
    nid_to_mids: dict[str, list[str]] = defaultdict(list)
    for m in mentions:
        nid = m.get("fjc_nid")
        if nid:
            nid_to_mids[str(nid)].append(m["mention_id"])

    multi_nids = {nid: mids for nid, mids in nid_to_mids.items() if len(mids) >= 2}
    cohesive = 0
    fragmented: list[dict] = []
    for nid, mids in sorted(multi_nids.items(), key=lambda kv: -len(kv[1])):
        ents = sorted({mid_to_ent[m]["entity_id"] for m in mids if m in mid_to_ent})
        if len(ents) <= 1:
            cohesive += 1
            continue
        by_ent: dict[str, list[dict]] = defaultdict(list)
        for mid in mids:
            e = mid_to_ent.get(mid)
            m = by_id[mid]
            by_ent[e["entity_id"] if e else "MISSING"].append(
                {
                    "mention_id": mid,
                    "normalized_name": m.get("normalized_name"),
                    "ucid": m.get("ucid"),
                    "court": m.get("court"),
                    "docket_source": m.get("docket_source"),
                }
            )
        fragmented.append(
            {
                "fjc_nid": nid,
                "n_mentions": len(mids),
                "n_entities": len(ents),
                "entity_ids": ents,
                "by_entity": {k: v[:8] for k, v in by_ent.items()},
                "fjc_presentable": (fjc_index.get("by_nid") or {}).get(nid, {}).get("presentable"),
            }
        )

    cohesion_pct = (
        round(100.0 * cohesive / len(multi_nids), 2) if multi_nids else None
    )

    # --- (c) Attachment analysis ---
    # Unlinked line_entry mentions that joined an FJC-anchored entity
    attachments: list[dict] = []
    for e in entities:
        mids = e.get("mention_ids") or []
        linked = [by_id[m] for m in mids if m in by_id and by_id[m].get("fjc_nid")]
        if not linked:
            continue
        anchor_nids = sorted({str(m["fjc_nid"]) for m in linked})
        for mid in mids:
            m = by_id.get(mid)
            if not m:
                continue
            if m.get("fjc_nid"):
                continue
            if m.get("docket_source") != "line_entry":
                continue
            attachments.append(
                {
                    "mention_id": mid,
                    "mention_name": m.get("normalized_name"),
                    "raw_name": m.get("raw_name"),
                    "ucid": m.get("ucid"),
                    "entity_id": e.get("entity_id"),
                    "entity_name": e.get("normalized_name") or e.get("canonical_name"),
                    "entity_fjc_nids": anchor_nids,
                    "docket_snippet": docket_snippet(json_dir, m),
                }
            )

    rng = random.Random(20260803)
    sample_n = min(30, len(attachments))
    sample = rng.sample(attachments, sample_n) if attachments else []

    payload = {
        "n_entities": len(entities),
        "n_mentions": len(mentions),
        "fjc_link_stats": link_stats,
        "purity": {
            "n_fjc_anchored_entities": anchored_entities,
            "n_impure_multi_nid": len(impure),
            "purity_pct": purity_pct,
            "impure_entities": impure,
        },
        "cohesion": {
            "n_nids_with_2plus_mentions": len(multi_nids),
            "n_cohesive": cohesive,
            "n_fragmented": len(fragmented),
            "cohesion_pct": cohesion_pct,
            "fragmented_nids": fragmented,
        },
        "attachment": {
            "n_unlinked_line_entry_on_fjc_entities": len(attachments),
            "sample_n": sample_n,
            "sample": sample,
        },
    }
    (reports / "fjc_anchored_eval.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    # Markdown report
    lines = [
        "# FJC-anchored evaluation (gold-free)",
        "",
        f"Entities: **{len(entities)}** | Mentions: **{len(mentions)}** | "
        f"Linked mentions: **{link_stats.get('linked_court_unique', 0) + link_stats.get('linked_global_unique', 0)}** "
        f"(court-unique {link_stats.get('linked_court_unique')}, global-unique {link_stats.get('linked_global_unique')})",
        "",
        "## Headlines",
        "",
        f"| Metric | Value |",
        f"|--------|------:|",
        f"| **NID purity** (anchored entities with ≤1 NID) | **{purity_pct}%** "
        f"({anchored_entities - len(impure)}/{anchored_entities}) |",
        f"| **NID cohesion** (NIDs with ≥2 mentions → 1 entity) | **{cohesion_pct}%** "
        f"({cohesive}/{len(multi_nids)}) |",
        f"| Impure multi-NID entities (proven false merges) | {len(impure)} |",
        f"| Fragmented NIDs | {len(fragmented)} |",
        f"| Unlinked line_entry mentions on FJC-anchored entities | {len(attachments)} |",
        "",
        "## (a) NID purity — multi-NID entities",
        "",
    ]
    if not impure:
        lines.append("**None.** No entity contains 2+ distinct FJC NIDs after re-link aggregation.")
        lines.append("")
    else:
        lines.append(f"**{len(impure)}** proven false merges (full evidence in JSON).")
        lines.append("")
        for item in impure[:25]:
            lines.append(f"### {item['entity_id']} — {item['normalized_name']}")
            lines.append(f"- SJID: `{item['sjid']}` | NIDs: `{item['fjc_nids']}` | mentions: {item['n_mentions']}")
            lines.append("")
            lines.append("| NID | mention | name | ucid | source |")
            lines.append("|-----|---------|------|------|--------|")
            for ev in item["evidence"]:
                lines.append(
                    f"| {ev['fjc_nid']} | `{ev['mention_id']}` | {ev['normalized_name']} | "
                    f"{ev['ucid']} | {ev['docket_source']} |"
                )
            lines.append("")

    lines += [
        "## (b) NID cohesion — fragmented NIDs",
        "",
    ]
    if not fragmented:
        lines.append("**None.** Every NID with ≥2 linked mentions resolved to a single entity.")
        lines.append("")
    else:
        lines.append(f"**{len(fragmented)}** fragmented NIDs (showing up to 40).")
        lines.append("")
        for frag in fragmented[:40]:
            lines.append(
                f"### NID `{frag['fjc_nid']}` — {frag.get('fjc_presentable') or '?'} "
                f"({frag['n_mentions']} mentions → {frag['n_entities']} entities)"
            )
            lines.append(f"- Entity IDs: `{frag['entity_ids']}`")
            for eid, ms in frag["by_entity"].items():
                names = ", ".join(sorted({x['normalized_name'] for x in ms})[:6])
                lines.append(f"  - `{eid}`: {names}")
            lines.append("")

    lines += [
        "## (c) Attachment sample — unlinked line_entry on FJC entities",
        "",
        f"Pool size: **{len(attachments)}**. Showing stratified random sample of **{sample_n}** (seed=20260803).",
        "",
    ]
    for i, a in enumerate(sample, 1):
        lines.append(f"### Sample {i}")
        lines.append(f"- Mention: **{a['mention_name']}** (`{a['mention_id']}`) — ucid `{a['ucid']}`")
        lines.append(
            f"- Joined entity: **{a['entity_name']}** (`{a['entity_id']}`) — FJC NIDs `{a['entity_fjc_nids']}`"
        )
        lines.append(f"- Docket snippet: _{a['docket_snippet']}_")
        lines.append("")

    lines.append("---")
    lines.append(f"Machine-readable: `data/reports/fjc_anchored_eval.json`")
    md = "\n".join(lines)
    (reports / "fjc_anchored_eval.md").write_text(md, encoding="utf-8")
    print(
        json.dumps(
            {
                "purity_pct": purity_pct,
                "cohesion_pct": cohesion_pct,
                "n_impure": len(impure),
                "n_fragmented": len(fragmented),
                "n_attachments": len(attachments),
                "sample_n": sample_n,
            },
            indent=2,
        )
    )
    print(f"Wrote {reports / 'fjc_anchored_eval.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
