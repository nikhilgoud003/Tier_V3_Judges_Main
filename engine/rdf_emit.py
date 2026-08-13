"""Emit RDF triples using SCALES PACER vocabulary (+ V3 provenance + SKOS names)."""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import quote

from .config_loader import resolve_path

PACER = "http://scales-kg.org/pacer#"
PACER_ID = "http://scales-kg.org/id/"
SKOS = "http://www.w3.org/2004/02/skos/core#"
DCT = "http://purl.org/dc/terms/"


def _lit(s: Any) -> str:
    if s is None:
        return '""'
    text = str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return f'"{text}"'


def _uri(kind: str, key: str) -> str:
    return f"<{PACER_ID}{kind}/{quote(str(key), safe='')}>"


_DATE = re.compile(r"(19|20)\d{2}[-/]\d{1,2}[-/]\d{1,2}")


def _iso_date(raw: str | None) -> str | None:
    """Best-effort ISO date from PACER filing/terminating strings."""
    if not raw:
        return None
    s = str(raw).strip()
    # MM/DD/YYYY
    m = re.match(r"(\d{1,2})/(\d{1,2})/((?:19|20)\d{2})", s)
    if m:
        mo, d, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return f"{y:04d}-{mo:02d}-{d:02d}"
    m = _DATE.search(s.replace("/", "-"))
    if m:
        return m.group(0).replace("/", "-")
    return None


def _name_forms_for_entity(
    e: dict, by_id: dict[str, dict]
) -> dict[str, dict[str, str | None]]:
    """Map distinct mention name-forms → {valid_from, valid_to} from case dates."""
    forms: dict[str, dict[str, str | None]] = {}
    for mid in e.get("mention_ids") or []:
        m = by_id.get(mid) or {}
        # Prefer presentable (display) then normalized
        label = (m.get("presentable_name") or m.get("normalized_name") or "").strip()
        if not label:
            continue
        key = label
        dates = [
            _iso_date(m.get("filing_date")),
            _iso_date(m.get("terminating_date")),
        ]
        dates = [d for d in dates if d]
        cur = forms.setdefault(key, {"valid_from": None, "valid_to": None})
        if dates:
            lo, hi = min(dates), max(dates)
            if cur["valid_from"] is None or lo < cur["valid_from"]:
                cur["valid_from"] = lo
            if cur["valid_to"] is None or hi > cur["valid_to"]:
                cur["valid_to"] = hi
    return forms


def emit_ttl(
    entities: list[dict],
    mentions: list[dict],
    decisions_path: str | Path,
    cfg: dict,
    out_path: str | None = None,
) -> Path:
    rdf_cfg = cfg.get("rdf") or {}
    graph = rdf_cfg.get("graph_uri", "http://scales-kg.org/graph/tier_v3_judges")
    # Config-driven entity typing (judges default; firms override in YAML)
    entity_class = rdf_cfg.get("entity_class") or "Judge"
    entity_id_kind = rdf_cfg.get("entity_id_kind") or "judge"
    mention_class = rdf_cfg.get("mention_class") or "JudgeMention"
    id_predicate = rdf_cfg.get("id_predicate") or "hasSJID"
    out = resolve_path(cfg, out_path or cfg["io"]["rdf_out"])
    out.parent.mkdir(parents=True, exist_ok=True)

    by_id = {m["mention_id"]: m for m in mentions}
    mention_to_sjid = {}
    for e in entities:
        for mid in e.get("mention_ids") or []:
            mention_to_sjid[mid] = e["sjid"]

    lines = [
        f"@prefix pacer: <{PACER}> .",
        f"@prefix skos: <{SKOS}> .",
        f"@prefix dct: <{DCT}> .",
        "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .",
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
        "",
        f"# Graph: {graph}",
        f"# Entity class: pacer:{entity_class} (config-driven)",
        "# SKOS name assertions: prefLabel=canonical; altLabel=mention forms with validity intervals.",
        "",
    ]

    for e in entities:
        juri = _uri(entity_id_kind, e["sjid"])
        canon = e.get("canonical_name") or e.get("normalized_name") or ""
        lines.append(f"{juri} rdf:type pacer:{entity_class} ;")
        lines.append(f"  pacer:hasName {_lit(canon)} ;")
        lines.append(f"  skos:prefLabel {_lit(canon)} ;")
        lines.append(f"  pacer:{id_predicate} {_lit(e.get('sjid'))} .")
        for court in e.get("courts") or []:
            lines.append(f"{juri} pacer:hasCode {_lit(court)} .")
        for nid in e.get("fjc_nids") or []:
            lines.append(f"{juri} pacer:hasFjcNid {_lit(nid)} .")
        # Firm contact keys when present on member mentions
        domains = sorted({(by_id.get(mid) or {}).get("domain") for mid in (e.get("mention_ids") or []) if (by_id.get(mid) or {}).get("domain")})
        for dom in domains:
            lines.append(f"{juri} pacer:hasDomain {_lit(dom)} .")

        forms = _name_forms_for_entity(e, by_id)
        pref_l = (canon or "").strip().lower()
        for i, (label, span) in enumerate(sorted(forms.items())):
            if label.strip().lower() == pref_l:
                # Validity on the preferred form (rebrand hook even when only one name)
                if span.get("valid_from") or span.get("valid_to"):
                    auri = _uri("alias", f"{e['sjid']}_pref_{i}")
                    lines.append(f"{auri} rdf:type pacer:NameAssertion ;")
                    lines.append(f"  skos:prefLabel {_lit(label)} ;")
                    if span.get("valid_from"):
                        lines.append(f"  dct:valid {_lit(span['valid_from'])}^^xsd:date ;")
                        lines.append(f"  pacer:aliasValidFrom {_lit(span['valid_from'])}^^xsd:date ;")
                    if span.get("valid_to"):
                        lines.append(f"  pacer:aliasValidTo {_lit(span['valid_to'])}^^xsd:date ;")
                    lines.append(f"  pacer:assertsNameFor {juri} .")
                continue
            # Distinct alt form
            lines.append(f"{juri} skos:altLabel {_lit(label)} .")
            auri = _uri("alias", f"{e['sjid']}_alt_{i}")
            lines.append(f"{auri} rdf:type pacer:NameAssertion ;")
            lines.append(f"  skos:altLabel {_lit(label)} ;")
            if span.get("valid_from"):
                lines.append(f"  pacer:aliasValidFrom {_lit(span['valid_from'])}^^xsd:date ;")
            if span.get("valid_to"):
                lines.append(f"  pacer:aliasValidTo {_lit(span['valid_to'])}^^xsd:date ;")
            lines.append(f"  pacer:assertsNameFor {juri} .")
        lines.append("")

    for m in mentions:
        muri = _uri("mention", m["mention_id"])
        curi = _uri("case", m.get("ucid") or m.get("case_id") or "unknown")
        lines.append(f"{curi} rdf:type pacer:Case ;")
        lines.append(f"  pacer:hasUcid {_lit(m.get('ucid'))} ;")
        lines.append(f"  pacer:hasCaseType {_lit(m.get('case_type'))} .")
        lines.append(f"{muri} rdf:type pacer:{mention_class} ;")
        lines.append(f"  pacer:hasName {_lit(m.get('presentable_name'))} ;")
        lines.append(f"  pacer:mentionsIn {curi} .")
        sjid = mention_to_sjid.get(m["mention_id"])
        if sjid:
            lines.append(f"{muri} pacer:resolvedTo {_uri(entity_id_kind, sjid)} .")
            role = m.get("role")
            if entity_class == "Judge":
                if role == "assigned":
                    lines.append(f"{curi} pacer:assignedJudge {_uri(entity_id_kind, sjid)} .")
                elif role == "referred":
                    lines.append(f"{curi} pacer:referredTo {_uri(entity_id_kind, sjid)} .")
            elif role == "office":
                lines.append(f"{curi} pacer:hasCounselOffice {_uri(entity_id_kind, sjid)} .")
        lines.append("")

    # Decisions
    dpath = Path(decisions_path)
    if dpath.exists():
        import json

        for line in dpath.open(encoding="utf-8"):
            if not line.strip():
                continue
            d = json.loads(line)
            duri = _uri("resolution", d.get("decision_id", "unknown"))
            lines.append(f"{duri} rdf:type pacer:ResolutionDecision ;")
            lines.append(f"  pacer:hasMethod {_lit(d.get('method'))} ;")
            lines.append(f"  pacer:hasConfidence {_lit(d.get('confidence'))} ;")
            lines.append(f"  pacer:hasDecision {_lit(d.get('decision'))} ;")
            lines.append(f"  pacer:hasRationale {_lit(d.get('rationale'))} .")
            if d.get("mention_id_a"):
                lines.append(f"{duri} pacer:from {_uri('mention', d['mention_id_a'])} .")
            if d.get("mention_id_b"):
                lines.append(f"{duri} pacer:to {_uri('mention', d['mention_id_b'])} .")
            lines.append("")

    out.write_text("\n".join(lines), encoding="utf-8")
    return out
