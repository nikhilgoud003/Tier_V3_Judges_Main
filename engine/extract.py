"""Config-driven mention extraction from PACER case JSON."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any, Iterable

from .config_loader import load_config, resolve_path
from .docket_ner import extract_judges_from_docket_text
from .name_validity import gate_mention, load_fjc_name_sets, write_quarantine
from .normalize import normalize_name, presentable_name, surname, tokens, year_from_date
from .path_extract import (
    apply_office_classification,
    derive_field,
    resolve_carry_value,
    walk_path,
)


def _mention_id(parts: Iterable[Any]) -> str:
    h = hashlib.sha1("|".join("" if p is None else str(p) for p in parts).encode()).hexdigest()[:16]
    return f"mnt_{h}"


def _is_drop_literal(raw: str, drop_literals: list[str]) -> bool:
    low = (raw or "").strip().lower()
    if not low:
        return True
    return any(low == d.lower() or low.replace(".", "") == d.lower() for d in drop_literals)


def _norm_set(names: Iterable[str], honorifics, strip_chars: str) -> set[str]:
    out = set()
    for n in names:
        nn = normalize_name(n, honorifics=honorifics, strip_chars=strip_chars)
        if nn:
            out.add(nn)
    return out


def _collect_party_counsel_names(case: dict) -> tuple[set[str], set[str]]:
    parties, counsels = [], []
    for p in case.get("parties") or []:
        if not isinstance(p, dict):
            continue
        if isinstance(p.get("name"), str):
            parties.append(p["name"])
        for c in p.get("counsel") or []:
            if isinstance(c, dict) and isinstance(c.get("name"), str):
                counsels.append(c["name"])
    return set(parties), set(counsels)


def mine_transfer_pairs(case: dict, patterns: list[dict], honorifics, strip_chars: str) -> list[dict]:
    """Return list of {from_raw, to_norm, snippet, pattern} from docket text."""
    compiled = [(p["name"], re.compile(p["regex"])) for p in patterns]
    pairs = []
    for entry in case.get("docket") or []:
        if not isinstance(entry, dict):
            continue
        text = entry.get("docket_text") or ""
        if not text:
            continue
        for pname, cre in compiled:
            for m in cre.finditer(text):
                to_raw = m.group(1).strip()
                to_norm = normalize_name(to_raw, honorifics=honorifics, strip_chars=strip_chars)
                if not to_norm:
                    continue
                # crude "from" capture: look for Judge X before transfer verb in a window
                start = max(0, m.start() - 80)
                window = text[start : m.end() + 40]
                from_m = re.search(
                    r"(?i)(?:judge|hon\.?|honorable)\s+([A-Z][A-Za-z\.\\'\-]+(?:\s+[A-Z][A-Za-z\.\\'\-]+){0,3}).{0,40}transfer",
                    window,
                )
                from_raw = from_m.group(1).strip() if from_m else None
                from_norm = (
                    normalize_name(from_raw, honorifics=honorifics, strip_chars=strip_chars)
                    if from_raw
                    else None
                )
                pairs.append(
                    {
                        "pattern": pname,
                        "from_raw": from_raw,
                        "from_norm": from_norm,
                        "to_raw": to_raw,
                        "to_norm": to_norm,
                        "snippet": text[max(0, m.start() - 40) : m.end() + 40],
                    }
                )
    return pairs


def _emit_mention(
    *,
    raw: str,
    cfg: dict,
    case: dict,
    source: dict,
    extra: dict | None = None,
    party_neg: set[str],
    counsel_neg: set[str],
) -> dict | None:
    ext = cfg["extraction"]
    norm_cfg = cfg["normalization"]
    honorifics = norm_cfg.get("strip_honorifics", [])
    strip_chars = norm_cfg.get("strip_chars", "")

    if _is_drop_literal(raw, ext.get("drop_literals") or []):
        return None

    normalized = normalize_name(
        raw,
        honorifics=honorifics,
        strip_chars=strip_chars,
        lowercase=bool(norm_cfg.get("lowercase", True)),
        collapse_whitespace=bool(norm_cfg.get("collapse_whitespace", True)),
        name_prefixes=norm_cfg.get("strip_name_prefixes") or [],
        corp_suffixes=norm_cfg.get("strip_corp_suffixes") or [],
        replace_tokens=norm_cfg.get("replace_tokens") or {},
    )
    if not normalized or len(normalized) <= 1:
        return None

    # Negative evidence: exact normalized equality with party/counsel names
    if normalized in party_neg or normalized in counsel_neg:
        return None

    filing = case.get("filing_date")
    year = year_from_date(filing)
    ucid = case.get("ucid")
    court = case.get("court")
    extra = extra or {}

    mid = _mention_id(
        [
            ucid,
            source.get("id"),
            raw,
            extra.get("party_enum"),
            extra.get("judge_enum"),
            extra.get("docket_index"),
            source.get("role"),
        ]
    )

    return {
        "mention_id": mid,
        "entity_type": cfg.get("entity_type"),
        "raw_name": raw,
        "normalized_name": normalized,
        "presentable_name": presentable_name(raw, honorifics),
        "surname": surname(normalized),
        "token_count": len(tokens(normalized)),
        "role": source.get("role"),
        "docket_source": source.get("docket_source"),
        "extraction_method": source.get("extraction_method"),
        "ucid": ucid,
        "court": court,
        "case_id": case.get("case_id"),
        "case_type": case.get("case_type"),
        "case_name": case.get("case_name"),
        "filing_date": filing,
        "terminating_date": case.get("terminating_date"),
        "year": year,
        "email": extra.get("email"),
        "office_name": extra.get("office_name") or normalized,
        "address": extra.get("address"),
        "phone": extra.get("phone"),
        "fax": extra.get("fax"),
        "domain": extra.get("domain"),
        "office_class": extra.get("office_class"),
        "office_subclass": extra.get("office_subclass"),
        "fjc_nid": None,
        "source_file": extra.get("source_file"),
        "party_enum": extra.get("party_enum"),
        "party_name": extra.get("party_name"),
        "party_role": extra.get("party_role"),
        "pacer_id": extra.get("pacer_id"),
        "counsel_enum": extra.get("counsel_enum"),
        "counsel_name": extra.get("counsel_name"),
        "judge_enum": extra.get("judge_enum"),
        "prefix_category": None,
        "co_mentions": [],
        "transfer_partners": [],
    }


def _extract_via_generic_path(
    case: dict,
    cfg: dict,
    source: dict,
    source_file: str | None,
    party_neg: set[str],
    counsel_neg: set[str],
) -> list[dict]:
    """Emit mentions for an arbitrary nested path (string / list / NER span)."""
    path = source.get("path") or ""
    kind = source.get("kind")
    hits = walk_path(case, path)
    out: list[dict] = []
    carry_specs = source.get("carry_fields") or {}
    derive_specs = source.get("derive_fields") or {}
    ne_cfg = (cfg.get("extraction") or {}).get("negative_evidence") or {}
    # Config: apply_counsel_names (default true). Firms set false — office
    # strings may equal a counsel person name and must not be dropped.
    neg_counsel = counsel_neg if ne_cfg.get("apply_counsel_names", True) else set()

    ner_cfg = source.get("ner") or {}
    ner_model = ner_cfg.get("model") or "en_core_web_sm"
    ner_labels = tuple(ner_cfg.get("label_allowlist") or ["PERSON"])

    for val, ctx in hits:
        values: list[tuple[str, dict[str, Any]]] = []
        if kind == "string_or_null":
            if isinstance(val, str) and val.strip():
                values = [(val.strip(), {})]
        elif kind == "list_of_strings":
            if isinstance(val, list):
                values = [(v.strip(), {}) for v in val if isinstance(v, str) and v.strip()]
        elif kind == "ner_span":
            text = val if isinstance(val, str) else ""
            if not text:
                continue
            d_idx = ctx.get("docket_index")
            if d_idx is None:
                for seg, i in reversed(ctx.get("indices") or []):
                    if seg == "docket":
                        d_idx = i
                        break
            spans = extract_judges_from_docket_text(text, model=ner_model, label_allowlist=ner_labels)
            for j_enum, span in enumerate(spans):
                values.append(
                    (
                        span["raw"],
                        {
                            "judge_enum": j_enum,
                            "docket_index": d_idx,
                            "ent_span_start": span["start"],
                            "ent_span_end": span["end"],
                            "ner_method": span["method"],
                            "prefix_category": span["method"],
                        },
                    )
                )
        else:
            continue

        base_extra: dict[str, Any] = {"source_file": source_file}
        for field, spec in carry_specs.items():
            base_extra[field] = resolve_carry_value(case, spec, ctx)
        if "party_enum" not in base_extra and ctx.get("party_index") is not None:
            base_extra["party_enum"] = ctx["party_index"]
        if "counsel_enum" not in base_extra and ctx.get("counsel_index") is not None:
            base_extra["counsel_enum"] = ctx["counsel_index"]

        for derived_field, helper in derive_specs.items():
            base_extra[derived_field] = derive_field(str(helper), base_extra)

        for i, (raw, span_extra) in enumerate(values):
            extra = dict(base_extra)
            extra.update(span_extra)
            extra.setdefault("judge_enum", i)
            # Config: office_name_default=raw (firms) vs unset → normalized_name
            # (judges; matches pre-walker header/party extract).
            if str((cfg.get("extraction") or {}).get("office_name_default") or "").lower() == "raw":
                extra.setdefault("office_name", raw)
            m = _emit_mention(
                raw=raw,
                cfg=cfg,
                case=case,
                source=source,
                extra=extra,
                party_neg=party_neg,
                counsel_neg=neg_counsel,
            )
            if not m:
                continue
            if "docket_index" in extra and extra["docket_index"] is not None:
                m["docket_index"] = extra["docket_index"]
            if extra.get("prefix_category"):
                m["prefix_category"] = extra["prefix_category"]
            m = apply_office_classification(m, cfg)
            if m.pop("_drop_classified", False):
                continue
            out.append(m)
    return out



def extract_from_case(case: dict, cfg: dict, source_file: str | None = None) -> tuple[list[dict], list[dict]]:
    ext = cfg["extraction"]
    norm_cfg = cfg["normalization"]
    honorifics = norm_cfg.get("strip_honorifics", [])
    strip_chars = norm_cfg.get("strip_chars", "")

    raw_parties, raw_counsels = _collect_party_counsel_names(case)
    party_neg = _norm_set(raw_parties, honorifics, strip_chars)
    counsel_neg = _norm_set(raw_counsels, honorifics, strip_chars)

    transfer_pairs = []
    tc = ext.get("transfer_clues") or {}
    if tc.get("enabled"):
        transfer_pairs = mine_transfer_pairs(case, tc.get("patterns") or [], honorifics, strip_chars)

    mentions: list[dict] = []
    for source in ext.get("sources") or []:
        if source.get("enabled") is False:
            continue
        kind = source.get("kind")
        path = source.get("path") or ""
        if kind in {"string_or_null", "list_of_strings", "ner_span"} and path:
            mentions.extend(
                _extract_via_generic_path(
                    case, cfg, source, source_file, party_neg, counsel_neg
                )
            )

    # Attach co-mentions and transfer partners within case
    norms = [m["normalized_name"] for m in mentions]
    for m in mentions:
        m["co_mentions"] = sorted({n for n in norms if n != m["normalized_name"]})
        partners = set()
        for tp in transfer_pairs:
            if tp.get("from_norm") == m["normalized_name"] and tp.get("to_norm"):
                partners.add(tp["to_norm"])
            if tp.get("to_norm") == m["normalized_name"] and tp.get("from_norm"):
                partners.add(tp["from_norm"])
        m["transfer_partners"] = sorted(partners)

    return mentions, transfer_pairs


def extract_mentions(
    config_path: str,
    json_dir: str | None = None,
    limit: int | None = None,
    write: bool = True,
) -> list[dict]:
    cfg = load_config(config_path)
    if json_dir:
        files = sorted(Path(json_dir).glob("*.json"))
    else:
        glob_pat = cfg["io"]["json_glob"]
        files = sorted(resolve_path(cfg, glob_pat.replace("*.json", "")).glob("*.json"))
        # if glob includes *.json as path fragment
        if not files:
            parent = resolve_path(cfg, str(Path(glob_pat).parent))
            files = sorted(parent.glob("*.json"))

    if limit is not None:
        files = files[:limit]

    all_mentions: list[dict] = []
    all_transfers: list[dict] = []
    for fp in files:
        try:
            with open(fp, encoding="utf-8") as f:
                case = json.load(f)
        except Exception as e:
            print(f"skip {fp.name}: {e}")
            continue
        mentions, transfers = extract_from_case(case, cfg, source_file=fp.name)
        for t in transfers:
            t["ucid"] = case.get("ucid")
            t["source_file"] = fp.name
        all_mentions.extend(mentions)
        all_transfers.extend(transfers)

    # Name-validity gate (config-driven); quarantine with reasons — never silent drop
    quarantined: list[dict] = []
    nv = cfg.get("name_validity") or {}
    if nv.get("enabled"):
        from engine.name_validity import build_corpus_name_rescue

        honorifics = (cfg.get("normalization") or {}).get("strip_honorifics") or []
        strip_chars = (cfg.get("normalization") or {}).get("strip_chars") or ""
        fjc_surnames: set[str] = set()
        fjc_full: set[str] = set()
        wl = nv.get("whitelist") or {}
        if wl.get("use_fjc_surnames", True) or wl.get("use_fjc_full_names", True):
            fjc_path = resolve_path(cfg, "data/judges_fjc.csv")
            fjc_surnames, fjc_full = load_fjc_name_sets(fjc_path, honorifics, strip_chars)
            if not wl.get("use_fjc_surnames", True):
                fjc_surnames = set()
            if not wl.get("use_fjc_full_names", True):
                fjc_full = set()
        # A2 corpus rescue: tokens/surnames that appear in multi-token names in this pool
        corpus_surnames, corpus_tokens = build_corpus_name_rescue(
            [m.get("normalized_name") or "" for m in all_mentions]
        )
        kept: list[dict] = []
        for m in all_mentions:
            km, qm = gate_mention(
                m,
                cfg=cfg,
                fjc_surnames=fjc_surnames,
                fjc_full_names=fjc_full,
                corpus_surnames=corpus_surnames,
                corpus_tokens=corpus_tokens,
            )
            if km is not None:
                kept.append(km)
            if qm is not None:
                quarantined.append(qm)
        all_mentions = kept
        # LLM micro-pass: unique non-FJC / non-known-clean spans
        from engine.llm_name_validity import apply_llm_name_validity

        kept2, q_llm, llm_stats = apply_llm_name_validity(
            all_mentions,
            cfg=cfg,
            fjc_surnames=fjc_surnames,
            fjc_full_names=fjc_full,
        )
        if llm_stats.get("enabled"):
            all_mentions = kept2
            quarantined.extend(q_llm)
            print(
                f"LLM name-validity: candidates={llm_stats.get('unique_candidates')} "
                f"calls={llm_stats.get('llm_calls')} cache={llm_stats.get('cache_hits')} "
                f"valid={llm_stats.get('valid')} invalid={llm_stats.get('invalid')} "
                f"renamed={llm_stats.get('renamed')}",
                flush=True,
            )
        q_out = resolve_path(cfg, nv.get("quarantine_out") or "data/mentions/quarantine_name_validity.jsonl")
        write_quarantine(q_out, quarantined)
        print(f"Name-validity: kept={len(all_mentions)} quarantined={len(quarantined)} → {q_out}")

    # Second pass: strip docket prose that survived past the surname. Needs the
    # whole pool, because which tokens are prose is learned from the corpus.
    if (cfg.get("name_repair") or {}).get("enabled", True):
        from engine.name_repair import repair_mention_names

        rep = repair_mention_names(all_mentions, cfg)
        print(
            f"Name repair: mentions_repaired={rep['mentions_repaired']} "
            f"distinct={rep['distinct_repairs']}",
            flush=True,
        )

    # Fill profile strings (missing keys → empty — firms templates use extra fields)
    tmpl = (cfg.get("profile_template") or "").replace("\n", " ").strip()

    class _Safe(dict):
        def __missing__(self, key: str) -> str:
            return ""

    for m in all_mentions:
        m["profile"] = tmpl.format_map(
            _Safe(
                {
                    "normalized_name": m.get("normalized_name"),
                    "presentable_name": m.get("presentable_name"),
                    "role": m.get("role"),
                    "court": m.get("court"),
                    "case_type": m.get("case_type"),
                    "ucid": m.get("ucid"),
                    "year": m.get("year"),
                    "extraction_method": m.get("extraction_method"),
                    "prefix_category": m.get("prefix_category"),
                    "party_name": m.get("party_name"),
                    "co_mentions": ", ".join(m.get("co_mentions") or []),
                    "office_class": m.get("office_class"),
                    "office_subclass": m.get("office_subclass"),
                    "domain": m.get("domain"),
                    "phone": m.get("phone"),
                    "address": (m.get("address") or "").replace("\n", " "),
                }
            )
        )

    if write:
        out = resolve_path(cfg, cfg["io"]["mentions_out"])
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            for m in all_mentions:
                f.write(json.dumps(m, ensure_ascii=False) + "\n")
        t_out = resolve_path(cfg, "data/mentions/transfer_clues.jsonl")
        with open(t_out, "w", encoding="utf-8") as f:
            for t in all_transfers:
                f.write(json.dumps(t, ensure_ascii=False) + "\n")
        print(f"Wrote {len(all_mentions)} mentions → {out}")
        print(f"Wrote {len(all_transfers)} transfer clues → {t_out}")

    return all_mentions


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/judges.yaml")
    ap.add_argument("--json-dir", default=None)
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()
    extract_mentions(args.config, json_dir=args.json_dir, limit=args.limit)
