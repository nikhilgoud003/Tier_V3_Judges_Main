# Pilot Phase E delta — recall-fix code vs `judges_final`

**New run:** `data/runs/judges_pilot_recall_fix/` (A–E engine + FJC alias tighten)  
**Baseline:** `data/runs/judges_final/`  
Gold unchanged: `data/gold/SEL_pilot1000.jsonl` + `JEL_pilot1000.jsonl`

| Metric | judges_final | recall-fix pilot | Δ |
|--------|-------------:|-----------------:|---|
| Mentions kept | 11539 | 11544 | +5 (stripper rescues) |
| Name-validity quarantine | 231 | 226 | −5 |
| Entities | 907 | 896 | −11 (more same-court variant merges; not gold FP) |
| Alignment coverage | 99.06% (1157/1168) | **99.06%** (1157/1168) | 0 |
| Pairwise P / R / F1 | 1.000 / 0.9999 / 1.000 | **1.000 / 0.9999 / 1.000** | 0 |
| B³ F1 | 0.9996 | **0.9996** | 0 |
| FN | 1 (cross-court `robert g james`) | **1** (same pair) | 0 |
| FP (raw / after FJC policy) | 0 / 0 | **0 / 0** | 0 |
| Garcia homonym | split (guillermo 43 / marina 25) | **still split** (43 / 25 + victor r garcia 22) | OK |

**Verdict: no Phase E regression.** Residual FN remains the known cross-court homonym (Tier4/RAG deferred).

FJC on this pilot: exact court 4011 + global 86 + **court alias 3501** + global alias **0** / unlinked 3946. Global alias linking disabled after the `s smith` → Sidney Oslin Smith Jr. false hit on txsd.
