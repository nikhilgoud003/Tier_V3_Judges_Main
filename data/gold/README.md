# Gold JEL/SEL for the 1000-file pilot

## Status: APPROVED for Phase E (2026-08-06)

| File | Rows | Source |
|------|-----:|--------|
| `SEL_pilot1000.jsonl` | 1168 | research_dev `JudgePipeline` (header + parties[].judge) |
| `JEL_pilot1000.jsonl` | 547 | Aggregated SJIDs |

**Fix:** `is_valid_name` accepts well-formed 2-token first+last (still rejects single-token).  
**Audits:** `audits/research_dev_gold_audits.md` — Bug1 drop 0%; Bug2 overmerges 0%.

**Scope:** case-assigned judges from header/parties only — **not** full docket-line spaCy coverage.  
**Phase E policy:** when V3 FJC-anchored Tier0 merges disagree with gold clustering, treat V3 as more likely correct (do not auto-count as V3 errors).

**Not** JED_MAIN `SPACY JNLP2`. Old gold: `archive_jed_main_20260806/`.
