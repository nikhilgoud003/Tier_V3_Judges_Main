# Tier_V3 — original aims → evidence map

Final-version deliverable mapping every original V3 aim to an evidence file.

> **2026-08-13:** Live run of record is [`data/runs/judges_pilot_recall_fix/`](../data/runs/judges_pilot_recall_fix/) (11,544 mentions / **896** entities / Phase E F1 **1.000** / Tentris **137,024** triples). Write-up: [`PROJECT.md`](../PROJECT.md). `judges_final` below is the **audit-labeled archive** (149/150) only — full run artifacts are not in this repo. Tables after §headline are the pre-recall-fix aims checklist.

**Do not use** stale root `data/clusters/` (not shipped).

| # | Original aim | Status | Evidence |
|---|--------------|--------|----------|
| 1 | Config-driven ER (no type-specific cascade branches) | **Met** | `configs/judges.yaml`, `configs/firms.yaml`; engine under `engine/` |
| 2 | Tier0–3 early-exit cascade + provenance journal | **Met** | `engine/tiers.py`; `judges_clean_v2/decisions/decisions.jsonl` |
| 3 | FJC NID join (soft dates) | **Met** | Tier0 `fjc_nid_join`; Phase D purity/cohesion 100% in `…/colab/reports/phase_d_summary.md` |
| 4 | Name gate / hygiene / ucid anchor (no Walter/Walsh gaming) | **Met** | `engine/name_compat.py`, `ucid_anchor.py`; `judges_clean_v2/reports/cross_surname_check.json` STATUS OK |
| 5 | Official Phase C baseline = Colab 14b | **Met** | `data/runs/final_v3_14b_colab/` |
| 6 | Phase D harness (probes, holdout, invariants) | **Met** | `scripts/phase_d_harness.py`; `…/colab/reports/phase_d_summary.md` |
| 7 | Phase E vs gold (research_dev header/parties) | **Met (FINAL)** | `judges_final/reports/phase_e/` — F1 **1.000**, B³ **0.9996**, FN **1** (cross-court) |
| 8 | Identical-name + same court → deterministic merge | **Met** | Tier0 + `suffix_equiv_generational`; Class B **0** |
| 9 | SKOS name assertions (pref/alt + validity) | **Met** | `judges_final/rdf/judges.ttl` |
| 10 | Phase F live KG + 3 SPARQL acceptance queries | **Met** | Oxigraph + Tentris `:9080` — `judges_final/reports/phase_f/` |
| 11 | Tentris load | **Met (FINAL)** | `data/tentris_judges_final_data`, **136,733** triples, **904** judges |
| 12 | Firms generality (config-only entity type) | **Frozen** | Judges closure first; firms pilot paused |
| 13 | Ungameable cross-surname acceptance | **Met** | judges_final: (a)=0 (c)=0 |
| 14 | research_dev-aligned noise rejection + LLM micro-pass | **Met** | Class A/B/C audit **pass** on judges_final |

## Judges FINAL headline (2026-08-12)

| Metric | Value |
|--------|------:|
| Run dir | `data/runs/judges_final/` |
| Mentions kept | 11539 |
| Entities | **904** |
| Class A / B / C | **0 / 0 / resolved** |
| Phase E pairwise F1 | **1.000** |
| B³ F1 | **0.9996** |
| Gold alignment | **99.06%** |
| FN (residual) | **1** (Robert G. James cross-court) |
| Cross-surname | **OK** |
| Holdout | 14 reused / 6 new / 0 dup |
| Human audit | **Done** — 149/150 (99.3%); `human_audit_packet_COMPLETED.md` |

## Judges clean_v2 headline (2026-08-11) — superseded by judges_final

| Metric | Value |
|--------|------:|
| Mentions kept | 11539 |
| Quarantined (with reasons) | 231 |
| LLM name-validity (unique spans) | 245 cached / method `llm_name_validation` |
| Entities | **955** |
| Class A (not judges) | **0** |
| Class B (polluted / under-merge) | **0** |
| Class C | **resolved** |
| Phase E pairwise F1 | **0.9994** |
| Gold alignment | **99.06%** |
| Cross-surname | **OK** |
| Main output | `clusters/judges_entities.jsonl` |

Spot checks: Denise Page Hood kept; `Guillermo R. Garcia.(Cdomadi` → `Guillermo R. Garcia`; Engelhardt clean 21-mention cluster; Wexler'S Trial Rules absent.

## Phase E trajectory

| Metric | `final_v3_14b_colab` | `final_v3_14b_identfix` | `judges_clean_v1` | **`judges_clean_v2`** |
|--------|---------------------:|-------------------------:|------------------:|----------------------:|
| Gold aligned | 98.2% | 98.2% | 99.57% | **99.06%** |
| Pairwise P | 1.000 | 1.000 | 1.000 | **1.000** |
| Pairwise R | 0.973 | 0.999 | 0.999 | **0.999** |
| Pairwise F1 | 0.987 | 0.999 | 0.9994 | **0.9994** |
| B³ F1 | 0.955 | 0.996 | 0.996 | **0.996** |
| Entities | 1490 | 1392 | 1053 | **955** |
| Cross-surname | OK | OK | OK | OK |

## Generic engine fixes this pass (clean_v2)

- Deterministic: cut at `.(` / `)(`; trailing lexemes only; reject possessives / fragments / Interpreter / case-numbers
- Docket NER: stop mid-name cut on `page`/`web` (Denise Page Hood)
- LLM micro-pass: config-driven, cached, provenance `llm_name_validation`
- Audit: `scripts/audit_judges_class_abc.py`

## Stopped here

Judges Class A/B/C clean at `data/runs/judges_clean_v2/`. Firms remain paused.
