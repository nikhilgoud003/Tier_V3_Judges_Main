# Phase E — alignment + eval (approved research_dev gold)

**Run:** `/Users/nikhilgoudyeminedi/Desktop/SCALES/nikhil_test/Tier_V3/data/runs/judges_pilot_recall_fix`  
**Gold:** SEL 1168 / JEL 547 (research_dev header/parties, Bug-1 fix)  

## Alignment

| Metric | Value |
|--------|------:|
| Gold rows | 1168 |
| Aligned to V3 | 1157 (99.06%) |
| Exact / soft | 1114 / 0 |
| Gold unmatched | 11 |

## Pairwise (aligned universe only)

| Metric | Raw | FJC-adjusted |
|--------|----:|-------------:|
| Precision | 1.0 | **1.0** |
| Recall | 0.9999 | 0.9999 |
| F1 | 1.0 | **1.0** |
| TP / FP / FN | 17885 / 0 / 1 | FP excused by FJC: 0 |

## B³ (shared mentions)

- P=1.0 R=0.9991 F1=0.9996 (n=1157)

## Policy

FP pairs where both mentions share a V3 FJC NID are excused (V3 FJC-anchored merge treated as more likely correct than gold split).

## Notes

- Gold is header/parties case-assigned judges only — not full docket-line coverage.
- FN pairs are mostly same-name cross-UCID under-merges in V3 (gold SJID merges across cases).
- Unmatched gold often has residual name noise (`US …`, `(Settlement`, Jr/II suffixes) or V3 extraction gaps.
