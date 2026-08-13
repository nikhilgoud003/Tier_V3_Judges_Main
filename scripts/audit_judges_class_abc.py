#!/usr/bin/env python3
"""3-class audit for judges entity JSONL (Class A/B/C).

Class A: not a judge (procedural / fragment / possessive boilerplate)
Class B: real judge + glued code/lexeme → under-merge vs clean sibling
Class C: resolved when Class B groups == 0 after re-merge

Exit 0 only if Class A == 0 and Class B == 0.
"""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

STOP_SUR = {
    "trial", "rules", "modified", "continued", "until", "further", "page", "web",
    "website", "decision", "advises", "schedules", "individual", "plea", "settlement",
    "practices", "ruling", "recommended", "docket", "files", "letter", "issued",
    "hearing", "order", "motion", "conference", "status", "case", "matter", "found",
    "located", "compliance", "needed", "interpreter", "guilty", "take",
}
PAREN_JUNK = re.compile(r"\.\(|\)\(")
POSSESSIVE = re.compile(r"(?i)'s\b|['']s\b")


def load_ents(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.open() if l.strip()]


def class_a(e: dict) -> bool:
    n = (e.get("normalized_name") or "").lower()
    c = (e.get("canonical_name") or "")
    toks = n.split()
    if not toks:
        return True
    if any(t in STOP_SUR for t in toks):
        # allow English middle names like "page" only when well-formed 3-token person
        if not (len(toks) >= 3 and toks[1] == "page" and "page" in toks and "web" not in toks):
            if set(toks) & (STOP_SUR - {"page"}):
                return True
            if "page" in toks and len(toks) == 2:
                return True
    if POSSESSIVE.search(c):
        return True
    if re.search(
        r"(?i)\b(trial rules|web page|website|individual rules|plea|modified|"
        r"continued until|further|interpreter needed|guilty plea|take plea)\b",
        c + " " + n,
    ):
        return True
    if re.match(r"(?i)^(is\s+)?continued\b|^guilty\b|^take plea\b|^interpreter\b", c):
        return True
    return False


def base_name(n: str) -> str:
    toks = n.lower().split()
    while toks and toks[-1] in STOP_SUR | {"de", "js", "er", "tg", "kw", "ajn", "see", "dtd", "ca", "am", "gk", "rls", "bbb", "mrf", "svc", "lrc", "swt", "tlf", "ats", "kim"}:
        toks.pop()
    if toks and len(toks[-1]) >= 5 and toks[-1] in {"cdomadi", "singletary", "pomerantz", "siegert", "mckenzie"}:
        toks.pop()
    return " ".join(toks)


def main() -> int:
    run = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/runs/judges_clean_v2"
    ents_path = run / "clusters" / "judges_entities.jsonl"
    ents = load_ents(ents_path)

    a_hits = [e for e in ents if class_a(e) or PAREN_JUNK.search(e.get("canonical_name") or "")]
    # Refine: paren in canonical is Class B pollution if base looks like a person
    a_only = []
    b_polluted = []
    for e in ents:
        c = e.get("canonical_name") or ""
        n = (e.get("normalized_name") or "").lower()
        if class_a(e) and not PAREN_JUNK.search(c):
            # exclude denise page hood style
            if n == "denise page hood" or (len(n.split()) == 3 and n.split()[1] == "page"):
                continue
            a_only.append(e)
        if PAREN_JUNK.search(c) or re.search(r"(?i)\([a-z]", c):
            b_polluted.append(e)
        # trailing code still in normalized
        toks = n.split()
        if len(toks) >= 3 and len(toks[-1]) <= 3 and toks[-1] not in {"jr", "sr", "ii", "iii", "iv"}:
            if toks[-1] in {"de", "js", "er", "tg", "kw", "ajn", "dtd", "see", "ca", "am", "gk", "rls", "bbb", "mrf", "svc", "lrc", "swt", "tlf", "ats"}:
                b_polluted.append(e)
        if len(toks) >= 3 and toks[-1] in {"cdomadi", "modified", "plea", "trial", "rules"}:
            b_polluted.append(e)

    # Class B under-merge groups
    groups = defaultdict(list)
    for e in ents:
        n = (e.get("normalized_name") or "").lower()
        if len(n.split()) < 2:
            continue
        key = (base_name(n), tuple(e.get("courts") or []))
        groups[key].append(e)
    b_groups = []
    for k, g in groups.items():
        norms = sorted({(e.get("normalized_name") or "").lower() for e in g})
        if len(g) > 1 and len(norms) > 1:
            b_groups.append((k, norms, [e["entity_id"] for e in g]))

    # Also count polluted singles as Class B unresolved
    b_ids = {e["entity_id"] for e in b_polluted}
    for _, _, ids in b_groups:
        b_ids.update(ids)

    print(f"run={run}")
    print(f"entities={len(ents)}")
    print(f"Class A (not judges)={len(a_only)}")
    for e in a_only[:30]:
        print(f"  A {e['entity_id']}: {e.get('canonical_name')!r} / {e.get('normalized_name')!r}")
    print(f"Class B polluted or split entities={len(b_ids)} groups={len(b_groups)}")
    for k, norms, ids in b_groups[:20]:
        print(f"  B {k[0]} {k[1]} -> {norms} {ids}")
    for e in b_polluted[:20]:
        if e["entity_id"] not in {i for _, _, ids in b_groups for i in ids}:
            print(f"  B-polluted {e['entity_id']}: {e.get('canonical_name')!r} / {e.get('normalized_name')!r}")

    class_c_resolved = len(b_groups) == 0 and len(b_polluted) == 0
    print(f"Class C resolved={class_c_resolved}")
    out = {
        "entities": len(ents),
        "class_a": len(a_only),
        "class_b_groups": len(b_groups),
        "class_b_entities": len(b_ids),
        "class_c_resolved": class_c_resolved,
        "pass": len(a_only) == 0 and class_c_resolved,
    }
    out_path = run / "reports" / "class_abc_audit.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))
    return 0 if out["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
