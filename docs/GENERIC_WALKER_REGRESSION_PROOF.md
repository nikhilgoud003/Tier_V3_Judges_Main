# Generic path-walker regression proof (Part 2 §9)

**Date:** 2026-08-13  
**Known-good:** `data/runs/judges_pilot_recall_fix/mentions/judges_mentions.jsonl`  
**Walker extract:** `data/runs/judges_walker_regression/mentions/judges_mentions.jsonl`  
**Machine diff:** `data/runs/judges_walker_regression/reports/walker_mentions_diff.json`

Judges extraction no longer has hardcoded `path == "judge"` / `referred_judges` / `parties[].judge` / `docket[].docket_text` branches. All enabled sources in `configs/judges.yaml` go through `engine.path_extract.walk_path` (`engine/extract.py` → `_extract_via_generic_path`), including `kind: ner_span`.

`$index` in carry_fields resolves to the innermost array index; judges yaml uses `$party_index` explicitly. Counsel negative-list and `office_name` default are config keys (`negative_evidence.apply_counsel_names`, `extraction.office_name_default`), not `entity_type == "firm"` branches.

## Result: **PASS — byte-identical**

| Artifact | n | bytes | sha256 | identical |
|----------|--:|------:|--------|-----------|
| `judges_mentions.jsonl` | 11544 | 17,014,596 | `98c7cfe0e5afe9dc34eff2e0cefcf686ae3fd7f043481d84fa4e9417d1cfcedd` | **yes** |
| `quarantine_name_validity.jsonl` | 226 | 288,889 | `810fa65e352c4863923123561fc3536f5c2f6445acc3607333aa14070849c64c` | **yes** |
| `transfer_clues.jsonl` | 546 | 182,089 | `597122da2ffa3098c01202dffa3158146b816bc6e90e486ccdb6587212609eef` | **yes** |

- `raw_bytes_identical`: **true**
- mention_id set delta: **0** only-gold / **0** only-new
- core-field mismatches on shared IDs: **0**
- LLM name-validity: 246 unique candidates, **0 new calls** (seeded cache from `judges_pilot_recall_fix`)

## What changed in extract (generic, not type-specific)

1. `extract_from_case` loops `extraction.sources` and dispatches every `string_or_null` / `list_of_strings` / `ner_span` path through `walk_path`.
2. `ner_span` walks `docket[].docket_text`, then runs the existing SpaCy helper; `docket_index` / `prefix_category` still land on the mention.
3. `resolve_carry_value("$index")` → innermost `[]` index (`tests/test_path_extract.py`, `tests/test_judges_generic_walker.py`).

## Not this bug

Hanovice-style **truncation** (middle token treated as surname because the span was cut) is a name-repair / blocking defect. Quiroga / Toliver are **correctly merged compound/middle-name entities**; a last-token-as-surname audit heuristic can false-flag them. Walker re-point does not touch that distinction.

## Scope

This is an **extraction-stage** proof for judges. It does **not** demonstrate full cross-entity-type generality at the blocking / cascade stage. That work is paused; see `docs/FUTURE_WORK_FIRMS_NOTES.md`.
