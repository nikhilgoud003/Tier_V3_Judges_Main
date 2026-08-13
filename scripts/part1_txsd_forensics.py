#!/usr/bin/env python3
"""Part 1 forensics for txsd generalization recall gap. Read-only — no engine edits."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.config_loader import load_config
from engine.embeddings import compact_embed_text, embed_texts_ollama
from engine.fjc import load_fjc_index, link_mentions_to_fjc
from engine.mention_hygiene import classify_mention, is_common_first_name_only, is_low_information
from engine.name_compat import names_compatible, resolve_surname
from engine.name_validity import (
    DEFAULT_PROCEDURAL_STOPWORDS,
    DEFAULT_TRAILING_LEXEMES,
    classify_name_validity,
    preclean_header_junk,
    strip_trailing_lexemes,
    strip_trailing_procedural,
)
from engine.normalize import first_last_initials, normalize_name, surname, tokens
from engine.tiers import information_barrier, similarity, build_token_profile_for_run
from rapidfuzz import fuzz

RUN = ROOT / "data/runs/judges_generalization_test_txsd"
BATCH = ROOT / "data/json/txsd_generalization_batch"
OUT = RUN / "reports"
OUT.mkdir(parents=True, exist_ok=True)

HANKS_UCIDS = ["txsd;;3:16-cr-00015", "txsd;;3:18-cr-00027"]
SMITH_UCIDS = ["txsd;;4:17-cr-00516", "txsd;;3:17-cr-00012", "txsd;;3:17-cr-00026"]
HAN_UCIDS = ["txsd;;4:16-cr-00215", "txsd;;3:20-cr-00019"]

SPLIT_PAIRS = [
    ("janis jack", "janis graham jack", "ent_000071", "ent_000041"),
    ("george hanks", "george c hanks", "ent_000068", "ent_000000"),
    ("stephen smith", "stephen wm smith", "ent_000043", "ent_000053"),
    ("dena hanovice", "dena hanovice palermo", "ent_000050", "ent_000015"),
    ("hilda tagle", "hilda g tagle", "ent_000090", "ent_000022"),
]

PROPOSED_STRIP = {"appearances", "recused", "dispositive", "remanded", "deft"}


def load_ents():
    ents = []
    by_id = {}
    for line in open(RUN / "clusters/judges_entities.jsonl"):
        e = json.loads(line)
        ents.append(e)
        by_id[e["entity_id"]] = e
    return ents, by_id


def load_ments():
    ments = [json.loads(l) for l in open(RUN / "mentions/judges_mentions.jsonl")]
    return ments, {m["mention_id"]: m for m in ments}


def ucid_to_batch_file(ucid: str) -> Path | None:
    # txsd;;3:16-cr-00015 → txsd-3-16-cr-00015.json
    case = ucid.split(";;", 1)[-1].replace(":", "-")
    p = BATCH / f"txsd-{case}.json"
    return p if p.exists() else None


def docket_snippets(ucid: str, needles: list[str], limit: int = 8) -> list[dict]:
    fp = ucid_to_batch_file(ucid)
    if not fp:
        return [{"ucid": ucid, "error": f"missing file {fp}"}]
    case = json.load(open(fp, encoding="utf-8"))
    hits = []
    for i, entry in enumerate(case.get("docket") or []):
        text = entry.get("docket_text") or ""
        low = text.lower()
        if any(n.lower() in low for n in needles):
            hits.append(
                {
                    "ucid": ucid,
                    "docket_index": i,
                    "date": entry.get("date_filed") or entry.get("date"),
                    "snippet": text[:600],
                }
            )
            if len(hits) >= limit:
                break
    return hits


def block_keys(m: dict) -> list[str]:
    court = m.get("court") or ""
    sur = m.get("surname") or surname(m.get("normalized_name") or "")
    initials = first_last_initials(m.get("normalized_name") or "")
    year = m.get("year")
    keys = [
        f"court_surname::{court}|{sur}",
        f"court_initials::{court}|{initials}",
    ]
    if year is not None:
        keys.append(f"court_surname_year::{court}|{sur}|{year}")
    return keys


def main() -> int:
    cfg = load_config(ROOT / "configs/judges.yaml")
    ents, ent_by = load_ents()
    ments, ment_by = load_ments()
    cfg["_token_profile"] = build_token_profile_for_run(ments, cfg)

    honorifics = (cfg.get("normalization") or {}).get("strip_honorifics") or []
    strip_chars = (cfg.get("normalization") or {}).get("strip_chars") or ".,;:\"'()[]{}"

    # ------------------------------------------------------------------
    # 1. Docket snippets
    # ------------------------------------------------------------------
    snippets = {
        "hanks": {},
        "smith": {},
        "hanovice": {},
    }
    for u in HANKS_UCIDS:
        snippets["hanks"][u] = docket_snippets(u, ["hanks", "george c", "g. c. hanks", "g.c. hanks"])
    for u in SMITH_UCIDS:
        snippets["smith"][u] = docket_snippets(u, ["stephen", "smith", "wm smith", "s. smith"])
    for u in HAN_UCIDS:
        snippets["hanovice"][u] = docket_snippets(u, ["hanovice", "palermo", "dena"])

    # Mention inventory on those UCIDs
    def inv(ucids, name_sub):
        rows = []
        for m in ments:
            if m.get("ucid") not in ucids:
                continue
            nn = m.get("normalized_name") or ""
            if any(s in nn for s in name_sub):
                rows.append(
                    {
                        "mention_id": m["mention_id"],
                        "normalized_name": nn,
                        "ucid": m["ucid"],
                        "role": m.get("role"),
                        "docket_source": m.get("docket_source"),
                        "extraction_method": m.get("extraction_method"),
                        "office_name": m.get("office_name"),
                        "hygiene_scope": m.get("hygiene_scope"),
                        "fjc_nid": m.get("fjc_nid"),
                    }
                )
        return rows

    mention_inventory = {
        "hanks_ucids": inv(set(HANKS_UCIDS), ["hanks"]),
        "smith_ucids": inv(set(SMITH_UCIDS), ["smith", "stephen"]),
        "hanovice_ucids": inv(set(HAN_UCIDS), ["hanovice", "palermo", "dena"]),
    }

    # ------------------------------------------------------------------
    # 2. Ambiguous-band collapse for 5 pairs
    # ------------------------------------------------------------------
    # Embed representative profiles via Ollama (same compact_embed_text as cascade)
    pair_rows = []
    embed_texts = []
    embed_meta = []
    for a_name, b_name, eid_a, eid_b in SPLIT_PAIRS:
        ma = next((m for m in ments if m.get("normalized_name") == a_name), None)
        mb = next((m for m in ments if m.get("normalized_name") == b_name), None)
        if not ma or not mb:
            pair_rows.append({"pair": [a_name, b_name], "error": "mention missing"})
            continue
        ka, kb = set(block_keys(ma)), set(block_keys(mb))
        shared = sorted(ka & kb)
        rf_profile = similarity(ma, mb)
        rf_name = fuzz.token_set_ratio(a_name, b_name) / 100.0
        ok, reason = names_compatible(ma, mb, cfg=cfg)
        ba, ra = information_barrier(ma, cfg, set())
        bb, rb = information_barrier(mb, cfg, set())
        auto_min = 0.92
        amb_low, amb_high = 0.72, 0.92
        min_sim = 0.72
        row = {
            "pair": [a_name, b_name],
            "entities": [eid_a, eid_b],
            "n_mentions": [ent_by[eid_a]["n_mentions"], ent_by[eid_b]["n_mentions"]],
            "blocks_a": block_keys(ma),
            "blocks_b": block_keys(mb),
            "shared_blocks": shared,
            "same_block": bool(shared),
            "rapidfuzz_profile_sim": round(rf_profile, 4),
            "rapidfuzz_name_sim": round(rf_name, 4),
            "names_compatible": ok,
            "name_compat_reason": reason,
            "barrier_a": {"triggered": ba, "reasons": ra},
            "barrier_b": {"triggered": bb, "reasons": rb},
            "thresholds": {
                "min_similarity_candidate": min_sim,
                "ambiguous_band": [amb_low, amb_high],
                "auto_merge_min": auto_min,
            },
            "ucids_overlap": sorted(set(ent_by[eid_a].get("ucids") or []) & set(ent_by[eid_b].get("ucids") or [])),
        }
        pair_rows.append(row)
        embed_texts.append(compact_embed_text(ma))
        embed_texts.append(compact_embed_text(mb))
        embed_meta.append((len(pair_rows) - 1, a_name, b_name))

    print("Embedding 5 split pairs via nomic-embed-text...", flush=True)
    try:
        vecs = embed_texts_ollama(embed_texts, model="nomic-embed-text")
        import numpy as np

        for i, (pi, _, _) in enumerate(embed_meta):
            va = vecs[2 * i]
            vb = vecs[2 * i + 1]
            # cascade uses FAISS inner product on (typically L2-normalized) vectors
            na = va / (np.linalg.norm(va) + 1e-12)
            nb = vb / (np.linalg.norm(vb) + 1e-12)
            ip = float(np.dot(na, nb))
            pair_rows[pi]["embedding_ip_sim"] = round(ip, 4)
            sim = ip
            if not pair_rows[pi]["same_block"]:
                excl = "no_shared_tier1_block"
            elif sim < 0.72:
                excl = "below_min_similarity_0.72_not_a_candidate"
            elif 0.72 <= sim < 0.92:
                excl = "in_ambiguous_band_should_have_reached_tier3"
            elif sim >= 0.92:
                barrier = pair_rows[pi]["barrier_a"]["triggered"] or pair_rows[pi]["barrier_b"]["triggered"]
                if barrier:
                    excl = "sim>=0.92_but_barrier_blocks_auto_merge_should_go_ambiguous"
                else:
                    excl = "sim>=0.92_should_have_auto_merged_unless_large_cluster_or_name_gate"
            else:
                excl = "unknown"
            pair_rows[pi]["exclusion_diagnosis"] = excl
    except Exception as e:
        print(f"embed failed: {e}", flush=True)
        for r in pair_rows:
            r["embedding_ip_sim"] = None
            r["exclusion_diagnosis"] = "embed_failed_" + type(e).__name__

    # ------------------------------------------------------------------
    # 3. A4 × identfix mega-entities
    # ------------------------------------------------------------------
    mega_names = ["guillermo", "dorina"]
    mega_report = []
    for name in mega_names:
        e = next((x for x in ents if x.get("normalized_name") == name), None)
        ms = [m for m in ments if m.get("normalized_name") == name]
        if not e:
            mega_report.append({"name": name, "error": "entity missing"})
            continue
        hygiene = Counter(
            classify_mention(m) for m in ms
        )
        scopes = Counter(m.get("hygiene_scope") for m in ms)
        low_info = sum(1 for m in ms if is_low_information(m))
        common_fn = sum(1 for m in ms if is_common_first_name_only(m))
        office_eq_name = sum(1 for m in ms if (m.get("office_name") or "").lower() == name)
        ucids = set(m.get("ucid") for m in ms)
        # full-name anchors in same UCID
        attachable = 0
        attach_examples = []
        by_ucid_full = defaultdict(list)
        for m in ments:
            nn = m.get("normalized_name") or ""
            toks = tokens(nn)
            if m.get("ucid") in ucids and len(toks) >= 2 and name in toks:
                by_ucid_full[m["ucid"]].append(nn)
        for u in ucids:
            fulls = sorted(set(by_ucid_full.get(u) or []))
            if fulls:
                attachable += 1
                if len(attach_examples) < 12:
                    attach_examples.append({"ucid": u, "full_name_anchors": fulls})
        # how many mega mentions sit in UCIDs that have a full-name containing the token
        ments_with_anchor = sum(1 for m in ms if by_ucid_full.get(m.get("ucid")))
        mega_report.append(
            {
                "name": name,
                "entity_id": e["entity_id"],
                "n_mentions": e["n_mentions"],
                "n_ucids": len(ucids),
                "hygiene_classify": dict(hygiene),
                "hygiene_scope_on_mentions": dict(scopes),
                "is_low_information_all_single_token": low_info == len(ms),
                "in_COMMON_FIRST_NAMES": common_fn == len(ms),
                "office_name_equals_normalized": office_eq_name,
                "ucids_with_full_name_anchor_containing_token": attachable,
                "mega_mentions_whose_ucid_has_full_anchor": ments_with_anchor,
                "pct_mentions_with_same_ucid_full_anchor": round(100.0 * ments_with_anchor / max(len(ms), 1), 1),
                "anchor_examples": attach_examples,
                "tier0_note": (
                    "exact_normalized_name_same_ucid has NO min_name_tokens; "
                    "exact_normalized_name_same_court requires min_name_tokens=2 so should NOT "
                    "cross-UCID merge single tokens. exact_name_office_court also has no min_name_tokens "
                    "and office_name often equals the extracted name — likely the cross-UCID glue."
                ),
            }
        )

    # Confirm which Tier0 decisions glued guillermo across UCIDs
    glue_methods = Counter()
    sample_glue = []
    g_ids = {m["mention_id"] for m in ments if m.get("normalized_name") == "guillermo"}
    for line in open(RUN / "decisions/decisions.jsonl"):
        d = json.loads(line)
        if d.get("decision") not in {"MERGE_TIER0", "MERGE_TIER2", "MERGE_TIER3", "MERGE_UCID_ANCHOR"}:
            continue
        if d.get("mention_id_a") in g_ids or d.get("mention_id_b") in g_ids:
            glue_methods[d.get("method")] += 1
            if len(sample_glue) < 8 and d.get("method") not in {"tier0.exact_name_ucid"}:
                sample_glue.append(
                    {
                        "method": d.get("method"),
                        "a": d.get("mention_id_a"),
                        "b": d.get("mention_id_b"),
                        "evidence": d.get("evidence"),
                    }
                )
    mega_report.append({"guillermo_merge_methods": dict(glue_methods), "guillermo_non_ucid_glue_samples": sample_glue})

    # ------------------------------------------------------------------
    # 4. FJC join failure
    # ------------------------------------------------------------------
    fjc_path = ROOT / "data/judges_fjc.csv"
    if not fjc_path.exists():
        fjc_path = ROOT / "data/external/fjc_judges.csv"
    fjc_index = load_fjc_index(
        fjc_path,
        ROOT / "data/external/fjc_court_crosswalk.json",
        honorifics,
        strip_chars,
    )
    fjc_norm_hanks = [
        (nid, rec["normalized_name"], rec["presentable"], rec["courts"])
        for nid, rec in fjc_index["by_nid"].items()
        if "hanks" in rec["normalized_name"]
    ]
    # relink stats on this batch (mentions already have fjc_nid from cascade)
    linked = sum(1 for m in ments if m.get("fjc_nid"))
    unlinked = sum(1 for m in ments if not m.get("fjc_nid"))
    ents_with_nid = sum(1 for e in ents if e.get("fjc_nids"))
    hanks_ent = ent_by["ent_000000"]
    jvb = ent_by["ent_000102"]
    # why hanks variants miss
    hanks_variants = sorted({m.get("normalized_name") for m in ments if "hanks" in (m.get("normalized_name") or "")})
    fjc_lookup = {}
    for v in hanks_variants + ["george carol hanks", "george carol hanks jr", "jeffrey vincent brown", "jeffrey v brown"]:
        fjc_lookup[v] = {
            "name_court_txsd": fjc_index["name_court_to_nids"].get((v, "txsd")),
            "name_global": fjc_index["name_to_nids"].get(v),
        }

    fjc_report = {
        "batch_mentions_linked": linked,
        "batch_mentions_unlinked": unlinked,
        "batch_mentions_total": len(ments),
        "pct_mentions_linked": round(100.0 * linked / max(len(ments), 1), 2),
        "entities_with_any_fjc_nid": ents_with_nid,
        "entities_total": len(ents),
        "cascade_fjc_link_stats": json.load(open(OUT / "pilot_summary.json"))["summary"]["tier0"]["fjc_link"],
        "fjc_hanks_rows": [
            {"nid": nid, "normalized": n, "presentable": p, "courts": sorted(c)}
            for nid, n, p, c in fjc_norm_hanks
        ],
        "ent_000000_george_c_hanks": {
            "n_mentions": hanks_ent["n_mentions"],
            "fjc_nids": hanks_ent.get("fjc_nids"),
            "variants": hanks_ent.get("name_variants"),
        },
        "ent_000102_jeffrey_vincent_brown": {
            "n_mentions": jvb["n_mentions"],
            "fjc_nids": jvb.get("fjc_nids"),
            "variants": jvb.get("name_variants"),
        },
        "exact_name_lookup": fjc_lookup,
        "diagnosis": (
            "FJC linker is exact normalized_name match only (optionally +court). "
            "FJC stores George Carol Hanks Jr → 'george carol hanks jr' (jr kept; carol not initial). "
            "Docket forms are 'george c hanks' / 'george hanks' / 'g c hanks' — zero exact hits. "
            "Jeffrey Vincent Brown is an exact FJC string → linked. jeffrey v brown is not."
        ),
    }

    # ------------------------------------------------------------------
    # 5. Compound surnames
    # ------------------------------------------------------------------
    # Heuristic: entity has ≥2 variants where last tokens differ AND a shared
    # multi-token span suggests compound surname (X Y vs X Y Z, or A B vs A C
    # where B appears inside the longer name).
    compound_cands = []
    for e in ents:
        variants = [v for v in (e.get("name_variants") or []) if v]
        if len(variants) < 2 and e.get("normalized_name"):
            variants = list({e["normalized_name"], *variants})
        last_toks = {v.split()[-1] for v in variants if v.split()}
        if len(last_toks) <= 1:
            continue
        # longer contains shorter tokens
        vs = sorted(variants, key=len)
        compoundish = False
        pattern = None
        for i, a in enumerate(vs):
            ta = a.split()
            for b in vs[i + 1 :]:
                tb = b.split()
                if len(ta) >= 2 and len(tb) >= 3 and tb[: len(ta)] == ta:
                    compoundish = True
                    pattern = f"prefix_span:{a}⊂{b}"
                elif len(ta) >= 2 and set(ta) <= set(tb) and ta[-1] != tb[-1]:
                    compoundish = True
                    pattern = f"token_subset_diff_last:{a}|{b}"
        if compoundish or len(last_toks) > 1:
            compound_cands.append(
                {
                    "entity_id": e["entity_id"],
                    "canonical": e.get("canonical_name") or e.get("normalized_name"),
                    "variants": variants,
                    "last_tokens": sorted(last_toks),
                    "n_mentions": e.get("n_mentions"),
                    "pattern": pattern,
                    "currently_split_siblings": None,
                }
            )

    # Also count SPLIT entities that look like compound-surname fragments
    # (separate entities whose names would form a compound pair)
    split_compounds = []
    name_to_ent = defaultdict(list)
    for e in ents:
        name_to_ent[e.get("normalized_name")].append(e["entity_id"])
        for v in e.get("name_variants") or []:
            name_to_ent[v].append(e["entity_id"])
    seen_pairs = set()
    for e in ents:
        nn = e.get("normalized_name") or ""
        toks = nn.split()
        if len(toks) < 2:
            continue
        # look for longer name elsewhere: nn + extra token
        for e2 in ents:
            if e2["entity_id"] == e["entity_id"]:
                continue
            n2 = e2.get("normalized_name") or ""
            t2 = n2.split()
            if len(t2) == len(toks) + 1 and t2[: len(toks)] == toks:
                key = tuple(sorted([e["entity_id"], e2["entity_id"]]))
                if key in seen_pairs:
                    continue
                seen_pairs.add(key)
                split_compounds.append(
                    {
                        "shorter": {"id": e["entity_id"], "name": nn, "n": e["n_mentions"]},
                        "longer": {"id": e2["entity_id"], "name": n2, "n": e2["n_mentions"]},
                        "ucid_overlap": sorted(set(e.get("ucids") or []) & set(e2.get("ucids") or [])),
                    }
                )

    compound_report = {
        "entities_with_multi_last_token_variants": len(compound_cands),
        "examples_in_one_entity": compound_cands[:15],
        "split_prefix_span_entity_pairs": split_compounds,
        "n_split_prefix_span_pairs": len(split_compounds),
        "note": (
            "Last-token surname blocking puts 'dena hanovice' in txsd|hanovice and "
            "'dena hanovice palermo' in txsd|palermo — no shared Tier1 block, so Tier2 "
            "never sees the pair. Config-level fix: surname key = last 1–2 tokens against "
            "a compound-surname list (or always emit both last-1 and last-2 keys)."
        ),
    }

    # ------------------------------------------------------------------
    # 6. Stripper dry-run on quarantine (no engine change)
    # ------------------------------------------------------------------
    quar = [json.loads(l) for l in open(RUN / "mentions/quarantine_name_validity.jsonl")]
    extra_lex = set(DEFAULT_TRAILING_LEXEMES) | PROPOSED_STRIP

    def reason_key(q):
        r = q.get("quarantine_reason")
        if isinstance(r, list):
            return "+".join(map(str, r))
        if r:
            return str(r)
        rs = q.get("name_validity_reasons") or []
        return "+".join(rs) if rs else "unknown"

    honorifics = (cfg.get("normalization") or {}).get("strip_honorifics") or []
    strip_chars = (cfg.get("normalization") or {}).get("strip_chars") or ".,;:\"()[]{}"
    stopwords = set(DEFAULT_PROCEDURAL_STOPWORDS)
    fjc_surnames = set()
    for rec in fjc_index["by_nid"].values():
        toks = rec["normalized_name"].split()
        if toks:
            fjc_surnames.add(toks[-1])

    def would_rescue(q) -> dict:
        raw = q.get("raw_name") or ""
        sim_raw = raw
        sim_raw = re.sub(r"(?i)\s+deft\s+remanded\b.*$", "", sim_raw)
        for w in ("Appearances", "recused", "Dispositive", "appearances", "Recused", "dispositive"):
            sim_raw = re.sub(rf"(?i)\s+{re.escape(w)}\b.*$", "", sim_raw)
        sim_raw = sim_raw.strip(" .,;:")
        pre = preclean_header_junk(sim_raw)
        cleaned = normalize_name(pre, honorifics=honorifics, strip_chars=strip_chars)
        cleaned = strip_trailing_procedural(cleaned, stopwords)
        cleaned = strip_trailing_lexemes(cleaned, extra=PROPOSED_STRIP)
        ok, reasons = classify_name_validity(
            cleaned,
            stopwords=stopwords,
            fjc_surnames=fjc_surnames,
            min_name_tokens=2,
        )
        return {
            "raw": raw,
            "stripped_raw": sim_raw,
            "cleaned_normalized": cleaned,
            "original_reason": reason_key(q),
            "after_valid": ok,
            "after_reasons": reasons,
            "ucid": q.get("ucid"),
        }

    # Focus on the possible_overreject-ish class from gen test: llm invalid + person-like
    llm_invalid = [q for q in quar if "llm_name_validation_invalid" in reason_key(q)]
    dry = [would_rescue(q) for q in quar]
    rescued = [d for d in dry if d["after_valid"] and d["stripped_raw"].lower() != (d["raw"] or "").lower()]
    rescued_llm = [d for d in dry if d["after_valid"] and "llm_name_validation_invalid" in d["original_reason"]]
    still_bad = [d for d in dry if not d["after_valid"]]

    # specifically the named pollution class
    target_examples = []
    for q in quar:
        raw = q.get("raw_name") or ""
        if re.search(r"(?i)(appearances|recused|dispositive|deft remanded)\b", raw):
            target_examples.append(would_rescue(q))

    stripper_report = {
        "quarantine_n": len(quar),
        "llm_invalid_n": len(llm_invalid),
        "proposed_trailing_additions": sorted(PROPOSED_STRIP) + ["deft remanded (bigram)"],
        "would_become_valid_after_strip": len(rescued),
        "of_which_were_llm_invalid": len([d for d in rescued if "llm_name_validation_invalid" in d["original_reason"]]),
        "target_class_n": len(target_examples),
        "target_class_rescued": sum(1 for d in target_examples if d["after_valid"]),
        "target_class_still_invalid": sum(1 for d in target_examples if not d["after_valid"]),
        "target_rescued_examples": [d for d in target_examples if d["after_valid"]][:20],
        "target_still_invalid_examples": [d for d in target_examples if not d["after_valid"]][:12],
        "note": (
            "Dry-run only. Appearances/recused/Dispositive/Deft remanded are NOT in "
            "DEFAULT_TRAILING_LEXEMES today, so NER keeps them, then legal_document / LLM "
            "quarantines the whole span. Adding them to the deterministic stripper would "
            "rescue full names (Stephen Smith, Rolando Olvera, Nelva Gonzales Ramos, …) "
            "before quarantine. No engine change applied in this script."
        ),
    }

    artifact = {
        "run_dir": str(RUN),
        "docket_snippets": snippets,
        "mention_inventory": mention_inventory,
        "ambiguous_band_pairs": pair_rows,
        "mega_entities_a4": mega_report,
        "fjc": fjc_report,
        "compound_surnames": compound_report,
        "stripper_dry_run": stripper_report,
        "tier2_marginal_recall": json.loads((OUT / "tier2_marginal_recall.json").read_text()),
    }
    (OUT / "part1_forensics.json").write_text(json.dumps(artifact, indent=2, default=str))
    print("wrote", OUT / "part1_forensics.json")
    print("pairs:", json.dumps([{k: r.get(k) for k in ('pair','same_block','embedding_ip_sim','rapidfuzz_profile_sim','exclusion_diagnosis')} for r in pair_rows], indent=2))
    print("mega:", json.dumps([{k: m.get(k) for k in ('name','n_mentions','n_ucids','office_name_equals_normalized','mega_mentions_whose_ucid_has_full_anchor') if isinstance(m, dict)} for m in mega_report if isinstance(m, dict) and 'name' in m], indent=2))
    print("fjc linked/unlinked", linked, unlinked)
    print("compound split pairs", len(split_compounds))
    print("stripper target rescued", stripper_report["target_class_rescued"], "/", stripper_report["target_class_n"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
