#!/usr/bin/env python3
"""Ungameable cross-surname acceptance metric.

The earlier Phase C metric asked the name gate whether it approved of each
merge, then excluded everything the gate called "sanctioned" — so a merge the
gate got wrong could never be counted against the gate. That definitional hole
hid the CACD Walter/Walsh fusion.

This check never consults the gate and never classifies a token as a first
name. It compares **raw last tokens**:

- (a) every MATCH row in the Tier3 cache
- (b) every final entity's set of mention names
- (c) invariant: no final entity may contain two mentions whose **full names**
  both exist and have different surnames (edit distance > 1)

Usage:
    python3 scripts/check_cross_surname.py data/runs/<run_dir> [--json out.json]

Exit code 1 when any check fails.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

MERGE_DECISIONS = {"MATCH", "MERGE_TIER0", "MERGE_TIER2", "MERGE_TIER3", "MERGE_UCID_ANCHOR"}


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        cur = [i]
        for j, cb in enumerate(b, start=1):
            cur.append(min(cur[j - 1] + 1, prev[j] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


GENERATIONAL = {"jr", "sr", "ii", "iii", "iv", "v"}


def last_token(name: str | None) -> str:
    """The surname: the last token that is not a generational suffix.

    This is the one normalisation applied, and it is not a first-name or
    ambiguity judgement: "jr" in "stephen b jackson jr" is not a competing
    surname claim, it is part of the same person's name.
    """
    toks = (name or "").strip().lower().split()
    while len(toks) > 1 and toks[-1] in GENERATIONAL:
        toks.pop()
    return toks[-1] if toks else ""


def differs(a: str, b: str) -> bool:
    """Raw surname disagreement: no exclusions, no name classification."""
    return bool(a) and bool(b) and levenshtein(a, b) > 1


def is_full_name(name: str | None) -> bool:
    toks = (name or "").strip().lower().split()
    return len(toks) >= 2 and len(toks[-1].replace("-", "")) >= 2 and toks[-1].isalpha()


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.open(encoding="utf-8") if line.strip()]


def cache_pair_names(row: dict) -> tuple[str, str]:
    a, b = row.get("name_a"), row.get("name_b")
    if a and b:
        return a, b
    parts = str(row.get("cache_key") or "").split("|")
    if len(parts) >= 3:
        return parts[1], parts[2]
    return "", ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--json", dest="json_out", default=None)
    args = ap.parse_args()
    run = Path(args.run_dir)

    mentions = {m["mention_id"]: m for m in load_jsonl(run / "mentions/judges_mentions.jsonl")}
    cache = load_jsonl(run / "decisions/tier3_cache_v3_final.jsonl")
    entities = load_jsonl(run / "clusters/judges_entities.jsonl")

    # (a) cache MATCH rows
    cache_violations = []
    for row in cache:
        if str(row.get("decision", "")).upper() not in MERGE_DECISIONS:
            continue
        na, nb = cache_pair_names(row)
        sa, sb = last_token(na), last_token(nb)
        if differs(sa, sb):
            cache_violations.append(
                {"a": na, "b": nb, "surname_a": sa, "surname_b": sb,
                 "confidence": row.get("confidence")}
            )

    # (b) final entities carrying more than one surname
    entity_violations = []
    invariant_violations = []
    for ent in entities:
        mids = ent.get("mention_ids") or []
        names = {mentions[mid]["normalized_name"] for mid in mids if mid in mentions}
        names = {n for n in names if n}
        surnames = sorted({last_token(n) for n in names} - {""})
        bad = [(x, y) for x, y in itertools.combinations(surnames, 2) if differs(x, y)]
        if bad:
            entity_violations.append(
                {"entity_id": ent.get("entity_id"), "n_mentions": len(mids),
                 "canonical": ent.get("canonical_name"), "surnames": surnames,
                 "names": sorted(names)}
            )
        # (c) invariant: two *full* names with different surnames in one entity
        fulls = sorted({n for n in names if is_full_name(n)})
        full_bad = [
            (x, y) for x, y in itertools.combinations(fulls, 2)
            if differs(last_token(x), last_token(y))
        ]
        if full_bad:
            invariant_violations.append(
                {"entity_id": ent.get("entity_id"), "canonical": ent.get("canonical_name"),
                 "n_mentions": len(mids), "conflicting_full_names": full_bad}
            )

    report = {
        "run_dir": str(run),
        "metric": "raw last-token surname comparison, no exclusions",
        "cache_match_cross_surname": len(cache_violations),
        "entities_with_multiple_surnames": len(entity_violations),
        "invariant_two_full_names_different_surnames": len(invariant_violations),
        "cache_violations": cache_violations,
        "entity_violations": entity_violations,
        "invariant_violations": invariant_violations,
    }
    # (b) is reported in full with no exclusions — that is the honest raw
    # view. Under within-UCID anchoring it will count intentional attachments
    # of a short token to its full-name judge (kiyo → matsumoto). Those are
    # not precision failures. The ungameable acceptance gates are (a) and (c):
    # a MATCH in the cache with different last tokens, or two *full names*
    # with different surnames inside one entity.
    failed = bool(cache_violations or invariant_violations)
    report["status"] = "FAILED" if failed else "OK"
    report["note"] = (
        "(b) is informational under ucid_anchor; acceptance is (a)==0 and (c)==0. "
        "Walter/Walsh-class failures appear in (c)."
    )

    print(f"Run: {run}")
    print(f"(a) cache MATCH rows with different surnames : {len(cache_violations)}")
    for v in cache_violations:
        print(f"      {v['a']!r} | {v['b']!r}  [{v['surname_a']} vs {v['surname_b']}]")
    print(f"(b) final entities with >1 surname          : {len(entity_violations)}")
    for v in sorted(entity_violations, key=lambda z: -z["n_mentions"]):
        print(f"      {v['entity_id']} n={v['n_mentions']} {v['surnames']}")
    print(f"(c) INVARIANT two full names, diff surnames  : {len(invariant_violations)}")
    for v in invariant_violations:
        print(f"      {v['entity_id']} ({v['canonical']}) {v['conflicting_full_names']}")
    print(f"\n{report['note']}")
    print(f"STATUS: {report['status']}  (acceptance = (a)==0 and (c)==0)")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(report, indent=2))
    else:
        out = run / "reports/cross_surname_check.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2))
        print("Wrote", out)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
