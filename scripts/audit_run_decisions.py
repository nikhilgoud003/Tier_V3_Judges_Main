#!/usr/bin/env python3
"""Human-review dump of the judgement calls a run made.

Emits every Tier3 UNCERTAIN with its rationale, a seeded sample of the A1
name_gate rejections (to confirm none are real matches wrongly blocked), and
the full name_gate list for reference.

Usage:
  python scripts/audit_run_decisions.py RUN_DIR [--gate-sample 15] [--seed 42]
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.name_validity import load_english_wordlist  # noqa: E402

SUFFIXES = {"jr", "sr", "ii", "iii", "iv"}


def tokens(name: str | None) -> list[str]:
    return [t for t in re.split(r"[^a-z0-9/'-]+", (name or "").lower()) if t]


def probable_same_judge(a: str | None, b: str | None, words: frozenset[str]) -> tuple[bool, str]:
    """Would a human say these two mention strings name the same judge?

    Used to grade name_gate rejections. The gate compares the LAST token as the
    surname, so any trailing junk glued on by extraction makes it compare noise.
    """
    ta, tb = tokens(a), tokens(b)
    if not ta or not tb or ta[0] != tb[0]:
        return False, "different_leading_token"

    short, long_ = (ta, tb) if len(ta) <= len(tb) else (tb, ta)
    if long_[: len(short)] == short:
        return True, "one_name_is_the_other_plus_trailing_tokens"

    sa, sb = ta[-1], tb[-1]
    if len(sa) >= 4 and len(sb) >= 4 and sa[:4] == sb[:4]:
        return True, "surnames_share_4char_prefix (glued suffix)"

    def junk(tok: str) -> bool:
        if not tok.isalpha():
            return True
        # System wordlists store base forms, so de-inflect before lookup:
        # "advises"/"proposed" must resolve to "advise"/"propose".
        cands = {tok}
        for suf, repl in (("s", ""), ("es", ""), ("ed", ""), ("ed", "e"), ("ing", ""), ("ing", "e")):
            if tok.endswith(suf) and len(tok) - len(suf) >= 3:
                cands.add(tok[: -len(suf)] + repl)
        return any(c in words for c in cands)

    if junk(sa) and junk(sb):
        return True, "both_trailing_tokens_are_non_name_noise"

    return False, "distinct_surnames"


def load_jsonl(p: Path) -> list[dict]:
    if not p.exists():
        return []
    return [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]


def fmt_mention(m: dict) -> str:
    if not m:
        return "<unknown mention>"
    return (
        f"{m.get('normalized_name')!r} "
        f"(court={m.get('court')}, ucid={m.get('ucid')}, role={m.get('role')}, "
        f"year={m.get('year')}, src={m.get('extraction_method')}, nid={m.get('fjc_nid')})"
    )


def looks_malformed(surname: str | None) -> bool:
    """A 'surname' with digits or punctuation is extraction noise, not a name."""
    s = (surname or "").strip()
    return bool(s) and not s.replace("-", "").replace("'", "").isalpha()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--gate-sample", type=int, default=15)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    run = Path(args.run_dir)
    decisions = load_jsonl(run / "decisions" / "decisions.jsonl")
    mentions = {m["mention_id"]: m for m in load_jsonl(run / "mentions" / "judges_mentions.jsonl")}

    uncertain = [r for r in decisions if str(r.get("decision")).upper() == "UNCERTAIN"]
    gate = [r for r in decisions if r.get("method") == "name_gate"]
    words_early = load_english_wordlist()

    def real_surname(n: str | None) -> str:
        """Last token that still looks like a name after dropping noise/suffixes."""
        t = tokens(n)
        while t and (not t[-1].isalpha() or t[-1] in SUFFIXES or len(t[-1]) < 2 or t[-1] in words_early):
            t.pop()
        return t[-1] if t else ""

    merges = [r for r in decisions if r.get("decision") in ("MERGE_TIER2", "MERGE_TIER3")]
    bypassed = []
    for r in merges:
        a = mentions.get(r.get("mention_id_a") or "")
        b = mentions.get(r.get("mention_id_b") or "")
        if not a or not b:
            continue
        ra, rb = real_surname(a.get("normalized_name")), real_surname(b.get("normalized_name"))
        if ra and rb and ra != rb and not (len(ra) >= 4 and len(rb) >= 4 and ra[:4] == rb[:4]):
            bypassed.append((r, a, b, ra, rb))

    noisy_mentions = [m for m in mentions.values() if real_surname(m.get("normalized_name")) != (tokens(m.get("normalized_name"))[-1] if tokens(m.get("normalized_name")) else "")]

    rng = random.Random(args.seed)
    sample = rng.sample(gate, min(args.gate_sample, len(gate)))

    out = [f"# Decision audit — `{run.name}`", ""]
    out.append(f"Tier3 UNCERTAIN: **{len(uncertain)}** · name_gate rejections: **{len(gate)}**")
    out.append("")
    out.append("## Headline: trailing extraction noise is defeating the A1 surname gate")
    out.append("")
    out.append(
        f"**{len(noisy_mentions)} of {len(mentions)} mentions ({100 * len(noisy_mentions) / max(1, len(mentions)):.1f}%)** "
        "end in a token that is not a plausible surname — procedural words, courtroom codes, "
        "dates, or a `jr` suffix. The gate reads the last token as the surname, so on those "
        "mentions it compares noise. That breaks it in both directions:"
    )
    out.append("")
    out.append(
        f"- **Recall:** true matches rejected because the noise differs "
        f"(`carlson 5/17/2016` vs `carlson 5/24/2016`)."
    )
    out.append(
        f"- **Precision:** different judges let through because the noise matches "
        f"(`… initial appearance` vs `… initial appearance`). "
        f"**{len(bypassed)}** merges joined genuinely different surnames this way."
    )
    out.append("")
    if bypassed:
        out.append("### Merges that bypassed the gate")
        out.append("")
        out.append("| Conf | Name A | Name B | Real surnames |")
        out.append("|---:|---|---|---|")
        for r, a, b, ra, rb in bypassed:
            out.append(
                f"| {r.get('confidence')} | {a.get('normalized_name')} | {b.get('normalized_name')} | {ra} vs {rb} |"
            )
        out.append("")

    out.append(f"## All {len(uncertain)} UNCERTAIN cases")
    out.append("")
    for i, r in enumerate(sorted(uncertain, key=lambda x: -(x.get("confidence") or 0)), 1):
        a = mentions.get(r.get("mention_id_a") or "")
        b = mentions.get(r.get("mention_id_b") or "")
        ev = r.get("evidence") or {}
        out.append(
            f"### {i}. conf={r.get('confidence')} · cause=`{ev.get('abstain_cause') or 'n/a'}`"
            f" · sim={ev.get('embedding_similarity'):.3f}" if isinstance(ev.get("embedding_similarity"), float)
            else f"### {i}. conf={r.get('confidence')} · cause=`{ev.get('abstain_cause') or 'n/a'}`"
        )
        out.append("")
        out.append(f"- A: {fmt_mention(a)}")
        out.append(f"- B: {fmt_mention(b)}")
        out.append(
            f"- same_ucid: {a.get('ucid') == b.get('ucid') if a and b else '?'}"
            f" · same_court: {a.get('court') == b.get('court') if a and b else '?'}"
            f" · shared_fjc_nid: {ev.get('shared_fjc_nid')}"
            f" · barrier: {ev.get('barrier')}"
        )
        if r.get("signals"):
            out.append(f"- signals: {', '.join(r['signals'])}")
        rationale = (r.get("rationale") or "").strip()
        out.append(f"- rationale: {rationale or '<none recorded>'}")
        out.append("")

    words = load_english_wordlist()
    entity_of = {}
    for e in load_jsonl(run / "clusters" / "judges_entities.jsonl"):
        for mid in e.get("mention_ids") or []:
            entity_of[mid] = e.get("entity_id")

    graded = []
    for r in gate:
        ev = r.get("evidence") or {}
        na, nb = ev.get("normalized_a"), ev.get("normalized_b")
        same, why = probable_same_judge(na, nb, words)
        ea, eb = entity_of.get(r.get("mention_id_a")), entity_of.get(r.get("mention_id_b"))
        graded.append({"row": r, "a": na, "b": nb, "same_judge": same, "why": why, "split": ea != eb})

    wrong = [g for g in graded if g["same_judge"]]
    right = [g for g in graded if not g["same_judge"]]
    wrong_pairs = sorted({tuple(sorted([g["a"] or "", g["b"] or ""])) for g in wrong})
    wrong_split = [g for g in wrong if g["split"]]

    out.append("## name_gate triage")
    out.append("")
    out.append(f"- Total rejections: **{len(gate)}** rows, **{len({tuple(sorted([g['a'] or '', g['b'] or ''])) for g in graded})}** distinct name pairs")
    out.append(f"- Correctly blocked (genuinely different judges): **{len(right)}** rows")
    out.append(f"- **Wrongly blocked (same judge, split by extraction noise): {len(wrong)} rows / {len(wrong_pairs)} distinct pairs**")
    out.append(f"- Of those, actually split across entities in the final clustering: **{len(wrong_split)}**")
    out.append("")
    out.append("The gate takes the last whitespace token as the surname. When extraction glues")
    out.append("procedural text, courtroom codes, dates or a `jr` suffix onto a name, the gate")
    out.append("compares that noise instead of the surname and rejects a true match.")
    out.append("")
    out.append("### Wrongly blocked — distinct pairs")
    out.append("")
    out.append("| Name A | Name B | Why this is one judge |")
    out.append("|---|---|---|")
    seen_pair = set()
    for g in wrong:
        key = tuple(sorted([g["a"] or "", g["b"] or ""]))
        if key in seen_pair:
            continue
        seen_pair.add(key)
        out.append(f"| {g['a']} | {g['b']} | {g['why']} |")
    out.append("")

    out.append(f"## name_gate spot-check — {len(sample)} of {len(gate)} (seed {args.seed})")
    out.append("")
    out.append("Each pair was deterministically NO_MATCHed before any LLM call because the surnames")
    out.append("are incompatible. Verify none is genuinely the same judge.")
    out.append("")
    for i, r in enumerate(sample, 1):
        a = mentions.get(r.get("mention_id_a") or "")
        b = mentions.get(r.get("mention_id_b") or "")
        ev = r.get("evidence") or {}
        flag = " ⚠ malformed name" if looks_malformed(ev.get("surname_a")) or looks_malformed(ev.get("surname_b")) else ""
        out.append(f"{i}. **{ev.get('normalized_a')}** vs **{ev.get('normalized_b')}**{flag}")
        out.append(f"   - A: {fmt_mention(a)}")
        out.append(f"   - B: {fmt_mention(b)}")
        out.append(f"   - surnames compared: `{ev.get('surname_a')}` vs `{ev.get('surname_b')}` · sim={ev.get('embedding_similarity')}")
        out.append("")

    out.append(f"## All {len(gate)} name_gate rejections (compact)")
    out.append("")
    out.append("| # | Name A | Name B | Surname A | Surname B | Court A | Court B | Sim | Flag |")
    out.append("|---|---|---|---|---|---|---|---:|---|")
    for i, r in enumerate(gate, 1):
        a = mentions.get(r.get("mention_id_a") or "") or {}
        b = mentions.get(r.get("mention_id_b") or "") or {}
        ev = r.get("evidence") or {}
        sim = ev.get("embedding_similarity")
        sim_s = f"{float(sim):.3f}" if isinstance(sim, (int, float)) else "n/a"
        flag = "malformed" if looks_malformed(ev.get("surname_a")) or looks_malformed(ev.get("surname_b")) else ""
        out.append(
            f"| {i} | {ev.get('normalized_a')} | {ev.get('normalized_b')} "
            f"| {ev.get('surname_a')} | {ev.get('surname_b')} "
            f"| {a.get('court')} | {b.get('court')} | {sim_s} | {flag} |"
        )

    dest = run / "reports" / "decision_audit.md"
    dest.write_text("\n".join(out) + "\n")
    print("\n".join(out))
    print(f"\nWrote {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
