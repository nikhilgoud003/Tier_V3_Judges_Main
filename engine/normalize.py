"""Name normalization helpers (config-driven honorific stripping)."""

from __future__ import annotations

import re
from typing import Iterable


_WS = re.compile(r"\s+")
GENERATIONAL_SUFFIXES = frozenset(
    {"jr", "sr", "ii", "iii", "iv", "2nd", "3rd", "4th", "junior", "senior", "esq", "esquire"}
)


def strip_honorifics(text: str, honorifics: Iterable[str]) -> str:
    t = text.strip()
    # longest first
    ordered = sorted({h.lower().rstrip(".") for h in honorifics}, key=len, reverse=True)
    lower = t.lower()
    changed = True
    while changed:
        changed = False
        for h in ordered:
            if lower == h:
                return ""
            prefix = h + " "
            if lower.startswith(prefix):
                t = t[len(h) :].lstrip(" .")
                lower = t.lower()
                changed = True
                break
            # trailing honorific rare but strip "Name, Judge"
            suffix = " " + h
            if lower.endswith(suffix):
                t = t[: -len(h)].rstrip(" ,.")
                lower = t.lower()
                changed = True
                break
    return t


def strip_name_prefixes(text: str, prefixes: Iterable[str] | None) -> str:
    """Strip leading jurisdiction tags like 'US' / 'U.S.' from PACER header strings."""
    if not text or not prefixes:
        return text
    t = text.strip()
    ordered = sorted({p.lower().strip() for p in prefixes if p}, key=len, reverse=True)
    lower = t.lower()
    changed = True
    while changed:
        changed = False
        for p in ordered:
            if lower == p:
                return ""
            # "us clay", "u.s. clay", "u.s clay"
            for cand in (p + " ", p + "."):
                if lower.startswith(cand):
                    t = t[len(cand) :].lstrip(" .")
                    lower = t.lower()
                    changed = True
                    break
            if changed:
                break
    return t


def strip_corp_suffixes(text: str, suffixes: Iterable[str] | None) -> str:
    """Strip trailing corporate suffixes (llp, llc, …) for matching keys."""
    if not text or not suffixes:
        return text
    t = text.strip()
    ordered = sorted({s.lower().strip().rstrip(".") for s in suffixes if s}, key=len, reverse=True)
    changed = True
    while changed:
        changed = False
        lower = t.lower()
        for s in ordered:
            for cand in (f" {s}", f" {s}."):
                if lower.endswith(cand):
                    t = t[: -len(cand)].rstrip(" ,.")
                    changed = True
                    break
            if changed:
                break
    return t


def apply_replace_tokens(text: str, mapping: dict[str, str] | None) -> str:
    if not text or not mapping:
        return text
    t = text
    for a, b in mapping.items():
        t = t.replace(str(a), str(b))
    return t


def normalize_name(
    raw: str,
    *,
    honorifics: Iterable[str],
    strip_chars: str = ".,;:\"'()[]{}",
    lowercase: bool = True,
    collapse_whitespace: bool = True,
    name_prefixes: Iterable[str] | None = None,
    corp_suffixes: Iterable[str] | None = None,
    replace_tokens: dict[str, str] | None = None,
) -> str:
    if not raw:
        return ""
    t = strip_honorifics(str(raw), honorifics)
    t = strip_name_prefixes(t, name_prefixes)
    t = apply_replace_tokens(t, replace_tokens)
    if strip_chars:
        trans = str.maketrans({c: " " for c in strip_chars})
        t = t.translate(trans)
    if collapse_whitespace:
        t = _WS.sub(" ", t).strip()
    if lowercase:
        t = t.lower()
    t = strip_corp_suffixes(t, corp_suffixes)
    if collapse_whitespace:
        t = _WS.sub(" ", t).strip()
    return t


def presentable_name(raw: str, honorifics: Iterable[str]) -> str:
    t = strip_honorifics(str(raw or ""), honorifics)
    t = _WS.sub(" ", t).strip(" .,")
    return t.title() if t else ""


def tokens(normalized: str) -> list[str]:
    return [tok for tok in (normalized or "").split() if tok]


def generational_core_name(normalized: str) -> str:
    """Drop optional leading/trailing generational suffixes for merge keys.

    ``joseph c wilkinson jr`` and ``joseph c wilkinson`` → ``joseph c wilkinson``.
    ``sr robert c brack`` → ``robert c brack``.
    """
    toks = list(tokens(normalized or ""))
    while toks and toks[0].rstrip(".").lower() in GENERATIONAL_SUFFIXES:
        toks.pop(0)
    while toks and toks[-1].rstrip(".").lower() in GENERATIONAL_SUFFIXES:
        toks.pop()
    return " ".join(toks)


def surname(normalized: str) -> str:
    toks = tokens(normalized)
    return toks[-1] if toks else ""


def surname_block_keys(
    normalized: str,
    *,
    compound_surnames: Iterable[str] | None = None,
) -> list[str]:
    """Surname keys for Tier1 blocking: last token plus compound extras.

    Emits last-1 and last-2 when the trailing pair looks like a compound
    surname (config list, hyphenated last token, or two non-given tokens
    of length ≥3). Blocking only — does not merge.
    """
    from engine.common_first_names import COMMON_FIRST_NAMES

    toks = list(tokens(normalized or ""))
    while toks and toks[-1].rstrip(".").lower() in GENERATIONAL_SUFFIXES:
        toks.pop()
    if not toks:
        return []
    keys: list[str] = []

    def _add(k: str) -> None:
        k = (k or "").strip().lower()
        if k and k not in keys:
            keys.append(k)

    last = toks[-1].rstrip(".").lower()
    _add(last)
    if "-" in last:
        for part in last.split("-"):
            part = part.strip()
            if len(part) >= 2 and part.replace("'", "").isalpha():
                _add(part)

    compound_set = {
        " ".join(str(c).lower().split())
        for c in (compound_surnames or [])
        if c and str(c).strip()
    }
    if len(toks) >= 2:
        a = toks[-2].rstrip(".").lower()
        b = toks[-1].rstrip(".").lower()
        joined = f"{a} {b}"
        listed = joined in compound_set
        heuristic = (
            len(a) >= 3
            and len(b) >= 3
            and a.replace("-", "").replace("'", "").isalpha()
            and b.replace("-", "").replace("'", "").isalpha()
            and a not in COMMON_FIRST_NAMES
            and b not in COMMON_FIRST_NAMES
            and a not in GENERATIONAL_SUFFIXES
            and b not in GENERATIONAL_SUFFIXES
        )
        if listed or heuristic:
            _add(a)
            _add(joined)
    return keys


def first_last_initials(normalized: str) -> str:
    toks = tokens(normalized)
    if not toks:
        return ""
    if len(toks) == 1:
        return toks[0][:1]
    return f"{toks[0][:1]}|{toks[-1][:1]}"


def is_initial_token(tok: str) -> bool:
    t = tok.replace(".", "")
    return len(t) == 1 and t.isalpha()


def initial_token_ratio(normalized: str) -> float:
    toks = tokens(normalized)
    if not toks:
        return 1.0
    return sum(1 for t in toks if is_initial_token(t)) / len(toks)


def year_from_date(date_str: str | None) -> int | None:
    if not date_str:
        return None
    m = re.search(r"(19|20)\d{2}", str(date_str))
    return int(m.group(0)) if m else None
