#!/usr/bin/env python3
"""Empirically flag distinct mention names that look like dictionary/docket words.

Writes data/reports/name_validity_flagged_candidates.md|json for human review
BEFORE enabling configs/judges.yaml name_validity.enabled.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.config_loader import load_config
from engine.name_validity import DEFAULT_PROCEDURAL_STOPWORDS, classify_name_validity, load_fjc_name_sets


def main() -> int:
    cfg = load_config(ROOT / "configs/judges.yaml")
    honorifics = (cfg.get("normalization") or {}).get("strip_honorifics") or []
    strip_chars = (cfg.get("normalization") or {}).get("strip_chars") or ""
    fjc_s, fjc_f = load_fjc_name_sets(ROOT / "data/judges_fjc.csv", honorifics, strip_chars)

    # Prefer current mentions file (may be pre- or post-regex-fix)
    ment_path = ROOT / "data/mentions/judges_mentions.jsonl"
    names = Counter()
    examples: dict[str, dict] = {}
    for line in ment_path.open(encoding="utf-8"):
        m = json.loads(line)
        nn = (m.get("normalized_name") or "").strip().lower()
        if not nn:
            continue
        names[nn] += 1
        if nn not in examples:
            examples[nn] = m

    flagged = []
    for nn, cnt in names.most_common():
        ok, reasons = classify_name_validity(
            nn, stopwords=DEFAULT_PROCEDURAL_STOPWORDS, fjc_surnames=fjc_s, fjc_full_names=fjc_f
        )
        # Flag anything that would quarantine OR that has dictionary-ish tokens even if whitelisted
        dict_tokens = [t for t in nn.split() if t in DEFAULT_PROCEDURAL_STOPWORDS]
        trunc = len(nn.split()) == 2 and len(nn.split()[1].rstrip(".")) == 1
        if (not ok) or dict_tokens or trunc:
            flagged.append(
                {
                    "normalized_name": nn,
                    "n_mentions": cnt,
                    "would_quarantine": not ok,
                    "reasons": reasons,
                    "dict_or_docket_tokens": dict_tokens,
                    "single_char_second_token": trunc,
                    "example_raw": examples[nn].get("raw_name"),
                    "example_source": examples[nn].get("docket_source"),
                    "example_method": examples[nn].get("prefix_category")
                    or examples[nn].get("extraction_method"),
                    "example_ucid": examples[nn].get("ucid"),
                }
            )

    reports = ROOT / "data/reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "name_validity_flagged_candidates.json").write_text(
        json.dumps(
            {
                "n_distinct_names": len(names),
                "n_flagged": len(flagged),
                "n_would_quarantine": sum(1 for f in flagged if f["would_quarantine"]),
                "stopword_list_size": len(DEFAULT_PROCEDURAL_STOPWORDS),
                "stopwords_sorted": sorted(DEFAULT_PROCEDURAL_STOPWORDS),
                "flagged": flagged,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    by_reason: Counter = Counter()
    for f in flagged:
        if f["would_quarantine"]:
            for r in f["reasons"]:
                by_reason[r.split(":")[0]] += 1

    lines = [
        "# Name-validity flagged candidates (REVIEW BEFORE ENABLE)",
        "",
        f"Source: `{ment_path}`",
        f"Distinct names: **{len(names)}** | Flagged: **{len(flagged)}** | "
        f"Would quarantine: **{sum(1 for f in flagged if f['would_quarantine'])}**",
        "",
        "## Stopword / docket-vocabulary list (proposed)",
        "",
        "```",
        " ".join(sorted(DEFAULT_PROCEDURAL_STOPWORDS)),
        "```",
        "",
        f"Size: {len(DEFAULT_PROCEDURAL_STOPWORDS)}",
        "",
        "## Quarantine reason counts (among would-quarantine)",
        "",
        "| Reason | Count |",
        "|--------|------:|",
    ]
    for r, c in by_reason.most_common():
        lines.append(f"| {r} | {c} |")
    lines += ["", "## Flagged names (sorted by frequency)", ""]
    lines.append("| name | n | quarantine? | reasons | tokens | source |")
    lines.append("|------|--:|:-----------:|---------|--------|--------|")
    for f in flagged:
        lines.append(
            f"| `{f['normalized_name']}` | {f['n_mentions']} | "
            f"{'YES' if f['would_quarantine'] else 'no (whitelist/info)'} | "
            f"{', '.join(f['reasons']) or '—'} | "
            f"{', '.join(f['dict_or_docket_tokens']) or '—'} | "
            f"{f['example_source']}/{f['example_method']} |"
        )
    lines += [
        "",
        "---",
        "Enable only after review: set `name_validity.enabled: true` in `configs/judges.yaml`.",
        "JSON: `data/reports/name_validity_flagged_candidates.json`",
    ]
    (reports / "name_validity_flagged_candidates.md").write_text("\n".join(lines), encoding="utf-8")
    print(
        json.dumps(
            {
                "n_distinct": len(names),
                "n_flagged": len(flagged),
                "n_would_quarantine": sum(1 for f in flagged if f["would_quarantine"]),
                "top20_quarantine": [
                    (f["normalized_name"], f["n_mentions"], f["reasons"])
                    for f in flagged
                    if f["would_quarantine"]
                ][:20],
            },
            indent=2,
        )
    )
    print(f"Wrote {reports / 'name_validity_flagged_candidates.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
