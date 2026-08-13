"""Union-find clustering + merge verification → entity registry.

A5 safety rail
--------------
1. **Cascade-time (primary):** ``engine.tiers.large_cluster_merge_blocked``
   prevents Tier2 auto-merge when both UF components are ≥
   ``clustering.large_cluster_verify_min_size``. Tier3 MATCH that would fuse
   two large clusters must meet ``barrier_llm_min_confidence`` (LLM
   re-verification). See ``tier3_adjudicate`` / ``apply_tier2_auto_merges``.

2. **Cluster-time (this module):** after UF components are materialised,
   split any component that contains incompatible surnames (name_gate
   rules) or distinct FJC NIDs / transfer conflicts. ``verify_merges``
   config flag enables the surname split rail.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .config_loader import resolve_path
from .name_compat import names_compatible
from .tiers import UnionFind, transfer_conflict


def cluster_mentions(
    components: dict[str, list[str]],
    by_id: dict[str, dict],
    cfg: dict,
    uf: UnionFind | None = None,
) -> list[dict]:
    """Build entity records from UF components with safety checks."""
    reject = set((cfg.get("clustering") or {}).get("reject_if") or [])
    verify = bool((cfg.get("clustering") or {}).get("verify_merges", True))
    prefix = (cfg.get("clustering") or {}).get("id_prefix", "SJ")
    entities = []
    serial = 0

    # Sort components by size desc for stable IDs
    ordered = sorted(components.items(), key=lambda kv: (-len(kv[1]), kv[0]))

    for root, members in ordered:
        member_mentions = [by_id[m] for m in members if m in by_id]
        if not member_mentions:
            continue

        # Safety: distinct FJC NIDs
        nids = {m.get("fjc_nid") for m in member_mentions if m.get("fjc_nid")}
        if "both_have_distinct_fjc_nids" in reject and len(nids) > 1:
            for m in member_mentions:
                entities.append(_entity_record(prefix, serial, [m], cfg, split_reason="distinct_fjc_nids"))
                serial += 1
            continue

        # Safety: transfer conflicts inside component → mark Ambiguous / split pairs
        if "transfer_clue_conflict" in reject:
            conflict = False
            for i in range(len(member_mentions)):
                for j in range(i + 1, len(member_mentions)):
                    if transfer_conflict(member_mentions[i], member_mentions[j]):
                        conflict = True
                        break
                if conflict:
                    break
            if conflict:
                name_counts = Counter(m["normalized_name"] for m in member_mentions)
                top_name, _ = name_counts.most_common(1)[0]
                keep = [m for m in member_mentions if m["normalized_name"] == top_name]
                rest = [m for m in member_mentions if m["normalized_name"] != top_name]
                entities.append(_entity_record(prefix, serial, keep, cfg, split_reason=None))
                serial += 1
                for m in rest:
                    entities.append(
                        _entity_record(
                            prefix,
                            serial,
                            [m],
                            cfg,
                            split_reason="transfer_clue_conflict",
                            sentinel="Ambiguous",
                        )
                    )
                    serial += 1
                continue

        # A5 cluster-time surname rail: split incompatible surname groups
        if verify and len(member_mentions) >= 2:
            groups = _split_by_name_compat(member_mentions, cfg)
            if len(groups) > 1:
                for grp in groups:
                    entities.append(
                        _entity_record(
                            prefix,
                            serial,
                            grp,
                            cfg,
                            split_reason="name_gate_cluster_split" if len(groups) > 1 else None,
                        )
                    )
                    serial += 1
                continue

        entities.append(_entity_record(prefix, serial, member_mentions, cfg))
        serial += 1

    out = resolve_path(cfg, cfg["io"]["clusters_out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        for e in entities:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")

    reg = resolve_path(cfg, (cfg.get("incremental") or {}).get("registry_path", "data/clusters/judges_entity_registry.jsonl"))
    with open(reg, "w", encoding="utf-8") as f:
        for e in entities:
            f.write(
                json.dumps(
                    {
                        "entity_id": e["entity_id"],
                        "canonical_name": e["canonical_name"],
                        "normalized_name": e["normalized_name"],
                        "courts": e["courts"],
                        "sjid": e["sjid"],
                        "mention_ids": e["mention_ids"],
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )

    return entities


def _split_by_name_compat(mentions: list[dict], cfg: dict) -> list[list[dict]]:
    """Union-find over mentions using names_compatible as the edge predicate."""
    n = len(mentions)
    parent = list(range(n))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i: int, j: int) -> None:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[rj] = ri

    for i in range(n):
        for j in range(i + 1, n):
            ok, _ = names_compatible(mentions[i], mentions[j], cfg=cfg)
            if ok:
                union(i, j)

    buckets: dict[int, list[dict]] = defaultdict(list)
    for i, m in enumerate(mentions):
        buckets[find(i)].append(m)
    return list(buckets.values())


def _entity_record(
    prefix: str,
    serial: int,
    mentions: list[dict],
    cfg: dict,
    split_reason: str | None = None,
    sentinel: str | None = None,
) -> dict[str, Any]:
    sjid = sentinel or f"{prefix}{serial:06d}"
    names = Counter(m["normalized_name"] for m in mentions)
    canonical_norm, _ = names.most_common(1)[0]
    presentable = next(
        (m["presentable_name"] for m in mentions if m["normalized_name"] == canonical_norm),
        mentions[0]["presentable_name"],
    )
    courts = sorted({m.get("court") for m in mentions if m.get("court")})
    ucids = sorted({m.get("ucid") for m in mentions if m.get("ucid")})
    return {
        "entity_id": f"ent_{serial:06d}",
        "sjid": sjid,
        "entity_type": cfg.get("entity_type"),
        "canonical_name": presentable,
        "normalized_name": canonical_norm,
        "name_variants": sorted(names.keys()),
        "courts": courts,
        "ucids": ucids,
        "n_mentions": len(mentions),
        "mention_ids": [m["mention_id"] for m in mentions],
        "fjc_nids": sorted({m.get("fjc_nid") for m in mentions if m.get("fjc_nid")}),
        "fjc_match_methods": sorted(
            {
                m.get("fjc_match_method")
                for m in mentions
                if m.get("fjc_nid") and m.get("fjc_match_method")
            }
        ),
        "split_reason": split_reason,
        "sentinel": sentinel,
    }
