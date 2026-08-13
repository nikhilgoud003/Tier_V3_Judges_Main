#!/usr/bin/env python3
"""Hash + field diff: walker extract vs last known-good judges mentions."""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CORE_KEYS = (
    "mention_id",
    "raw_name",
    "normalized_name",
    "presentable_name",
    "surname",
    "token_count",
    "role",
    "docket_source",
    "extraction_method",
    "ucid",
    "court",
    "case_id",
    "case_type",
    "party_enum",
    "party_name",
    "party_role",
    "pacer_id",
    "judge_enum",
    "docket_index",
    "prefix_category",
    "office_name",
)


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.open(encoding="utf-8") if l.strip()]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def core_record(m: dict) -> dict:
    return {k: m.get(k) for k in CORE_KEYS}


def main() -> int:
    gold = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/runs/judges_pilot_recall_fix/mentions/judges_mentions.jsonl"
    new = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "data/runs/judges_walker_regression/mentions/judges_mentions.jsonl"
    out_dir = Path(sys.argv[3]) if len(sys.argv) > 3 else new.parent.parent / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)

    gold_rows = load_jsonl(gold)
    new_rows = load_jsonl(new)
    gold_by = {m["mention_id"]: m for m in gold_rows}
    new_by = {m["mention_id"]: m for m in new_rows}

    only_gold = sorted(set(gold_by) - set(new_by))
    only_new = sorted(set(new_by) - set(gold_by))
    shared = sorted(set(gold_by) & set(new_by))

    field_mismatches: list[dict] = []
    mismatch_fields: Counter[str] = Counter()
    for mid in shared:
        a, b = core_record(gold_by[mid]), core_record(new_by[mid])
        diffs = {k: {"gold": a[k], "new": b[k]} for k in CORE_KEYS if a[k] != b[k]}
        if diffs:
            field_mismatches.append({"mention_id": mid, "diffs": diffs})
            mismatch_fields.update(diffs.keys())

    # Canonical byte compare (sorted mention_id, core keys only)
    def canon_bytes(rows: list[dict]) -> bytes:
        recs = [core_record(m) for m in rows]
        recs.sort(key=lambda r: r.get("mention_id") or "")
        return ("\n".join(json.dumps(r, sort_keys=True, ensure_ascii=False) for r in recs) + "\n").encode()

    g_canon = canon_bytes(gold_rows)
    n_canon = canon_bytes(new_rows)

    report = {
        "gold_path": str(gold),
        "new_path": str(new),
        "gold_n": len(gold_rows),
        "new_n": len(new_rows),
        "gold_sha256": sha256_file(gold),
        "new_sha256": sha256_file(new),
        "raw_bytes_identical": gold.read_bytes() == new.read_bytes(),
        "gold_bytes": gold.stat().st_size,
        "new_bytes": new.stat().st_size,
        "canonical_core_sha256_gold": hashlib.sha256(g_canon).hexdigest(),
        "canonical_core_sha256_new": hashlib.sha256(n_canon).hexdigest(),
        "canonical_core_identical": g_canon == n_canon,
        "mention_id_only_in_gold": len(only_gold),
        "mention_id_only_in_new": len(only_new),
        "mention_id_only_in_gold_examples": only_gold[:20],
        "mention_id_only_in_new_examples": only_new[:20],
        "shared_mention_ids": len(shared),
        "shared_core_field_mismatches": len(field_mismatches),
        "mismatch_fields": dict(mismatch_fields),
        "mismatch_examples": field_mismatches[:20],
        "pass": (
            len(gold_rows) == len(new_rows)
            and not only_gold
            and not only_new
            and not field_mismatches
        ),
    }
    out = out_dir / "walker_mentions_diff.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in report if k != "mismatch_examples"}, indent=2))
    print("Wrote", out)
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
