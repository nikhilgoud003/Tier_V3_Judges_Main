#!/usr/bin/env python3
"""Compare two Phase C runs (e.g. qwen2.5:7b vs qwen2.5:14b).

Matches Tier3-adjudicated ambiguous-band pairs across runs on the
model-independent cache key (court | sorted normalized names | roles) and
reports decision disagreements plus confidence-bucket shifts.

Usage:
  python scripts/compare_runs.py RUN_A RUN_B [-o OUT_DIR]
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

TIER3_PREFIX = "tier3.ollama"
BUCKETS = [(0, 59), (60, 79), (80, 89), (90, 100)]


def bucket(conf: int | None) -> str:
    if conf is None:
        return "none"
    for lo, hi in BUCKETS:
        if lo <= conf <= hi:
            return f"{lo}-{hi}"
    return "out_of_range"


def load_journal(run_dir: Path) -> list[dict]:
    for name in ("decisions.jsonl", "decisions_cascade_only.jsonl"):
        p = run_dir / "decisions" / name
        if p.exists() and p.stat().st_size > 0:
            return [json.loads(l) for l in p.open() if l.strip()]
    raise FileNotFoundError(f"No decisions journal under {run_dir}")


def pair_key(row: dict, by_id: dict[str, dict], mode: str) -> str | None:
    """Key a Tier3 row for cross-run matching.

    ``mention`` keys on the mention-id pair, which is exact but assumes both
    runs extracted from the same inputs. ``name`` keys on court + normalized
    name pair, which survives differing mention ids at coarser granularity.
    """
    a_id, b_id = row.get("mention_id_a"), row.get("mention_id_b")
    if mode == "mention":
        if not a_id or not b_id:
            return None
        return "|".join(sorted([a_id, b_id]))
    if row.get("cache_key"):
        return str(row["cache_key"])
    a, b = by_id.get(a_id or ""), by_id.get(b_id or "")
    if not a or not b:
        return None
    na, nb = sorted([a.get("normalized_name") or "", b.get("normalized_name") or ""])
    court = a.get("court") or b.get("court") or ""
    return f"{court}|{na}|{nb}"


def load_mentions(run_dir: Path) -> dict[str, dict]:
    p = run_dir / "mentions" / "judges_mentions.jsonl"
    if not p.exists():
        return {}
    out = {}
    for line in p.open():
        m = json.loads(line)
        out[m["mention_id"]] = m
    return out


def index_tier3(run_dir: Path, mode: str) -> tuple[dict[str, dict], dict]:
    rows = load_journal(run_dir)
    by_id = load_mentions(run_dir)
    idx: dict[str, dict] = {}
    model = None
    for r in rows:
        method = str(r.get("method") or "")
        if not method.startswith(TIER3_PREFIX):
            continue
        model = model or r.get("model")
        k = pair_key(r, by_id, mode)
        if not k:
            continue
        idx[k] = r
    meta = {
        "run": str(run_dir),
        "model": model,
        "tier3_rows": len(idx),
        "name_gate": sum(1 for r in rows if r.get("method") == "name_gate"),
        "tier3_errors": sum(1 for r in rows if r.get("decision") == "TIER3_ERROR"),
        "decisions_total": len(rows),
    }
    return idx, meta


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_a")
    ap.add_argument("run_b")
    ap.add_argument("-o", "--out-dir", default=None)
    args = ap.parse_args()

    ra, rb = Path(args.run_a), Path(args.run_b)
    out_dir = Path(args.out_dir) if args.out_dir else rb / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Mention ids are content hashes, so identical inputs give identical ids.
    # Fall back to name-pair keying if the two runs barely overlap that way.
    mode = "mention"
    ia, ma = index_tier3(ra, mode)
    ib, mb = index_tier3(rb, mode)
    overlap = len(set(ia) & set(ib))
    if overlap < 0.5 * min(len(ia), len(ib)):
        print(f"mention-id overlap only {overlap}; falling back to name-pair keying")
        mode = "name"
        ia, ma = index_tier3(ra, mode)
        ib, mb = index_tier3(rb, mode)

    common = sorted(set(ia) & set(ib))
    only_a = sorted(set(ia) - set(ib))
    only_b = sorted(set(ib) - set(ia))

    names_b = load_mentions(rb) or load_mentions(ra)

    def label(row: dict) -> str:
        a = names_b.get(row.get("mention_id_a") or "", {})
        b = names_b.get(row.get("mention_id_b") or "", {})
        na = a.get("normalized_name") or row.get("mention_id_a")
        nb = b.get("normalized_name") or row.get("mention_id_b")
        court = a.get("court") or b.get("court") or "?"
        return f"{na} <-> {nb} [{court}]"

    agree = 0
    disagreements: list[dict] = []
    matrix: Counter = Counter()
    bucket_shift: Counter = Counter()

    for k in common:
        da, db = ia[k], ib[k]
        deca = (da.get("decision") or "").upper()
        decb = (db.get("decision") or "").upper()
        ca, cb = da.get("confidence"), db.get("confidence")
        matrix[(deca, decb)] += 1
        bucket_shift[(bucket(ca), bucket(cb))] += 1
        if deca == decb:
            agree += 1
            if bucket(ca) != bucket(cb):
                disagreements.append(
                    {
                        "pair_key": k,
                        "pair": label(db),
                        "type": "confidence_bucket_only",
                        "a": {"decision": deca, "confidence": ca, "bucket": bucket(ca)},
                        "b": {"decision": decb, "confidence": cb, "bucket": bucket(cb)},
                    }
                )
        else:
            disagreements.append(
                {
                    "pair_key": k,
                    "pair": label(db),
                    "type": "decision",
                    "a": {"decision": deca, "confidence": ca, "rationale": (da.get("rationale") or "")[:200]},
                    "b": {"decision": decb, "confidence": cb, "rationale": (db.get("rationale") or "")[:200]},
                }
            )

    dec_only = [d for d in disagreements if d["type"] == "decision"]
    conf_only = [d for d in disagreements if d["type"] == "confidence_bucket_only"]

    report = {
        "pair_key_mode": mode,
        "run_a": ma,
        "run_b": mb,
        "common_pairs": len(common),
        "only_in_a": len(only_a),
        "only_in_b": len(only_b),
        "decision_agreement": agree,
        "decision_agreement_pct": round(100.0 * agree / max(1, len(common)), 2),
        "decision_disagreements": len(dec_only),
        "confidence_bucket_only_shifts": len(conf_only),
        "decision_matrix": {f"{a}->{b}": n for (a, b), n in matrix.most_common()},
        "bucket_matrix": {f"{a}->{b}": n for (a, b), n in bucket_shift.most_common()},
    }

    (out_dir / "compare_runs.json").write_text(
        json.dumps({"summary": report, "disagreements": disagreements}, indent=2)
    )

    md = ["# Run comparison — Tier3 ambiguous-band pairs", ""]
    md.append(f"- **A:** `{ma['model']}` — `{ma['run']}`")
    md.append(f"- **B:** `{mb['model']}` — `{mb['run']}`")
    md.append("")
    md.append("| Metric | Value |")
    md.append("|--------|------:|")
    md.append(f"| Common adjudicated pairs | {len(common)} |")
    md.append(f"| Only in A | {len(only_a)} |")
    md.append(f"| Only in B | {len(only_b)} |")
    md.append(f"| Decision agreement | {agree} ({report['decision_agreement_pct']}%) |")
    md.append(f"| Decision disagreements | {len(dec_only)} |")
    md.append(f"| Same decision, different confidence bucket | {len(conf_only)} |")
    md.append("")
    md.append("## Decision matrix (A → B)")
    md.append("")
    md.append("| A | B | Count |")
    md.append("|---|---|------:|")
    for (a, b), n in matrix.most_common():
        md.append(f"| {a} | {b} | {n} |")
    md.append("")
    md.append("## Decision disagreements (up to 40)")
    md.append("")
    for d in dec_only[:40]:
        md.append(
            f"- `{d['pair']}` — A: **{d['a']['decision']}** ({d['a']['confidence']}) "
            f"vs B: **{d['b']['decision']}** ({d['b']['confidence']})"
        )
    (out_dir / "compare_runs.md").write_text("\n".join(md) + "\n")

    print(json.dumps(report, indent=2))
    print("Wrote", out_dir / "compare_runs.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
