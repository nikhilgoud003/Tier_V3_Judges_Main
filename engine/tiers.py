"""Tier 0–3 early-exit cascade (type-agnostic, config-driven)."""

from __future__ import annotations

import hashlib
import json
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from rapidfuzz import fuzz
import numpy as np

from .config_loader import ollama_endpoint, resolve_path
from .fjc import link_mentions_to_fjc, load_fjc_index
from .mention_hygiene import apply_hygiene, pair_allowed
from .ucid_anchor import mark_anchor_outcomes, resolve_short_mentions
from .name_compat import name_gate_decision_row, names_compatible
from .normalize import first_last_initials, initial_token_ratio, surname_block_keys, tokens
from .preflight import CascadeFailedError, PreflightError, check_tier3_error_rate, preflight_ollama
from .provenance import DecisionJournal, append_jsonl


def prompt_sha256(text: str) -> str:
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


def uf_component_size(uf: "UnionFind", x: str) -> int:
    root = uf.find(x)
    return sum(1 for y in uf.parent if uf.find(y) == root)


def large_cluster_merge_blocked(uf: "UnionFind", a: str, b: str, cfg: dict) -> bool:
    """A5: block Tier2 auto-merge when both components exceed size threshold."""
    cl = cfg.get("clustering") or {}
    if not cl.get("verify_merges", True):
        return False
    thr = int(cl.get("large_cluster_verify_min_size", 5))
    return uf_component_size(uf, a) >= thr and uf_component_size(uf, b) >= thr


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _pair_key(a: str, b: str) -> tuple[str, str]:
    return (a, b) if a <= b else (b, a)


def _cache_key(a: dict, b: dict) -> str:
    na, nb = sorted([a["normalized_name"], b["normalized_name"]])
    court = a.get("court") or b.get("court") or ""
    role = "|".join(sorted({a.get("role") or "", b.get("role") or ""}))
    return f"{court}|{na}|{nb}|{role}"


class UnionFind:
    def __init__(self) -> None:
        self.parent: dict[str, str] = {}
        self.rank: dict[str, int] = {}

    def add(self, x: str) -> None:
        if x not in self.parent:
            self.parent[x] = x
            self.rank[x] = 0

    def find(self, x: str) -> str:
        self.add(x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        if self.rank[ra] < self.rank[rb]:
            self.parent[ra] = rb
        elif self.rank[ra] > self.rank[rb]:
            self.parent[rb] = ra
        else:
            self.parent[rb] = ra
            self.rank[ra] += 1

    def components(self) -> dict[str, list[str]]:
        out: dict[str, list[str]] = defaultdict(list)
        for x in self.parent:
            out[self.find(x)].append(x)
        return dict(out)


def build_token_profile_for_run(mentions: list[dict], cfg: dict) -> dict:
    """Corpus token profile for the name_gate surname resolver (see name_compat)."""
    from engine.name_compat import build_token_profile
    from engine.name_validity import load_fjc_name_sets

    fjc_surnames: set[str] = set()
    fjc_rule = next(
        (r for r in ((cfg.get("tier0") or {}).get("rules") or []) if r.get("id") == "fjc_nid_join"),
        None,
    )
    if fjc_rule:
        ext = fjc_rule.get("external") or {}
        fjc_path = resolve_path(cfg, ext.get("path", "data/judges_fjc.csv"))
        if fjc_path.exists():
            honorifics = (cfg.get("normalization") or {}).get("strip_honorifics") or []
            strip_chars = (cfg.get("normalization") or {}).get("strip_chars") or ""
            fjc_surnames, _ = load_fjc_name_sets(fjc_path, honorifics, strip_chars)

    min_occ = int((cfg.get("name_compat") or {}).get("noise_token_min_occurrences", 2))
    return build_token_profile(mentions, fjc_surnames, min_occurrences=min_occ)


def load_common_surnames(path: Path) -> set[str]:
    if not path.exists():
        return set()
    names = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip().lower()
        if line and not line.startswith("#"):
            names.add(line)
    return names


def information_barrier(mention: dict, cfg: dict, common_surnames: set[str]) -> tuple[bool, list[str]]:
    barriers = cfg.get("information_content_barrier") or {}
    if not barriers.get("enabled", True):
        return False, []
    reasons = []
    norm = mention.get("normalized_name") or ""
    toks = tokens(norm)
    if len(toks) == 1:
        reasons.append("single_token_name")
    if initial_token_ratio(norm) >= 0.5 and len(toks) >= 2:
        reasons.append("initial_heavy")
    sur = mention.get("surname") or ""
    if sur and sur in common_surnames:
        reasons.append("very_common_surname")
    return bool(reasons), reasons


def _compound_surnames_from_cfg(cfg: dict) -> list[str]:
    t1 = cfg.get("tier1") or {}
    nc = cfg.get("name_compat") or {}
    out: list[str] = []
    for src in (t1.get("compound_surnames"), nc.get("compound_surnames")):
        if src:
            out.extend(str(x) for x in src if x)
    return out


def build_profile_blocks(mentions: list[dict], cfg: dict) -> dict[str, list[str]]:
    """mention_id -> list of block keys."""
    strategies = (cfg.get("tier1") or {}).get("strategies") or []
    residual = (cfg.get("tier1") or {}).get("residual_bucket", "_UNBLOCKED_")
    compounds = _compound_surnames_from_cfg(cfg)
    out: dict[str, list[str]] = {}
    for m in mentions:
        keys: list[str] = []
        seen_keys: set[str] = set()
        surnames = surname_block_keys(m.get("normalized_name") or "", compound_surnames=compounds)
        if not surnames and (m.get("surname") or ""):
            surnames = [str(m["surname"]).lower()]
        initials = first_last_initials(m.get("normalized_name") or "")
        court = m.get("court") or ""
        year = m.get("year")
        for s in strategies:
            if s.get("optional") and m.get("year") is None:
                continue
            tmpl = s.get("key_template", "")
            sur_iter = surnames if "{surname}" in tmpl else [m.get("surname") or ""]
            if not sur_iter:
                sur_iter = [""]
            for sur in sur_iter:
                try:
                    key = tmpl.format(court=court, surname=sur, initials=initials, year=year)
                except Exception:
                    continue
                if not key or key.endswith("|") or "||" in key:
                    continue
                full = f"{s['id']}::{key}"
                if full not in seen_keys:
                    seen_keys.add(full)
                    keys.append(full)
        if not keys:
            keys = [residual]
        out[m["mention_id"]] = keys
    return out


def invert_blocks(mention_blocks: dict[str, list[str]]) -> dict[str, list[str]]:
    blocks: dict[str, list[str]] = defaultdict(list)
    for mid, keys in mention_blocks.items():
        for k in keys:
            blocks[k].append(mid)
    return dict(blocks)


def same_block(a_id: str, b_id: str, mention_blocks: dict[str, list[str]]) -> bool:
    return bool(set(mention_blocks.get(a_id, [])) & set(mention_blocks.get(b_id, [])))


def transfer_conflict(a: dict, b: dict) -> bool:
    an, bn = a.get("normalized_name"), b.get("normalized_name")
    if not an or not bn:
        return False
    return bn in (a.get("transfer_partners") or []) or an in (b.get("transfer_partners") or [])


def tier0_merge_groups(mentions: list[dict], cfg: dict, journal: DecisionJournal, uf: UnionFind) -> dict:
    """Apply deterministic strong keys. Returns stats."""
    rules = (cfg.get("tier0") or {}).get("rules") or []
    by_id = {m["mention_id"]: m for m in mentions}
    for m in mentions:
        uf.add(m["mention_id"])

    stats = {"rules_fired": defaultdict(int), "merges": 0, "fjc_skipped": False}

    # Index helpers
    from engine.normalize import generational_core_name as _core_name

    def _field_value(field: str, m: dict, rule: dict) -> str | int | None:
        v = m.get(field)
        if v is None or v == "":
            return None
        if field == "normalized_name" and rule.get("suffix_equiv_generational"):
            v = _core_name(str(v))
            if not v:
                return None
        return v

    def group_key(fields: list[str], m: dict, rule: dict) -> tuple | None:
        vals = []
        for f in fields:
            v = _field_value(f, m, rule)
            if v is None or v == "":
                return None
            vals.append(v)
        return tuple(vals)

    for rule in rules:
        rid = rule["id"]
        if rule.get("type") == "external_id_join":
            # Merge all mentions that already share the same linked FJC NID.
            # Linking happens in run_cascade before Tier0.
            ext = rule.get("external") or {}
            path = resolve_path(cfg, ext.get("path", ""))
            if not path.exists():
                stats["fjc_skipped"] = True
                continue
            buckets: dict[str, list[str]] = defaultdict(list)
            for m in mentions:
                nid = m.get("fjc_nid")
                if nid:
                    buckets[str(nid)].append(m["mention_id"])
            for nid, ids in buckets.items():
                if len(ids) < 2:
                    continue
                ids = sorted(ids)
                root = ids[0]
                for other in ids[1:]:
                    if uf.find(root) == uf.find(other):
                        continue
                    if transfer_conflict(by_id[root], by_id[other]):
                        journal.log(
                            {
                                "decision_id": f"dec_{journal.n:08d}",
                                "mention_id_a": root,
                                "mention_id_b": other,
                                "entity_type": cfg.get("entity_type"),
                                "decision": "NO_MATCH",
                                "confidence": 100,
                                "method": f"tier0.transfer_block:{rid}",
                                "rationale": "Transfer clue conflict blocks FJC NID merge",
                                "signals": ["transfer_conflict", "fjc_nid_conflict"],
                                "evidence": {"rule": rid, "fjc_nid": nid},
                                "timestamp": _now(),
                                "config_version": cfg.get("version"),
                            }
                        )
                        continue
                    # Distinct FJC NIDs should never reach this bucket; same NID → merge
                    uf.union(root, other)
                    stats["merges"] += 1
                    stats["rules_fired"][rid] += 1
                    journal.log(
                        {
                            "decision_id": f"dec_{journal.n:08d}",
                            "mention_id_a": root,
                            "mention_id_b": other,
                            "entity_type": cfg.get("entity_type"),
                            "decision": "MERGE_TIER0",
                            "confidence": int(rule.get("confidence", 100)),
                            "method": rule.get("method") or f"tier0.{rid}",
                            "rationale": f"Same FJC NID {nid}",
                            "signals": ["fjc_nid_match"],
                            "evidence": {"rule": rid, "fjc_nid": nid},
                            "timestamp": _now(),
                            "config_version": cfg.get("version"),
                        }
                    )
            continue

        if rule.get("type") != "conjunction":
            continue

        fields = rule.get("fields") or []
        require_non_null = set(rule.get("require_non_null") or [])
        min_tokens = rule.get("min_name_tokens")
        buckets: dict[tuple, list[str]] = defaultdict(list)

        for m in mentions:
            if any(not m.get(f) for f in require_non_null):
                continue
            name_for_tokens = m.get("normalized_name") or ""
            if rule.get("suffix_equiv_generational"):
                name_for_tokens = _core_name(name_for_tokens)
            if min_tokens is not None and len(tokens(name_for_tokens)) < min_tokens:
                continue
            # Optional match.require filters (generic; used by firms biglaw_subclass)
            reqs = (rule.get("match") or {}).get("require") or []
            skip = False
            for req in reqs:
                if isinstance(req, str) and req.startswith("office_class_equals_"):
                    want = req[len("office_class_equals_") :]
                    if (m.get("office_class") or "") != want:
                        skip = True
                        break
                elif req == "mention_linked_nid_equal":
                    continue  # handled by external_id_join
            if skip:
                continue
            key = group_key(fields, m, rule)
            if key is None:
                continue
            buckets[key].append(m["mention_id"])

        # Merge after the full bucket index is built (was incorrectly nested inside
        # the mention loop — O(n²) duplicate journal rows; same UF outcome).
        for key, ids in buckets.items():
            if len(ids) < 2:
                continue
            ids = sorted(ids)
            root = ids[0]
            for other in ids[1:]:
                if uf.find(root) == uf.find(other):
                    continue
                na, nb = by_id[root], by_id[other]
                if (
                    na.get("fjc_nid")
                    and nb.get("fjc_nid")
                    and str(na["fjc_nid"]) != str(nb["fjc_nid"])
                ):
                    journal.log(
                        {
                            "decision_id": f"dec_{journal.n:08d}",
                            "mention_id_a": root,
                            "mention_id_b": other,
                            "entity_type": cfg.get("entity_type"),
                            "decision": "NO_MATCH",
                            "confidence": 100,
                            "method": f"tier0.fjc_nid_conflict:{rid}",
                            "rationale": "Distinct FJC NIDs block name-key merge",
                            "signals": ["fjc_nid_conflict"],
                            "evidence": {
                                "rule": rid,
                                "fjc_nid_a": na.get("fjc_nid"),
                                "fjc_nid_b": nb.get("fjc_nid"),
                            },
                            "timestamp": _now(),
                            "config_version": cfg.get("version"),
                        }
                    )
                    continue
                if transfer_conflict(na, nb):
                    journal.log(
                        {
                            "decision_id": f"dec_{journal.n:08d}",
                            "mention_id_a": root,
                            "mention_id_b": other,
                            "entity_type": cfg.get("entity_type"),
                            "decision": "NO_MATCH",
                            "confidence": 100,
                            "method": f"tier0.transfer_block:{rid}",
                            "rationale": "Transfer clue conflict blocks Tier0 merge",
                            "signals": ["transfer_conflict"],
                            "evidence": {"rule": rid, "key": list(key)},
                            "timestamp": _now(),
                            "config_version": cfg.get("version"),
                        }
                    )
                    continue
                # A4 / pair_allowed is Tier2+Tier3 only — never block Tier0 exact keys
                uf.union(root, other)
                stats["merges"] += 1
                stats["rules_fired"][rid] += 1
                journal.log(
                    {
                        "decision_id": f"dec_{journal.n:08d}",
                        "mention_id_a": root,
                        "mention_id_b": other,
                        "entity_type": cfg.get("entity_type"),
                        "decision": "MERGE_TIER0",
                        "confidence": int(rule.get("confidence", 100)),
                        "method": rule.get("method") or f"tier0.{rid}",
                        "rationale": f"Deterministic strong-key merge via {rid}",
                        "signals": ["exact_name"],
                        "evidence": {"rule": rid, "key": [str(x) for x in key]},
                        "timestamp": _now(),
                        "config_version": cfg.get("version"),
                    }
                )

    stats["rules_fired"] = dict(stats["rules_fired"])
    _tier0_ucid_prefix_span_merges(mentions, by_id, uf, cfg, journal, stats)
    _tier0_ucid_truncated_span_merges(mentions, by_id, uf, cfg, journal, stats)
    return stats


def _truncated_span_name(name: str | None, *, protected: frozenset[str], noise: frozenset[str]) -> bool:
    from engine.name_compat import resolve_surname

    toks = tokens(name or "")
    if len(toks) != 2:
        return False
    rs = resolve_surname(name, protected=protected, noise=noise)
    return toks[-1] == rs and toks[0] in protected


def _tier0_ucid_truncated_span_merges(
    mentions: list[dict],
    by_id: dict[str, dict],
    uf: UnionFind,
    cfg: dict,
    journal: DecisionJournal,
    stats: dict,
) -> None:
    """Same UCID: surname-led 2-token span tokens appear inside a longer compatible name."""
    from engine.name_compat import _gate_profile, _primary_given_token, resolve_surname

    protected, noise = _gate_profile(cfg)
    by_ucid: dict[str, list[dict]] = defaultdict(list)
    for m in mentions:
        u = m.get("ucid")
        if u:
            by_ucid[str(u)].append(m)

    for ucid, ms in by_ucid.items():
        if len(ms) < 2:
            continue
        for i, ma in enumerate(ms):
            for mb in ms[i + 1 :]:
                a_id, b_id = ma["mention_id"], mb["mention_id"]
                if uf.find(a_id) == uf.find(b_id):
                    continue
                na, nb = ma.get("normalized_name") or "", mb.get("normalized_name") or ""
                ta, tb = set(tokens(na)), set(tokens(nb))
                pair = None
                if _truncated_span_name(na, protected=protected, noise=noise) and ta and ta.issubset(tb) and na != nb:
                    pair = (a_id, b_id)
                elif _truncated_span_name(nb, protected=protected, noise=noise) and tb and tb.issubset(ta) and na != nb:
                    pair = (b_id, a_id)
                if not pair:
                    continue
                root, other = pair
                shorter_name = by_id[root].get("normalized_name")
                longer_name = by_id[other].get("normalized_name")
                ga = _primary_given_token(shorter_name, protected=protected, noise=noise)
                gb = _primary_given_token(longer_name, protected=protected, noise=noise)
                if ga is not None or gb is None:
                    continue
                ok_name, _ = names_compatible(by_id[root], by_id[other], cfg=cfg)
                if not ok_name or transfer_conflict(by_id[root], by_id[other]):
                    continue
                uf.union(root, other)
                stats["merges"] += 1
                stats["rules_fired"]["ucid_truncated_span"] = stats["rules_fired"].get("ucid_truncated_span", 0) + 1
                journal.log(
                    {
                        "decision_id": f"dec_{journal.n:08d}",
                        "mention_id_a": root,
                        "mention_id_b": other,
                        "entity_type": cfg.get("entity_type"),
                        "decision": "MERGE_TIER0",
                        "confidence": 100,
                        "method": "tier0.ucid_truncated_span",
                        "rationale": "Same UCID; surname-led truncated span tokens appear in longer name",
                        "signals": ["truncated_span", "same_ucid"],
                        "evidence": {"ucid": ucid, "shorter": shorter_name, "longer": longer_name},
                        "timestamp": _now(),
                        "config_version": cfg.get("version"),
                    }
                )


def _tier0_ucid_prefix_span_merges(
    mentions: list[dict],
    by_id: dict[str, dict],
    uf: UnionFind,
    cfg: dict,
    journal: DecisionJournal,
    stats: dict,
) -> None:
    """Same UCID: 2-token name is a prefix of a 3-token name (e.g. marina garcia → marina garcia marmolejo)."""
    from engine.common_first_names import COMMON_FIRST_NAMES

    min_given_len = int(((cfg.get("tier0") or {}).get("ucid_prefix_span") or {}).get("min_given_len", 5))
    by_ucid: dict[str, list[dict]] = defaultdict(list)
    for m in mentions:
        u = m.get("ucid")
        if u:
            by_ucid[str(u)].append(m)

    for ucid, ms in by_ucid.items():
        if len(ms) < 2:
            continue
        for i, ma in enumerate(ms):
            for mb in ms[i + 1 :]:
                a_id, b_id = ma["mention_id"], mb["mention_id"]
                if uf.find(a_id) == uf.find(b_id):
                    continue
                na, nb = ma.get("normalized_name") or "", mb.get("normalized_name") or ""
                ta, tb = tokens(na), tokens(nb)
                pair = None
                if len(ta) == 2 and len(tb) == 3 and tb[:2] == ta and ta[0] not in COMMON_FIRST_NAMES:
                    if len(ta[0]) >= min_given_len:
                        pair = (a_id, b_id)
                elif len(tb) == 2 and len(ta) == 3 and ta[:2] == tb and tb[0] not in COMMON_FIRST_NAMES:
                    if len(tb[0]) >= min_given_len:
                        pair = (b_id, a_id)
                if not pair:
                    continue
                root, other = pair
                ok_name, _ = names_compatible(by_id[root], by_id[other], cfg=cfg)
                if not ok_name or transfer_conflict(by_id[root], by_id[other]):
                    continue
                uf.union(root, other)
                stats["merges"] += 1
                stats["rules_fired"]["ucid_prefix_span"] = stats["rules_fired"].get("ucid_prefix_span", 0) + 1
                journal.log(
                    {
                        "decision_id": f"dec_{journal.n:08d}",
                        "mention_id_a": root,
                        "mention_id_b": other,
                        "entity_type": cfg.get("entity_type"),
                        "decision": "MERGE_TIER0",
                        "confidence": 100,
                        "method": "tier0.ucid_prefix_span",
                        "rationale": "Same UCID; 2-token name is token prefix of 3-token name",
                        "signals": ["name_prefix", "same_ucid"],
                        "evidence": {"ucid": ucid, "shorter": by_id[root].get("normalized_name"), "longer": by_id[other].get("normalized_name")},
                        "timestamp": _now(),
                        "config_version": cfg.get("version"),
                    }
                )


def similarity(a: dict, b: dict) -> float:
    """Fallback profile similarity in [0,1] via rapidfuzz."""
    pa = a.get("profile") or a.get("normalized_name") or ""
    pb = b.get("profile") or b.get("normalized_name") or ""
    if not pa or not pb:
        return 0.0
    return fuzz.token_set_ratio(pa, pb) / 100.0


def build_ollama_faiss_pack(mentions: list[dict], cfg: dict) -> dict | None:
    """Embed mention profiles with Ollama nomic-embed-text and build FAISS IP index.

    Deduplicates identical compact embed texts to cut Ollama calls.
    """
    t2 = cfg.get("tier2") or {}
    model = t2.get("ollama_embed_model") or "nomic-embed-text"
    endpoint = ollama_endpoint(cfg)
    try:
        from .embeddings import (
            build_faiss_ip_index,
            compact_embed_text,
            embed_texts_ollama,
            save_embedding_pack,
        )
    except Exception as e:
        print(f"embeddings module unavailable: {e}")
        return None

    ids = [m["mention_id"] for m in mentions]
    texts = [compact_embed_text(m) for m in mentions]
    emb_dir = resolve_path(cfg, cfg["io"]["embeddings_dir"])

    # Reuse on-disk pack when mention ids match (resume / re-run without re-embed).
    try:
        from .embeddings import load_embedding_pack

        loaded = load_embedding_pack(emb_dir)
    except Exception:
        loaded = None
    if loaded is not None:
        vectors, loaded_ids, meta = loaded
        if loaded_ids == ids and int((meta or {}).get("n") or 0) in {0, len(ids)}:
            print(f"Reusing embeddings pack: n={len(ids)} dim={vectors.shape[1]} from {emb_dir}", flush=True)
            try:
                index = build_faiss_ip_index(vectors)
                id_to_row = {mid: i for i, mid in enumerate(ids)}
                return {
                    "vectors": vectors,
                    "index": index,
                    "ids": ids,
                    "id_to_row": id_to_row,
                    "backend": "ollama+faiss",
                    "model": model,
                    "reused": True,
                }
            except Exception as e:
                print(f"Reused FAISS build failed ({e}); re-embedding...", flush=True)

    # Dedup texts
    uniq_texts: list[str] = []
    text_to_urow: dict[str, int] = {}
    for t in texts:
        if t not in text_to_urow:
            text_to_urow[t] = len(uniq_texts)
            uniq_texts.append(t)

    print(f"Embedding {len(uniq_texts)} unique profiles ({len(texts)} mentions) via Ollama/{model} ...")
    try:
        uniq_vectors = embed_texts_ollama(uniq_texts, model=model, endpoint=endpoint)
        vectors = np.vstack([uniq_vectors[text_to_urow[t]] for t in texts]).astype(np.float32)
        index = build_faiss_ip_index(vectors)
    except Exception as e:
        print(f"Ollama/FAISS embed failed: {e}")
        return None

    save_embedding_pack(
        emb_dir,
        vectors,
        ids,
        {
            "model": model,
            "backend": "ollama+faiss",
            "n": len(ids),
            "n_unique": len(uniq_texts),
            "dim": int(vectors.shape[1]),
        },
    )
    id_to_row = {mid: i for i, mid in enumerate(ids)}
    return {"index": index, "vectors": vectors, "ids": ids, "id_to_row": id_to_row, "backend": "ollama+faiss"}



def tier2_candidates(
    mentions: list[dict],
    mention_blocks: dict[str, list[str]],
    blocks: dict[str, list[str]],
    uf: UnionFind,
    cfg: dict,
    embed_pack=None,
) -> list[tuple[str, str, float]]:
    """Return unresolved same-block candidate pairs with similarity."""
    t2 = cfg.get("tier2") or {}
    min_sim = float(t2.get("search", {}).get("min_similarity", 0.72))
    top_k = int(t2.get("search", {}).get("top_k", 25))
    by_id = {m["mention_id"]: m for m in mentions}
    seen = set()
    pairs = []

    use_faiss = embed_pack is not None and embed_pack.get("index") is not None
    exhaustive_cap = int(t2.get("search", {}).get("exhaustive_uniq_cap", 80))
    if use_faiss:
        import numpy as np

        vectors = embed_pack["vectors"]
        id_to_row = embed_pack["id_to_row"]
        index = embed_pack["index"]

        for block_key, mids in blocks.items():
            uniq = []
            roots_seen = set()
            for mid in mids:
                r = uf.find(mid)
                if r not in roots_seen:
                    roots_seen.add(r)
                    uniq.append(mid)
            if len(uniq) < 2:
                continue
            root_to_rep = {uf.find(m): m for m in uniq}

            # Small blocks: pairwise IP among UF reps (no global top_k miss).
            if 2 <= len(uniq) <= exhaustive_cap:
                for i in range(len(uniq)):
                    for j in range(i + 1, len(uniq)):
                        a, b = uniq[i], uniq[j]
                        if a not in id_to_row or b not in id_to_row:
                            continue
                        if uf.find(a) == uf.find(b):
                            continue
                        if not pair_allowed(by_id[a], by_id[b]):
                            continue
                        pk = _pair_key(a, b)
                        if pk in seen:
                            continue
                        sim = float(np.dot(vectors[id_to_row[a]], vectors[id_to_row[b]]))
                        if sim < min_sim:
                            continue
                        seen.add(pk)
                        pairs.append((a, b, sim))

            # query each against FAISS; accept neighbor if its UF root is in this block
            rows = [id_to_row[m] for m in uniq if m in id_to_row]
            if len(rows) < 2:
                continue
            q = np.ascontiguousarray(vectors[rows], dtype=np.float32)
            k = min(top_k + 1, len(embed_pack["ids"]))
            sims, idxs = index.search(q, k)
            for qi, mid_a in enumerate(uniq):
                if mid_a not in id_to_row:
                    continue
                for sim, jj in zip(sims[qi], idxs[qi]):
                    if jj < 0:
                        continue
                    mid_b = embed_pack["ids"][int(jj)]
                    if mid_b == mid_a:
                        continue
                    root_b = uf.find(mid_b)
                    if root_b not in root_to_rep:
                        continue
                    mid_b_rep = root_to_rep[root_b]
                    if mid_b_rep == mid_a or uf.find(mid_a) == root_b:
                        continue
                    if float(sim) < min_sim:
                        continue
                    if not pair_allowed(by_id[mid_a], by_id[mid_b_rep]):
                        continue
                    pk = _pair_key(mid_a, mid_b_rep)
                    if pk in seen:
                        continue
                    seen.add(pk)
                    pairs.append((mid_a, mid_b_rep, float(sim)))
    else:
        for block_key, mids in blocks.items():
            uniq = []
            roots_seen = set()
            for mid in mids:
                r = uf.find(mid)
                if r not in roots_seen:
                    roots_seen.add(r)
                    uniq.append(mid)
            if len(uniq) < 2:
                continue
            if len(uniq) > 80:
                uniq = uniq[:80]
            for i in range(len(uniq)):
                for j in range(i + 1, len(uniq)):
                    a, b = uniq[i], uniq[j]
                    if uf.find(a) == uf.find(b):
                        continue
                    if not pair_allowed(by_id[a], by_id[b]):
                        continue
                    pk = _pair_key(a, b)
                    if pk in seen:
                        continue
                    seen.add(pk)
                    if not same_block(a, b, mention_blocks):
                        continue
                    sim = similarity(by_id[a], by_id[b])
                    if sim >= min_sim:
                        pairs.append((a, b, sim))

    pairs.sort(key=lambda x: -x[2])
    return pairs


def apply_tier2_auto_merges(
    pairs: list[tuple[str, str, float]],
    by_id: dict[str, dict],
    uf: UnionFind,
    cfg: dict,
    journal: DecisionJournal,
    common_surnames: set[str],
) -> dict:
    t2 = cfg.get("tier2") or {}
    auto_min = float(t2.get("search", {}).get("auto_merge_min", 0.92))
    amb_low = float(t2.get("search", {}).get("ambiguous_low", 0.72))
    amb_high = float(t2.get("search", {}).get("ambiguous_high", 0.92))
    barrier_cfg = cfg.get("information_content_barrier") or {}
    allow_auto = (barrier_cfg.get("on_trigger") or {}).get("allow_tier2_auto_merge", False)

    stats = {"auto_merges": 0, "ambiguous": 0, "blocked_by_barrier": 0, "transfer_blocks": 0, "name_gate": 0}
    ambiguous = []

    for a, b, sim in pairs:
        if uf.find(a) == uf.find(b):
            continue
        ma, mb = by_id[a], by_id[b]
        if not pair_allowed(ma, mb):
            continue
        ok_name, name_reason = names_compatible(ma, mb, cfg=cfg)
        if not ok_name:
            stats["name_gate"] = stats.get("name_gate", 0) + 1
            row = name_gate_decision_row(ma, mb, cfg=cfg, reason=name_reason, sim=sim)
            row["decision_id"] = f"dec_{journal.n:08d}"
            row["mention_id_a"] = a
            row["mention_id_b"] = b
            row["timestamp"] = _now()
            journal.log(row)
            continue
        if transfer_conflict(ma, mb):
            stats["transfer_blocks"] += 1
            journal.log(
                {
                    "decision_id": f"dec_{journal.n:08d}",
                    "mention_id_a": a,
                    "mention_id_b": b,
                    "entity_type": cfg.get("entity_type"),
                    "decision": "NO_MATCH",
                    "confidence": 100,
                    "method": "tier2.transfer_conflict",
                    "rationale": "Transfer clue indicates distinct judges",
                    "signals": ["transfer_conflict"],
                    "evidence": {"embedding_similarity": sim},
                    "timestamp": _now(),
                    "config_version": cfg.get("version"),
                }
            )
            continue

        ba, ra = information_barrier(ma, cfg, common_surnames)
        bb, rb = information_barrier(mb, cfg, common_surnames)
        barrier = ba or bb

        # A5: large-cluster safety — do not Tier2-auto-fuse two big components
        if sim >= auto_min and large_cluster_merge_blocked(uf, a, b, cfg):
            stats["blocked_by_barrier"] += 1
            stats["ambiguous"] += 1
            ambiguous.append((a, b, sim, True, sorted(set(ra + rb + ["large_cluster_verify"]))))
            continue

        if sim >= auto_min and not (barrier and not allow_auto):
            uf.union(a, b)
            stats["auto_merges"] += 1
            journal.log(
                {
                    "decision_id": f"dec_{journal.n:08d}",
                    "mention_id_a": a,
                    "mention_id_b": b,
                    "entity_type": cfg.get("entity_type"),
                    "decision": "MERGE_TIER2",
                    "confidence": int(round(sim * 100)),
                    "method": "tier2.auto_merge",
                    "rationale": f"High profile similarity {sim:.3f} within block; barrier={barrier}",
                    "signals": ["fuzzy_name", "same_court"] if ma.get("court") == mb.get("court") else ["fuzzy_name"],
                    "evidence": {
                        "embedding_similarity": sim,
                        "barrier": barrier,
                        "barrier_reasons": sorted(set(ra + rb)),
                    },
                    "timestamp": _now(),
                    "config_version": cfg.get("version"),
                }
            )
        elif amb_low <= sim < amb_high:
            if barrier and (barrier_cfg.get("on_trigger") or {}).get("auto_send_to_llm") is False:
                # still eligible for LLM if same-block ambiguous — barrier only blocks auto-merge
                pass
            stats["ambiguous"] += 1
            if barrier and not allow_auto and sim >= auto_min:
                stats["blocked_by_barrier"] += 1
            ambiguous.append((a, b, sim, barrier, sorted(set(ra + rb))))
        elif sim >= auto_min and barrier and not allow_auto:
            stats["blocked_by_barrier"] += 1
            ambiguous.append((a, b, sim, True, sorted(set(ra + rb))))

    return {"stats": stats, "ambiguous": ambiguous}


def load_prompt(cfg: dict) -> str:
    path = resolve_path(cfg, (cfg.get("tier3") or {}).get("prompt_path", "prompts/tier3_adjudicate.txt"))
    return path.read_text(encoding="utf-8")


def load_output_schema(cfg: dict) -> dict:
    path = resolve_path(cfg, (cfg.get("tier3") or {}).get("json_schema_path", "prompts/tier3_output.schema.json"))
    return json.loads(path.read_text(encoding="utf-8"))


def call_ollama_json(
    model: str,
    prompt: str,
    endpoint: str = "http://localhost:11434",
    *,
    retries: int = 5,
    retry_sleep_sec: float = 3.0,
) -> dict:
    import time
    import urllib.error
    import urllib.request

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0},
    }
    last_err: Exception | None = None
    for attempt in range(max(1, retries)):
        req = urllib.request.Request(
            f"{endpoint.rstrip('/')}/api/generate",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                body = json.loads(resp.read().decode())
            raw = body.get("response") or "{}"
            return json.loads(raw)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ConnectionError, OSError, json.JSONDecodeError) as e:
            last_err = e
            if attempt + 1 >= retries:
                break
            sleep_for = retry_sleep_sec * (2**attempt)
            print(f"  ollama retry {attempt+1}/{retries} after {e} (sleep {sleep_for:.0f}s)", flush=True)
            time.sleep(sleep_for)
    assert last_err is not None
    raise last_err


def tier3_adjudicate(
    ambiguous: list[tuple],
    by_id: dict[str, dict],
    uf: UnionFind,
    cfg: dict,
    journal: DecisionJournal,
    mention_blocks: dict[str, list[str]],
    total_mentions: int,
) -> dict:
    t3 = cfg.get("tier3") or {}
    if not t3.get("enabled", True):
        return {"llm_calls": 0, "merges": 0, "skipped": len(ambiguous)}

    model = t3.get("model", "qwen2.5:7b")
    endpoint = ollama_endpoint(cfg)
    prompt_tmpl = load_prompt(cfg)
    prompt_hash = prompt_sha256(prompt_tmpl)
    schema = load_output_schema(cfg)

    try:
        import jsonschema
    except ImportError:
        jsonschema = None

    cache_path = resolve_path(cfg, (t3.get("decision_cache") or {}).get("path", "data/decisions/tier3_cache.jsonl"))
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache: dict[str, dict] = {}
    if cache_path.exists():
        for line in cache_path.open(encoding="utf-8"):
            if line.strip():
                rec = json.loads(line)
                cache[rec["cache_key"]] = rec

    # Budget: target 5-15% of mentions → approx that many pairs max
    budget = t3.get("budget") or {}
    max_frac = float(budget.get("target_mention_fraction_max", 0.15))
    max_calls = max(1, int(total_mentions * max_frac))

    routing = t3.get("routing") or {}
    require_block = routing.get("require_same_block", True)

    stats = {
        "llm_calls": 0,
        "cache_hits": 0,
        "merges": 0,
        "no_match": 0,
        "uncertain": 0,
        "errors": 0,
        "ambiguous_pairs_in": len(ambiguous),
        "pairs_skipped_already_merged": 0,
        "pairs_skipped_budget": 0,
        "pairs_skipped_not_same_block": 0,
        "model": model,
        "endpoint": endpoint,
        "uncertain_model_said": 0,
        "uncertain_threshold_converted": 0,
        "uncertain_barrier_abstain": 0,
        "uncertain_other": 0,
        "barrier_llm_overrides": 0,  # barrier-flagged MATCH allowed at high conf
        "tier3_errors_logged": 0,  # TIER3_ERROR journal rows (never counted as abstention)
        "name_gate": 0,
        "prompt_hash": prompt_hash,
        "status": "OK",
    }
    abstain_below = int(t3.get("abstain_confidence_below", 60))
    barrier_llm_min = int(t3.get("barrier_llm_min_confidence", 80))
    llm_time_sec = 0.0
    progress_every = int(t3.get("progress_log_every") or 25)
    consecutive_errors = 0
    max_error_rate = float(t3.get("max_error_rate", 0.01))
    max_consecutive_errors = int(t3.get("max_consecutive_errors", 3))

    # Prefer mid-band similarities closest to center of ambiguous range
    amb_low = float((cfg.get("tier2") or {}).get("search", {}).get("ambiguous_low", 0.72))
    amb_high = float((cfg.get("tier2") or {}).get("search", {}).get("ambiguous_high", 0.92))
    mid = (amb_low + amb_high) / 2
    ranked = sorted(ambiguous, key=lambda x: abs(x[2] - mid))
    n_pairs = len(ranked)

    def _progress(i_pair: int) -> None:
        if progress_every <= 0:
            return
        if i_pair % progress_every != 0 and i_pair != n_pairs:
            return
        adj = stats["merges"] + stats["no_match"] + stats["uncertain"] + stats.get("tier3_errors_logged", 0)
        avg = (llm_time_sec / stats["llm_calls"]) if stats["llm_calls"] else 0.0
        print(
            f"Tier3 progress: adjudicated {adj}/{n_pairs} "
            f"(llm={stats['llm_calls']} cache={stats['cache_hits']} "
            f"uncertain={stats['uncertain']} errors={stats['errors']}, "
            f"avg_sec_per_call={avg:.2f})",
            flush=True,
        )

    for pair_i, (a, b, sim, barrier, reasons) in enumerate(ranked, start=1):
        if uf.find(a) == uf.find(b):
            stats["pairs_skipped_already_merged"] += 1
            journal.log(
                {
                    "decision_id": f"dec_{journal.n:08d}",
                    "mention_id_a": a,
                    "mention_id_b": b,
                    "entity_type": cfg.get("entity_type"),
                    "decision": "SKIP_ALREADY_MERGED",
                    "confidence": 100,
                    "method": "tier3.transitive_skip",
                    "model": model,
                    "rationale": "Pair already in same UF component (merged earlier in cascade/Tier3)",
                    "signals": ["transitive"],
                    "evidence": {"embedding_similarity": sim, "barrier": barrier},
                    "timestamp": _now(),
                    "config_version": cfg.get("version"),
                }
            )
            _progress(pair_i)
            continue
        if require_block and not same_block(a, b, mention_blocks):
            stats["pairs_skipped_not_same_block"] += 1
            journal.log(
                {
                    "decision_id": f"dec_{journal.n:08d}",
                    "mention_id_a": a,
                    "mention_id_b": b,
                    "entity_type": cfg.get("entity_type"),
                    "decision": "SKIP_NOT_SAME_BLOCK",
                    "confidence": 100,
                    "method": "tier3.routing_skip",
                    "model": model,
                    "rationale": "Pair no longer shares a Tier1 block key",
                    "signals": [],
                    "evidence": {"embedding_similarity": sim},
                    "timestamp": _now(),
                    "config_version": cfg.get("version"),
                }
            )
            _progress(pair_i)
            continue
        if stats["llm_calls"] >= max_calls:
            ma, mb = by_id[a], by_id[b]
            ck = _cache_key(ma, mb)
            if ck not in cache:
                stats["pairs_skipped_budget"] += 1
                journal.log(
                    {
                        "decision_id": f"dec_{journal.n:08d}",
                        "mention_id_a": a,
                        "mention_id_b": b,
                        "entity_type": cfg.get("entity_type"),
                        "decision": "SKIP_BUDGET",
                        "confidence": 0,
                        "method": "tier3.budget_skip",
                        "model": model,
                        "rationale": f"Fresh LLM budget exhausted (max_calls={max_calls})",
                        "signals": ["insufficient_evidence"],
                        "evidence": {"embedding_similarity": sim, "max_calls": max_calls},
                        "cache_key": ck,
                        "timestamp": _now(),
                        "config_version": cfg.get("version"),
                    }
                )
                _progress(pair_i)
                continue

        ma, mb = by_id[a], by_id[b]
        if not pair_allowed(ma, mb):
            stats["pairs_skipped_hygiene"] = stats.get("pairs_skipped_hygiene", 0) + 1
            journal.log(
                {
                    "decision_id": f"dec_{journal.n:08d}",
                    "mention_id_a": a,
                    "mention_id_b": b,
                    "entity_type": cfg.get("entity_type"),
                    "decision": "NO_MATCH",
                    "confidence": 100,
                    "method": "tier3.hygiene_scope",
                    "model": model,
                    "prompt_hash": prompt_hash,
                    "rationale": "Low-information mention restricted to same-UCID attachment",
                    "signals": ["hygiene_same_ucid"],
                    "evidence": {
                        "embedding_similarity": sim,
                        "hygiene_scope_a": ma.get("hygiene_scope"),
                        "hygiene_scope_b": mb.get("hygiene_scope"),
                    },
                    "timestamp": _now(),
                    "config_version": cfg.get("version"),
                }
            )
            _progress(pair_i)
            continue

        # A1: name-compatibility gate — LLM never called on cross-surname pairs
        ok_name, name_reason = names_compatible(ma, mb, cfg=cfg)
        if not ok_name:
            stats["name_gate"] = stats.get("name_gate", 0) + 1
            stats["no_match"] += 1
            row = name_gate_decision_row(ma, mb, cfg=cfg, reason=name_reason, sim=sim)
            row["decision_id"] = f"dec_{journal.n:08d}"
            row["mention_id_a"] = a
            row["mention_id_b"] = b
            row["model"] = model
            row["prompt_hash"] = prompt_hash
            row["timestamp"] = _now()
            journal.log(row)
            _progress(pair_i)
            continue

        ck = _cache_key(ma, mb)
        result = cache.get(ck)
        from_cache = result is not None

        # Even if cache says MATCH, refuse incompatible surnames (stale polluted cache)
        if from_cache and (result.get("decision") or "").upper() == "MATCH":
            ok_c, reason_c = names_compatible(ma, mb, cfg=cfg)
            if not ok_c:
                stats["name_gate"] = stats.get("name_gate", 0) + 1
                stats["no_match"] += 1
                stats["cache_hits"] += 1
                row = name_gate_decision_row(
                    ma, mb, cfg=cfg, reason=reason_c, sim=sim,
                    extra_evidence={"cache_match_overridden": True},
                )
                row["decision_id"] = f"dec_{journal.n:08d}"
                row["mention_id_a"] = a
                row["mention_id_b"] = b
                row["model"] = model
                row["prompt_hash"] = prompt_hash
                row["timestamp"] = _now()
                journal.log(row)
                _progress(pair_i)
                continue

        if result is None:
            evidence = {
                "same_court": ma.get("court") == mb.get("court"),
                "same_year": ma.get("year") == mb.get("year"),
                "same_ucid": ma.get("ucid") == mb.get("ucid"),
                "fjc_nid_a": ma.get("fjc_nid"),
                "fjc_nid_b": mb.get("fjc_nid"),
                "transfer_conflict": transfer_conflict(ma, mb),
                "information_content_barrier_triggered": barrier,
                "barrier_reasons": reasons,
                "co_mentions_overlap": sorted(set(ma.get("co_mentions") or []) & set(mb.get("co_mentions") or [])),
            }
            block_keys = sorted(set(mention_blocks.get(a, [])) & set(mention_blocks.get(b, [])))
            prompt = (
                prompt_tmpl.replace("{{mention_a_profile}}", ma.get("profile") or ma["normalized_name"])
                .replace("{{mention_b_profile}}", mb.get("profile") or mb["normalized_name"])
                .replace("{{block_key}}", ", ".join(block_keys))
                .replace("{{embedding_similarity}}", f"{sim:.4f}")
                .replace("{{evidence_json}}", json.dumps(evidence, ensure_ascii=False))
            )
            result = None
            try:
                t_llm = time.time()
                result = call_ollama_json(model, prompt, endpoint)
                llm_time_sec += time.time() - t_llm
                # Normalize confidence if model returns float/string
                if "confidence" in result:
                    result["confidence"] = int(round(float(result["confidence"])))
                if "decision" in result:
                    result["decision"] = str(result["decision"]).upper().replace(" ", "_")
                    if result["decision"] not in {"MATCH", "NO_MATCH", "UNCERTAIN"}:
                        if result["decision"] in {"YES", "SAME", "MERGE"}:
                            result["decision"] = "MATCH"
                        elif result["decision"] in {"NO", "DIFFERENT", "DISTINCT"}:
                            result["decision"] = "NO_MATCH"
                        else:
                            result["decision"] = "UNCERTAIN"
                if jsonschema is not None:
                    jsonschema.validate(result, schema)
                stats["llm_calls"] += 1
            except Exception as e:
                stats["errors"] += 1
                stats["tier3_errors_logged"] += 1
                consecutive_errors += 1
                journal.log(
                    {
                        "decision_id": f"dec_{journal.n:08d}",
                        "mention_id_a": a,
                        "mention_id_b": b,
                        "entity_type": cfg.get("entity_type"),
                        "decision": "TIER3_ERROR",
                        "confidence": 0,
                        "method": f"tier3.error:{model}",
                        "model": model,
                        "rationale": f"LLM/schema failure (NOT an abstention): {e}",
                        "signals": ["tier3_error"],
                        "evidence": {
                            "embedding_similarity": sim,
                            "raw": result,
                            "error": str(e),
                        },
                        "cache_key": ck,
                        "timestamp": _now(),
                        "config_version": cfg.get("version"),
                    }
                )
                # Never write failed calls into the decision cache.
                try:
                    check_tier3_error_rate(
                        llm_calls=stats["llm_calls"],
                        errors=stats["errors"],
                        consecutive_errors=consecutive_errors,
                        max_error_rate=max_error_rate,
                        max_consecutive_errors=max_consecutive_errors,
                    )
                except CascadeFailedError as cfe:
                    stats["status"] = "FAILED"
                    stats["fail_reason"] = str(cfe)
                    print(f"CASCADE_FAILED: {cfe}", flush=True)
                    raise
                _progress(pair_i)
                continue

            consecutive_errors = 0
            append_jsonl(
                cache_path,
                {
                    "cache_key": ck,
                    **result,
                    "model": model,
                    "prompt_hash": prompt_hash,
                    "timestamp": _now(),
                },
            )
            cache[ck] = result
        else:
            stats["cache_hits"] += 1
            consecutive_errors = 0

        decision = (result.get("decision") or "UNCERTAIN").upper()
        conf = int(result.get("confidence") or 0)
        rationale = result.get("rationale") or ""
        signals = list(result.get("signals") or [])
        shared_nid = bool(ma.get("fjc_nid") and ma.get("fjc_nid") == mb.get("fjc_nid"))

        # ------------------------------------------------------------------
        # Abstention rails (ordered):
        # 1) Non-barrier pairs (and any NO_MATCH): conf < abstain_confidence_below
        #    → UNCERTAIN (threshold conversion).
        # 2) Barrier-flagged MATCH without shared FJC NID:
        #    allow merge only if conf >= barrier_llm_min_confidence; else abstain.
        #    (Barrier blocks Tier2 auto-merge; Tier3 LLM may overrule at high conf.)
        # 3) Model-said UNCERTAIN passes through.
        # ------------------------------------------------------------------
        abstained = False
        abstain_cause = None

        if decision == "UNCERTAIN":
            abstain_cause = "model_said_uncertain"

        # Threshold rail — non-barrier pairs, or any NO_MATCH
        if decision in {"MATCH", "NO_MATCH"} and conf < abstain_below:
            if decision == "MATCH" and barrier and not shared_nid:
                # Barrier MATCH uses the barrier confidence floor below, not 60.
                pass
            else:
                decision = "UNCERTAIN"
                abstained = True
                abstain_cause = "threshold_converted"
                signals = sorted(set(signals + ["insufficient_evidence", "low_confidence_abstain"]))
                rationale = f"[abstain conf<{abstain_below}] " + rationale

        # Barrier rail — Tier3 may overrule at high confidence
        if decision == "MATCH" and barrier and not shared_nid:
            if conf >= barrier_llm_min:
                stats["barrier_llm_overrides"] += 1
                signals = sorted(set(signals + ["barrier_overruled_by_llm"]))
                rationale = (
                    f"[barrier overruled: MATCH conf={conf}>={barrier_llm_min}] " + rationale
                )
            else:
                decision = "UNCERTAIN"
                abstained = True
                abstain_cause = "barrier_abstain"
                signals = sorted(set(signals + ["low_information_name", "insufficient_evidence", "barrier_below_llm_min"]))
                rationale = (
                    f"[abstain barrier: MATCH conf={conf}<{barrier_llm_min}] " + rationale
                )

        # A5: fusing two large clusters requires LLM verification — this Tier3
        # call IS that verification; require barrier_llm_min confidence floor.
        large_fuse = large_cluster_merge_blocked(uf, a, b, cfg)
        if decision == "MATCH" and large_fuse and not shared_nid and conf < barrier_llm_min:
            decision = "UNCERTAIN"
            abstained = True
            abstain_cause = "large_cluster_verify_abstain"
            signals = sorted(set(signals + ["large_cluster_verify", "insufficient_evidence"]))
            rationale = (
                f"[abstain large-cluster fuse: conf={conf}<{barrier_llm_min}] " + rationale
            )

        if decision == "MATCH":
            uf.union(a, b)
            stats["merges"] += 1
            out_decision = "MERGE_TIER3"
        elif decision == "NO_MATCH":
            stats["no_match"] += 1
            out_decision = "NO_MATCH"
        else:
            stats["uncertain"] += 1
            out_decision = "UNCERTAIN"
            if abstain_cause == "model_said_uncertain":
                stats["uncertain_model_said"] += 1
            elif abstain_cause == "threshold_converted":
                stats["uncertain_threshold_converted"] += 1
            elif abstain_cause == "barrier_abstain":
                stats["uncertain_barrier_abstain"] += 1
            else:
                stats["uncertain_other"] += 1
                abstain_cause = abstain_cause or "other"

        journal.log(
            {
                "decision_id": f"dec_{journal.n:08d}",
                "mention_id_a": a,
                "mention_id_b": b,
                "entity_type": cfg.get("entity_type"),
                "decision": out_decision,
                "confidence": conf,
                "method": f"tier3.ollama.{model}",
                "model": model,
                "prompt_hash": prompt_hash,
                "rationale": rationale,
                "signals": signals,
                "evidence": {
                    "embedding_similarity": sim,
                    "barrier": barrier,
                    "barrier_reasons": reasons,
                    "shared_fjc_nid": shared_nid,
                    "abstained": abstained,
                    "abstain_cause": abstain_cause,
                    "cache_hit": from_cache,
                    "model": model,
                    "prompt_hash": prompt_hash,
                    "large_cluster_fuse": large_fuse,
                    "barrier_llm_min_confidence": barrier_llm_min,
                    "abstain_confidence_below": abstain_below,
                },
                "cache_key": ck,
                "timestamp": _now(),
                "config_version": cfg.get("version"),
            }
        )
        _progress(pair_i)

    adjudicated = stats["merges"] + stats["no_match"] + stats["uncertain"]
    accounted = (
        adjudicated
        + stats["pairs_skipped_already_merged"]
        + stats["pairs_skipped_budget"]
        + stats["pairs_skipped_not_same_block"]
        + stats["errors"]
    )
    stats["adjudicated_pairs"] = adjudicated
    stats["accounted_pairs"] = accounted
    stats["unaccounted_pairs"] = stats["ambiguous_pairs_in"] - accounted
    stats["max_calls"] = max_calls
    stats["abstain_confidence_below"] = abstain_below
    stats["barrier_llm_min_confidence"] = barrier_llm_min
    stats["pct_ambiguous_pairs_adjudicated"] = round(
        100.0 * adjudicated / max(1, stats["ambiguous_pairs_in"]), 2
    )
    stats["pct_ambiguous_pairs_accounted"] = round(
        100.0 * accounted / max(1, stats["ambiguous_pairs_in"]), 2
    )
    stats["llm_calls_per_mention"] = round(stats["llm_calls"] / max(1, total_mentions), 4)
    stats["llm_mention_fraction"] = stats["llm_calls_per_mention"]
    stats["avg_sec_per_llm_call"] = round(
        llm_time_sec / stats["llm_calls"], 3
    ) if stats["llm_calls"] else None
    if stats["unaccounted_pairs"] != 0:
        print(
            f"WARNING: {stats['unaccounted_pairs']} ambiguous pairs unaccounted "
            f"(in={stats['ambiguous_pairs_in']}, accounted={accounted})"
        )
    return stats


def run_cascade(mentions: list[dict], cfg: dict, enable_tier3: bool = True) -> dict:
    t0 = time.time()

    # Mandatory Tier3 preflight — refuse to start if Ollama/models are down.
    if enable_tier3 and (cfg.get("tier3") or {}).get("enabled", True):
        t3 = cfg.get("tier3") or {}
        model = t3.get("model", "qwen2.5:7b")
        endpoint = ollama_endpoint(cfg)
        embed_model = ((cfg.get("tier2") or {}).get("ollama") or {}).get("model") or "nomic-embed-text"
        print(f"PREFLIGHT: endpoint={endpoint} llm={model} embed={embed_model}", flush=True)
        try:
            pf = preflight_ollama(endpoint=endpoint, llm_model=model, embed_model=embed_model)
            print(f"PREFLIGHT_OK: {json.dumps({k: pf[k] for k in ('generate_ping','embed_dim','ok')})}", flush=True)
        except PreflightError as e:
            print(f"PREFLIGHT_FAILED: {e}", flush=True)
            raise

    journal_path = resolve_path(cfg, cfg["io"]["decisions_out"])
    journal = DecisionJournal(journal_path)
    uf = UnionFind()

    common_path = resolve_path(
        cfg,
        ((cfg.get("information_content_barrier") or {}).get("triggers") or [{}])[2].get(
            "list_path", "data/external/common_surnames.txt"
        )
        if len((cfg.get("information_content_barrier") or {}).get("triggers") or []) > 2
        else "data/external/common_surnames.txt",
    )
    # Robust path from config
    for trig in (cfg.get("information_content_barrier") or {}).get("triggers") or []:
        if trig.get("id") == "very_common_surname" and trig.get("list_path"):
            common_path = resolve_path(cfg, trig["list_path"])
            break
    common_surnames = load_common_surnames(common_path)

    hygiene_counts: dict[str, int] = {}
    quarantined: list[dict] = []
    if (cfg.get("mention_hygiene") or {}).get("enabled", True):
        mentions, quarantined, hygiene_counts = apply_hygiene(
            mentions, common_surnames, cfg=cfg
        )
        print(f"Mention hygiene: {hygiene_counts} (quarantined={len(quarantined)})", flush=True)

    by_id = {m["mention_id"]: m for m in mentions}

    # Teach the name_gate which tokens in this pool are surnames and which are
    # docket prose, so it compares surnames rather than trailing noise.
    cfg["_token_profile"] = build_token_profile_for_run(mentions, cfg)
    print(
        f"Name token profile: protected={len(cfg['_token_profile']['protected'])} "
        f"noise={len(cfg['_token_profile']['noise'])}",
        flush=True,
    )

    # FJC linking (soft dates) before Tier0 NID joins
    fjc_link_stats = None
    fjc_rule = next(
        (r for r in ((cfg.get("tier0") or {}).get("rules") or []) if r.get("id") == "fjc_nid_join"),
        None,
    )
    if fjc_rule:
        ext = fjc_rule.get("external") or {}
        fjc_path = resolve_path(cfg, ext.get("path", "data/judges_fjc.csv"))
        crosswalk = resolve_path(cfg, ext.get("crosswalk_path", "data/external/fjc_court_crosswalk.json"))
        if fjc_path.exists():
            honorifics = (cfg.get("normalization") or {}).get("strip_honorifics") or []
            strip_chars = (cfg.get("normalization") or {}).get("strip_chars") or ""
            fjc_index = load_fjc_index(fjc_path, crosswalk, honorifics, strip_chars)
            fjc_link_stats = link_mentions_to_fjc(mentions, fjc_index)
            fjc_link_stats["n_fjc_judges"] = fjc_index["n_judges"]
            print(f"FJC linked: {fjc_link_stats}")
        else:
            fjc_link_stats = {"fjc_file_missing": True, "path": str(fjc_path)}

    # Tier 0
    t0_stats = {}
    if (cfg.get("tier0") or {}).get("enabled", True):
        t0_stats = tier0_merge_groups(mentions, cfg, journal, uf)
    if fjc_link_stats is not None:
        t0_stats["fjc_link"] = fjc_link_stats
    if hygiene_counts:
        t0_stats["mention_hygiene"] = hygiene_counts
        t0_stats["quarantined_mentions"] = len(quarantined)

    # Within-UCID anchoring for one-token mentions. Runs after Tier0 (so exact
    # keys already fired) and before any similarity pairing, because a short
    # token must be resolved against its own case's full names rather than
    # compared to another short token.
    anchor_stats: dict[str, Any] = {}
    if (cfg.get("ucid_anchor") or {}).get("enabled", True):
        res = resolve_short_mentions(mentions, cfg)
        for mg in res["merges"]:
            uf.union(mg["anchor_id"], mg["short_id"])
            journal.log(
                {
                    "decision_id": f"dec_{journal.n:08d}",
                    "mention_id_a": mg["anchor_id"],
                    "mention_id_b": mg["short_id"],
                    "entity_type": cfg.get("entity_type"),
                    "decision": "MERGE_UCID_ANCHOR",
                    "confidence": 100,
                    "method": "ucid_anchor",
                    "rationale": (
                        f"Short mention {mg['short_name']!r} uniquely matches the "
                        f"{mg['matched_on']} of {mg['anchor_name']!r} in the same UCID."
                    ),
                    "signals": ["ucid_anchor", mg["matched_on"]],
                    "evidence": {
                        "short_name": mg["short_name"],
                        "anchor_name": mg["anchor_name"],
                        "matched_on": mg["matched_on"],
                        "ucid": mg["ucid"],
                    },
                    "timestamp": _now(),
                    "config_version": cfg.get("version"),
                }
            )
        for mid, out in res["outcomes"].items():
            if out.get("status") != "abstain":
                continue
            journal.log(
                {
                    "decision_id": f"dec_{journal.n:08d}",
                    "mention_id_a": mid,
                    "mention_id_b": None,
                    "entity_type": cfg.get("entity_type"),
                    "decision": "ABSTAIN",
                    "confidence": 100,
                    "method": "ucid_anchor.abstain",
                    "rationale": (
                        "Short mention has no unique full-name anchor in its UCID; "
                        "left unattached rather than guessed."
                    ),
                    "signals": ["ucid_anchor", out.get("reason") or "abstain"],
                    "evidence": {
                        k: v for k, v in out.items() if k != "status"
                    } | {"normalized_name": (by_id.get(mid) or {}).get("normalized_name")},
                    "timestamp": _now(),
                    "config_version": cfg.get("version"),
                }
            )
        mark_anchor_outcomes(mentions, res["outcomes"])
        anchor_stats = res["stats"]
        print(f"UCID anchoring: {anchor_stats}", flush=True)

    # Tier 1
    mention_blocks = build_profile_blocks(mentions, cfg)
    blocks = invert_blocks(mention_blocks)

    # Tier 2
    ambiguous = []
    t2_stats = {}
    embed_pack = None
    if (cfg.get("tier2") or {}).get("enabled", True):
        backend = ((cfg.get("tier2") or {}).get("backend") or "ollama_faiss").lower()
        if backend in {"ollama_faiss", "ollama", "faiss"}:
            embed_pack = build_ollama_faiss_pack(mentions, cfg)
        pairs = tier2_candidates(mentions, mention_blocks, blocks, uf, cfg, embed_pack=embed_pack)
        t2_out = apply_tier2_auto_merges(pairs, by_id, uf, cfg, journal, common_surnames)
        t2_stats = t2_out["stats"]
        t2_stats["candidate_pairs"] = len(pairs)
        t2_stats["embedding_backend"] = (embed_pack or {}).get("backend", "rapidfuzz_fallback")
        ambiguous = t2_out["ambiguous"]
        # Marginal recall: pairs found by Tier2 that Tier0 had not merged
        reports = resolve_path(cfg, cfg["io"]["reports_dir"])
        reports.mkdir(parents=True, exist_ok=True)
        marginal = {
            "note": "Pairs found by Tier2 similarity that Tier0 had not merged (same-block, sim>=min).",
            "tier2_new_candidate_pairs": len(pairs),
            "tier2_auto_merges": t2_stats.get("auto_merges", 0),
            "ambiguous_pairs": len(ambiguous),
            "embedding_backend": t2_stats["embedding_backend"],
            "marginal_recall_numerator": len(pairs),
            "definition": "numerator = |{(a,b) : same block, sim>=min, not already Tier0-merged}|",
        }
        with open(reports / "tier2_marginal_recall.json", "w", encoding="utf-8") as f:
            json.dump(marginal, f, indent=2)
        print(f"Tier2 marginal recall candidates (Tier0-missed pairs): {len(pairs)}")


    # Tier 3
    t3_stats = {}
    if enable_tier3 and (cfg.get("tier3") or {}).get("enabled", True):
        try:
            t3_stats = tier3_adjudicate(ambiguous, by_id, uf, cfg, journal, mention_blocks, len(mentions))
        except CascadeFailedError as e:
            elapsed = time.time() - t0
            fail_stats = dict(e.stats)
            fail_stats["status"] = "FAILED"
            fail_stats["fail_reason"] = str(e)
            summary = {
                "status": "FAILED",
                "fail_reason": str(e),
                "n_mentions": len(mentions),
                "n_quarantined": len(quarantined),
                "tier0": t0_stats,
                "tier1_blocks": len(blocks),
                "tier2": t2_stats,
                "tier3": fail_stats,
                "decisions_logged": journal.n,
                "elapsed_sec": round(elapsed, 2),
            }
            print("CASCADE status=FAILED — do not report entity counts as baseline.", flush=True)
            return {
                "uf": uf,
                "components": uf.components(),
                "journal": journal,
                "summary": summary,
                "by_id": by_id,
                "quarantined": quarantined,
                "mentions": mentions,
                "status": "FAILED",
            }
        cand = (t2_stats or {}).get("candidate_pairs") or 0
        t3_stats["tier2_candidate_pairs"] = cand
        t3_stats["pct_candidate_pairs_adjudicated"] = round(
            100.0 * t3_stats.get("adjudicated_pairs", 0) / max(1, cand), 2
        )
    else:
        t3_stats = {
            "llm_calls": 0,
            "skipped": len(ambiguous),
            "reason": "tier3_disabled",
            "ambiguous_pairs_in": len(ambiguous),
            "adjudicated_pairs": 0,
            "pct_ambiguous_pairs_adjudicated": 0.0,
            "pct_candidate_pairs_adjudicated": 0.0,
            "status": "OK",
        }

    components = uf.components()
    elapsed = time.time() - t0
    summary = {
        "n_mentions": len(mentions),
        "n_quarantined": len(quarantined),
        "n_entities_cascade": len(components),
        "n_entities": len(components) + len(quarantined),
        "tier0": t0_stats,
        "ucid_anchor": anchor_stats,
        "tier1_blocks": len(blocks),
        "tier2": t2_stats,
        "tier3": t3_stats,
        "decisions_logged": journal.n,
        "elapsed_sec": round(elapsed, 2),
        "llm_mention_fraction": t3_stats.get("llm_mention_fraction"),
        "mention_hygiene": hygiene_counts,
    }
    return {
        "uf": uf,
        "components": components,
        "journal": journal,
        "summary": summary,
        "by_id": by_id,
        "quarantined": quarantined,
        "mentions": mentions,
    }
