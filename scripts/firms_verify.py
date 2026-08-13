#!/usr/bin/env python3
"""Firms verification (no gold): config-adapted invariants + 100-decision audit.

Invariants (configs/firms.yaml clustering.consistency_checks):
  - no multi-domain entities (excl. free-mail / shared institutional domains)
  - same non-null firm domain never split across entities (same exclusions)
  - same exact (address, phone) never split across entities

Audit packet: same format as scripts/build_human_audit_packet.py (judges).
"""

from __future__ import annotations

import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Shared institutional / free-mail domains: same domain in multiple entities is OK
SHARED_DOMAINS = {
    "gmail.com",
    "yahoo.com",
    "hotmail.com",
    "outlook.com",
    "aol.com",
    "icloud.com",
    "usdoj.gov",  # many USAO / DOJ offices share
    "fd.org",  # federal defender network
}


def _is_shared_domain(dom: str) -> bool:
    d = (dom or "").strip().lower()
    return (not d) or d in SHARED_DOMAINS or d.endswith(".gov")


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.open() if l.strip()]


def main() -> int:
    run = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/runs/firms_pilot"
    ents = load_jsonl(run / "clusters" / "firms_entities.jsonl")
    ments = {m["mention_id"]: m for m in load_jsonl(run / "mentions" / "firms_mentions.jsonl")}
    decs = load_jsonl(run / "decisions" / "firms_decisions.jsonl")
    out = run / "reports"
    out.mkdir(parents=True, exist_ok=True)

    mid_to_ent = {}
    for e in ents:
        for mid in e.get("mention_ids") or []:
            mid_to_ent[mid] = e.get("entity_id") or e.get("sjid")

    # --- domain uniqueness (same domain never split; excl. shared/gov) ---
    domain_to_ents: dict[str, set[str]] = defaultdict(set)
    for mid, m in ments.items():
        dom = (m.get("domain") or "").strip().lower()
        eid = mid_to_ent.get(mid)
        if dom and eid and not _is_shared_domain(dom):
            domain_to_ents[dom].add(eid)
    domain_viol = {d: sorted(eids) for d, eids in domain_to_ents.items() if len(eids) > 1}

    # --- no multi-domain entities (excl. shared/gov) ---
    multi_domain_ents: list[dict] = []
    for e in ents:
        eid = e.get("entity_id") or e.get("sjid")
        doms: set[str] = set()
        for mid in e.get("mention_ids") or []:
            m = ments.get(mid) or {}
            dom = (m.get("domain") or "").strip().lower()
            if not _is_shared_domain(dom):
                doms.add(dom)
        if len(doms) > 1:
            multi_domain_ents.append(
                {
                    "entity_id": eid,
                    "normalized_name": e.get("normalized_name"),
                    "n_mentions": len(e.get("mention_ids") or []),
                    "domains": sorted(doms)[:8],
                }
            )

    # --- address+phone cohesion (same pair should not split) ---
    key_to_ents: dict[tuple[str, str], set[str]] = defaultdict(set)
    for mid, m in ments.items():
        addr = " ".join((m.get("address") or "").lower().split())
        phone = "".join(ch for ch in (m.get("phone") or "") if ch.isdigit())
        eid = mid_to_ent.get(mid)
        if addr and phone and eid:
            key_to_ents[(addr, phone)].add(eid)
    addr_phone_viol = {
        f"{a}|{p}": sorted(eids) for (a, p), eids in key_to_ents.items() if len(eids) > 1
    }

    # --- class distribution ---
    class_counts = Counter(
        (ments[mid].get("office_class") or "?")
        for e in ents
        for mid in (e.get("mention_ids") or [])[:1]
        if mid in ments
    )

    report = {
        "n_mentions": len(ments),
        "n_entities": len(ents),
        "n_decisions": len(decs),
        "office_class_on_entities": dict(class_counts),
        "multi_domain_entities": len(multi_domain_ents),
        "multi_domain_examples": multi_domain_ents[:15],
        "domain_split_violations": len(domain_viol),
        "domain_split_examples": dict(list(domain_viol.items())[:15]),
        "address_phone_split_violations": len(addr_phone_viol),
        "address_phone_split_examples": dict(list(addr_phone_viol.items())[:10]),
        "decision_counts": dict(Counter(d.get("decision") for d in decs)),
        "shared_domains_excluded": sorted(SHARED_DOMAINS),
    }
    (out / "firms_verify.json").write_text(json.dumps(report, indent=2))

    md = [
        "# Firms verification",
        "",
        f"Run: `{run}`",
        "",
        f"- Mentions: **{report['n_mentions']}**",
        f"- Entities: **{report['n_entities']}**",
        f"- Multi-domain entities (excl. shared/gov): **{report['multi_domain_entities']}**",
        f"- Domain-split violations (excl. shared/gov): **{report['domain_split_violations']}**",
        f"- Address+phone split violations: **{report['address_phone_split_violations']}**",
        "",
        "## Office class (entity canonical sample)",
        "",
    ]
    for k, v in class_counts.most_common():
        md.append(f"- {k}: {v}")
    (out / "firms_verify.md").write_text("\n".join(md))

    # --- stratified 100-decision audit packet ---
    interesting = [
        d
        for d in decs
        if d.get("decision") in {"MERGE_TIER0", "MERGE_TIER2", "MERGE_TIER3", "NO_MATCH", "UNCERTAIN"}
    ]
    by_dec: dict[str, list] = defaultdict(list)
    for d in interesting:
        by_dec[str(d.get("decision"))].append(d)

    rng = random.Random(42)
    quota = {
        "MERGE_TIER0": 30,
        "MERGE_TIER2": 20,
        "MERGE_TIER3": 20,
        "NO_MATCH": 15,
        "UNCERTAIN": 15,
    }
    picked = []
    for dec, n in quota.items():
        pool = by_dec.get(dec) or []
        rng.shuffle(pool)
        picked.extend(pool[:n])
    # fill to 100 from remainder
    leftover = [d for d in interesting if d not in picked]
    rng.shuffle(leftover)
    while len(picked) < 100 and leftover:
        picked.append(leftover.pop())

    audit_rows = []
    for i, d in enumerate(picked, 1):
        a = ments.get(d.get("mention_id_a") or "") or {}
        b = ments.get(d.get("mention_id_b") or "") or {}
        audit_rows.append(
            {
                "audit_id": f"FA{i:03d}",
                "label": "",  # human: SAME / DIFFERENT / UNSURE
                "decision": d.get("decision"),
                "confidence": d.get("confidence"),
                "method": d.get("method"),
                "rationale": d.get("rationale"),
                "a_name": a.get("presentable_name") or a.get("normalized_name"),
                "a_norm": a.get("normalized_name"),
                "a_class": a.get("office_class"),
                "a_domain": a.get("domain"),
                "a_phone": a.get("phone"),
                "a_court": a.get("court"),
                "a_ucid": a.get("ucid"),
                "b_name": b.get("presentable_name") or b.get("normalized_name"),
                "b_norm": b.get("normalized_name"),
                "b_class": b.get("office_class"),
                "b_domain": b.get("domain"),
                "b_phone": b.get("phone"),
                "b_court": b.get("court"),
                "b_ucid": b.get("ucid"),
            }
        )

    (out / "firms_human_audit_100.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in audit_rows) + ("\n" if audit_rows else "")
    )
    lines = [
        "# Firms human audit packet (100 decisions)",
        "",
        "Label each row: **SAME** | **DIFFERENT** | **UNSURE**",
        "",
    ]
    for r in audit_rows:
        lines.append(f"## {r['audit_id']} — `{r['decision']}` conf={r['confidence']} ({r['method']})")
        lines.append("")
        lines.append(f"- **A:** {r['a_name']} | class={r['a_class']} | domain={r['a_domain']} | phone={r['a_phone']} | {r['a_court']} | {r['a_ucid']}")
        lines.append(f"- **B:** {r['b_name']} | class={r['b_class']} | domain={r['b_domain']} | phone={r['b_phone']} | {r['b_court']} | {r['b_ucid']}")
        lines.append(f"- Rationale: {r['rationale']}")
        lines.append(f"- Your label: _{r['label'] or '________'}_")
        lines.append("")
    (out / "firms_human_audit_100.md").write_text("\n".join(lines))

    # --- judges-format stratified 100-decision packet ---
    t0 = [d for d in decs if d.get("decision") == "MERGE_TIER0"]
    t2 = [d for d in decs if d.get("decision") == "MERGE_TIER2"]
    t3 = [d for d in decs if d.get("decision") == "MERGE_TIER3"]
    no_match = [d for d in decs if d.get("decision") == "NO_MATCH"]
    uncertain = [d for d in decs if d.get("decision") == "UNCERTAIN"]
    rng_j = random.Random(20260813)

    def sample_n(pool: list, n: int) -> list:
        if len(pool) <= n:
            return list(pool)
        return rng_j.sample(pool, n)

    strata = [
        ("T0_MERGE", sample_n(t0, 25)),
        ("T2_AUTO_MERGE", sample_n(t2, 20)),
        ("T3_MATCH", sample_n(t3, 20)),
        ("NO_MATCH", sample_n(no_match, 15)),
        ("UNCERTAIN", sample_n(uncertain, 15)),
        ("RANDOM", sample_n(decs, 5)),
    ]
    seen: set[str] = set()
    packed: list[tuple[str, dict]] = []
    for label, rows in strata:
        for d in rows:
            did = d.get("decision_id")
            if did in seen:
                continue
            seen.add(did)
            packed.append((label, d))
    if len(packed) < 100:
        extras = [d for d in decs if d.get("decision_id") not in seen]
        rng_j.shuffle(extras)
        for d in extras:
            if len(packed) >= 100:
                break
            packed.append(("RANDOM_TOPUP", d))
            seen.add(d.get("decision_id"))
    packed = packed[:100]

    def profile_block(m: dict | None, label: str) -> list[str]:
        if not m:
            return [f"**{label}:** _(missing mention)_", ""]
        return [
            f"**{label}** (`{m.get('mention_id')}`)",
            f"- name: **{m.get('normalized_name')}** / raw: {m.get('raw_name')}",
            f"- court `{m.get('court')}` | ucid `{m.get('ucid')}` | year `{m.get('year')}` | role `{m.get('role')}`",
            f"- class `{m.get('office_class')}` | domain `{m.get('domain')}` | phone `{m.get('phone')}`",
            f"- source `{m.get('docket_source')}` / `{m.get('extraction_method')}`",
            f"- profile: {(m.get('profile') or '')[:320]}",
            "",
        ]

    got = Counter(label for label, _ in packed)
    pool_sizes = {
        "T0_MERGE": len(t0),
        "T2_AUTO_MERGE": len(t2),
        "T3_MATCH": len(t3),
        "NO_MATCH": len(no_match),
        "UNCERTAIN": len(uncertain),
        "RANDOM": len(decs),
    }
    md_audit = [
        "# Human audit packet — 100 stratified firm decisions",
        "",
        "Fill in one checkbox per decision. **Do not** rely on any auto-grade — none provided.",
        "",
        f"Run: `{run}`",
        "",
        "## Stratum counts (requested → packed)",
        "",
        "| Stratum | Requested | In packet | Pool size |",
        "|---------|----------:|----------:|----------:|",
    ]
    for label, req in [
        ("T0_MERGE", 25),
        ("T2_AUTO_MERGE", 20),
        ("T3_MATCH", 20),
        ("NO_MATCH", 15),
        ("UNCERTAIN", 15),
        ("RANDOM", 5),
        ("RANDOM_TOPUP", 0),
    ]:
        if got.get(label, 0) == 0 and req == 0:
            continue
        md_audit.append(
            f"| {label} | {req if label != 'RANDOM_TOPUP' else '—'} | {got.get(label, 0)} | "
            f"{pool_sizes.get(label, '—')} |"
        )
    md_audit += ["", f"Total blocks: **{len(packed)}** (seed=20260813)", "", "---", ""]
    index = []
    for i, (stratum, d) in enumerate(packed, 1):
        ma = ments.get(d.get("mention_id_a") or "") or {}
        mb = ments.get(d.get("mention_id_b") or "") or {}
        md_audit.append(f"## Decision {i} — `{d.get('decision_id')}` [{stratum}]")
        md_audit.append("")
        md_audit.extend(profile_block(ma, "Mention A"))
        md_audit.append(f"- address A: _{(ma.get('address') or '')[:200]}_")
        md_audit.append("")
        md_audit.extend(profile_block(mb, "Mention B"))
        md_audit.append(f"- address B: _{(mb.get('address') or '')[:200]}_")
        md_audit.append("")
        md_audit.append("**System**")
        md_audit.append(
            f"- decision: **{d.get('decision')}** | confidence: **{d.get('confidence')}** | "
            f"method: `{d.get('method')}`"
        )
        md_audit.append(f"- signals: `{d.get('signals')}`")
        md_audit.append(f"- rationale: {(d.get('rationale') or '')[:500]}")
        md_audit.append("")
        md_audit.append("[ ] correct  [ ] wrong  [ ] can't tell")
        md_audit.append("")
        md_audit.append("---")
        md_audit.append("")
        index.append(
            {
                "packet_index": i,
                "stratum": stratum,
                "decision_id": d.get("decision_id"),
                "decision": d.get("decision"),
                "confidence": d.get("confidence"),
                "method": d.get("method"),
                "mention_id_a": d.get("mention_id_a"),
                "mention_id_b": d.get("mention_id_b"),
                "signals": d.get("signals"),
            }
        )
    (out / "human_audit_packet.md").write_text("\n".join(md_audit), encoding="utf-8")
    (out / "human_audit_packet.json").write_text(
        json.dumps(
            {
                "n": len(packed),
                "seed": 20260813,
                "stratum_counts": dict(got),
                "pool_sizes": pool_sizes,
                "items": index,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    skip = {
        "domain_split_examples",
        "address_phone_split_examples",
        "multi_domain_examples",
        "office_class_on_entities",
    }
    print(json.dumps({k: report[k] for k in report if k not in skip}, indent=2))
    print("audit_rows", len(audit_rows), "judges_format_packet", len(packed))
    print("Wrote", out / "firms_verify.md")
    print("Wrote", out / "firms_human_audit_100.md")
    print("Wrote", out / "human_audit_packet.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
