# Tier_V3 — Project Log

Single onboarding document for SCALES PACER entity disambiguation (V3).  
**Standing rule:** every checkpoint that changes results or process must update §§5–7 in the same change set.

---

## 1. What this project is

**V3 goal (plain language):** Build a **general-purpose, config-driven** pipeline that turns messy PACER docket mentions of people/orgs into **stable entity IDs**, with a clear paper trail for every merge/split. Judges are the first entity type; firms (and later parties/counsel) should reuse the same cascade by swapping YAML + prompts—not by forking Python.

**How it differs from V2 (JED):**

| | V2 | V3 |
|--|----|----|
| Logic | Per-type hand-built extract/clean/classify/cluster scripts | One **tiered early-exit cascade** driven by `configs/*.yaml` |
| Hard cases | Rules + fuzzy name matching | Same, plus **LLM adjudication** only on ambiguous pairs |
| Output | Flat JSONL (SEL/JEL) | Provenance journal + clusters + **RDF/KG** (`scales-kg.org` vocab) |
| Models | Type-specific heuristics; no shared LLM tier | Optional shared LLM (Ollama); no per-type retrained ER model |

**Key terms (first use):**

- **Blocking** — cheap keys (e.g. court+surname) that put mentions into candidate buckets so we do not compare all pairs.
- **Abstention** — refusing to MERGE or NO_MATCH when evidence is weak; recorded as `UNCERTAIN`.
- **Provenance** — a logged decision record (who/what/why/confidence/method) for each pair outcome.
- **NID** — Federal Judicial Center biographical id for an Article III judge; a strong join key when present.

---

## 2. Architecture

Mentions flow through a **4-tier early-exit cascade** (stop as soon as a confident decision is made):

**Tier0 — strong keys.** Exact merges: same normalized name + same UCID; same name + court + year; shared **FJC NID**. Distinct NIDs block name-only merges.

**Tier1 — blocking.** Build blocks (court+surname, court+initials, optional year) so Tier2 only scores within blocks.

**Tier2 — similarity.** Embeddings (Ollama `nomic-embed-text` + FAISS; rapidfuzz fallback). High similarity → auto-merge **unless** the **information-content barrier** fires.  
**Barrier (corrected):** flags low-information names (single-token, initial-heavy, very common surname). Barrier **blocks Tier2 auto-merge only**; pairs still become Tier3 candidates when in the ambiguous similarity band.

**Tier3 — LLM adjudication.** Ollama JSON decide MATCH / NO_MATCH / UNCERTAIN on ambiguous same-block pairs.  
**Abstention labels:**

| Cause | Meaning |
|-------|---------|
| Model said UNCERTAIN | LLM output was UNCERTAIN |
| Threshold-converted | Non-barrier (or any NO_MATCH): confidence &lt; `abstain_confidence_below` (60) |
| Barrier abstain | Barrier-flagged MATCH with confidence &lt; `barrier_llm_min_confidence` (80) |
| Barrier overruled | Barrier-flagged MATCH with confidence ≥ 80 → **allowed to merge** |

Shared FJC NID always allows MATCH through the barrier rail.  
**Tier4 — RAG:** deferred (`enabled: false`).

Outputs: `decisions.jsonl` (per-run journal), `tier3_cache.jsonl` (**append-only, precious**), entity clusters, Turtle RDF.

---

## 3. Data

- **Pilot:** 1000 PACER case JSONs under `data/json/pilot_1000` (symlink to the local json set). Mix ≈ **173 criminal / 827 civil**.
- **CR vs CV judge location:** criminal cases usually put judges on `parties[].judge` / `referred_judges`; civil cases use header `judge` / `referred_judges`. Docket-line NER adds `line_entry` mentions from `docket[].docket_text`.
- **Structural variety:** pilot spans many district courts and case shapes (the team tracks ~14 structural patterns for extraction edge cases).
- **FJC CSV:** `data/judges_fjc.csv` copied from `judge_phase1` biographical export; court abbreviation crosswalk in `data/external/fjc_court_crosswalk.json`.
- **Gold:** frozen public `SEL_15_28_58.jsonl` covers gand/ncwd/akd → **zero UCID overlap** with this pilot. **Path B:** generate gold by running V2 `JED_MAIN` on the same 1000 JSONs (do not invent labels).

Post-NER mention pool: **16,670** mentions (audit sample: 49 TP / 1 FP → gate pass).

---

## 4. File map

| Path | What it is | Writes | Reads |
|------|------------|--------|-------|
| `configs/judges.yaml` | Entity schema: extract paths, tiers, barrier, budgets | humans / agents | all engine stages |
| `configs/firms.yaml` | Generality stub | — | not fully wired |
| `prompts/tier3_*` | LLM prompt + JSON schema | — | Tier3 |
| `engine/config_loader.py` | YAML load + env path/model overrides | — | scripts |
| `engine/normalize.py` | Name/honorific normalization | — | extract, tiers |
| `engine/extract.py` | PACER → mentions (+ optional SpaCy NER) | `data/mentions/` | JSON dir |
| `engine/docket_ner.py` | Title-anchored docket NER | via extract | SpaCy |
| `engine/fjc.py` | FJC index + NID link | mention fields | FJC CSV |
| `engine/name_compat.py` | A1 surname gate + corpus token profile | — | Tier2/Tier3, cluster |
| `engine/name_validity.py` | A2/A3 mention validity + quarantine | quarantine JSONL | extract |
| `engine/embeddings.py` | Ollama embed + FAISS (`omp_threads=1`) | `data/embeddings/` | Tier2 |
| `engine/tiers.py` | Tier0–3 cascade + UF | journal, cache | mentions, cfg |
| `engine/cluster.py` | Components → entity records | `data/clusters/` | cascade |
| `engine/provenance.py` | Crash-safe JSONL journal (fsync) | decisions path | tiers |
| `engine/rdf_emit.py` | Turtle emit | `data/rdf/` | entities |
| `data/mentions/` | Extracted mention pool | extract | cascade, eval |
| `data/decisions/decisions.jsonl` | **Per-run** pair journal (truncated each cascade) | cascade | eval, debug |
| `data/decisions/tier3_cache*.jsonl` | **Append-only LLM cache** (survive restarts) | Tier3 | Tier3 |
| `data/clusters/` | Entity JSONL | cluster | RDF, reports |
| `data/rdf/` | `judges.ttl` | rdf_emit | Tentris/Oxigraph |
| `data/reports/` | Metrics, baselines, audits | scripts | humans |
| `data/runs/` | Versioned Phase C / gatefix artifacts | cascade | eval, compare |
| `data/gold/` | JEL/SEL when generated | Path B | evaluate |
| `data/json/pilot_1000/` | Input PACER JSONs | — | extract |
| `scripts/run_pilot.py` | End-to-end runner | outputs via cfg | cfg, JSON |
| `scripts/phase_c_report.py` | Phase C metrics + acceptance gates | `reports/phase_c_report.*` | a run dir |
| `scripts/compare_runs.py` | 7b↔14b ambiguous-band diff | comparison report | two run dirs |
| `scripts/audit_run_decisions.py` | UNCERTAIN / name_gate human audit dump | `decision_audit.md` | a run dir |
| `scripts/run_e2e_baseline_16670.py` | Full 16k cascade | baseline reports | mentions |
| `scripts/run_barrier_fix_from_cache.py` | Cache-replay after barrier fix | baseline_barrier_fix* | mentions+cache |
| `scripts/evaluate.py` | Metrics vs gold | reports | gold+clusters |
| `scripts/run_marginal_recall.py` | Embedding vs rapidfuzz | reports | mentions |
| `scripts/run_incremental_holdout.py` | Holdout registry test | reports | JSON |
| `colab/` | Colab notebook + README | Drive `tier_v3_runs_final_v3_14b/` | bundle zips |
| `PROJECT_LOG.md` | This file | agents at each checkpoint | newcomers |

**Why the cache is precious:** LLM calls are slow/expensive. Replays with a warm `tier3_cache.jsonl` should make **~0 new calls**. The journal is disposable per run; wiping it mid-run (another `run_cascade` on the same path) caused the **journal-wipe incident**.

---

## 5. Decision log

| Date | Decision | Why | Alternatives rejected | Evidence |
|------|----------|-----|----------------------|----------|
| 2026-08 | Ship config-driven 4-tier cascade for judges first | Generality + provenance for OKN/KG | Port V2 scripts as-is; train a supervised ER model | `configs/judges.yaml`, `README.md` |
| 2026-08 | Wire FJC NID joins (+353 / later full-run thousands) | Strong keys beat fuzzy | Soft date windows as hard constraints | `pilot_summary*.json`, FJC link stats |
| 2026-08 | Treat 208 as adjudications (85 LLM + 123 cache), not 85 outcomes | Metric confusion blocked Tier3 reporting | Counting only fresh LLM calls as “coverage” | `checkpoint2_tier3_metrics.md` |
| 2026-08 | Account for 58 “missing” ambiguous pairs as transitive `SKIP_ALREADY_MERGED` | Silent `continue` had no counters | Blame budget skip (budget not exhausted) | `checkpointA_ambiguous_pair_accounting.md` |
| 2026-08 | Zero gold overlap → **Path B** (run V2 on pilot) | Cannot eval vs non-overlapping SEL | Fabricate labels; ignore gold | `checkpoint3_gold_overlap.md` |
| 2026-08 | Enable docket NER → 16,670 mentions | Header-only under-recalls line judges | Stay header-only | `checkpoint4_ner_counts.json`; audit 49TP/1FP |
| 2026-08 | Keep Ollama+FAISS embeddings; document low unique lift | Only **20** embedding-only pairs over rapidfuzz on full pool | Drop embeddings; retrain BGE | `tier2_marginal_recall.json` / decision notes |
| 2026-08 | Detached runs + Ollama as a service | Cursor shell aborts killed ~45min jobs | Rely on managed terminals alone | process `start_new_session` / pidfiles |
| 2026-08 | Journal wipe mid-E2E by concurrent `run_cascade` (holdout script) | `DecisionJournal.__init__` truncates path | Shared journal without locks | § conversation; archive `decisions_partial_*` |
| 2026-08 | Policy: per-run journals; **append-only cache**; never point debug cascades at live journal without `TIER_V3_OUTPUT_DIR` | Prevent wipe recurrence | Single forever-append journal | `provenance.py`, `config_loader.py` |
| 2026-08 | Colab portability (env roots, fsync, progress every 25) | Long Tier3 must survive Drive disconnects | Absolute Mac paths | `colab/`, `checkpoint_colab_portability.md` |
| 2026-08-03 | 94% UNCERTAIN is **not** conf&lt;60 | Cache: 672/986 MATCH @80–95; only 45 model-UNCERTAIN | Raise/lower 60 blindly | `abstention_cause_breakdown_pre_fix.json` |
| 2026-08-03 | Barrier was **vetoing** Tier3 MATCH without NID | Code forced UNCERTAIN whenever `barrier and MATCH` | Leave barrier as hard Tier3 veto | `engine/tiers.py` (pre-fix) |
| 2026-08-03 | **Fix:** barrier blocks Tier2 auto-merge; Tier3 may MERGE if MATCH and conf ≥ `barrier_llm_min_confidence` (80) | Align semantics with intent | Remove barrier entirely | `configs/judges.yaml`, `baseline_barrier_fix.json` |
| 2026-08-03 | Cache-replay post-fix: entities **2790 → 2181**; MATCH 38 → 647; UNCERTAIN 1660 → 474; **0 new LLM calls** | Barrier veto removed for high-conf MATCH | Leave inflated singleton count | `baseline_barrier_fix.md` |
| 2026-08-03 | Spot-check: many overruled merges are same-UCID fragments (`jr` ↔ full name) or NER junk — contextual, but NER pollution remains | Document honestly before gold eval | Treat all 609 overrides as clean | `barrier_merge_spotcheck_annotated.json` |
| 2026-08 | Local LLM `qwen2.5:7b`; Colab target `qwen2.5:14b` via `TIER_V3_LLM_MODEL` | Dev speed vs quality | Cloud API keys in repo | yaml + colab README |
| 2026-08-03 | Holdout 6-new-entities inspection attached (`checkpoint7_holdout6_new_entities.*`); nearest-neighbor scores support **genuinely new** for all 6 — **not independently re-verified against FJC bios in this pass** | Close checklist item with evidence on disk | Leave unmarked | `data/reports/checkpoint7_holdout6_new_entities.md` |
| 2026-08-03 | Verification suite: invariants PASS on 2181; probes PASS (split×5 + merge trap); hygiene cache-replay → **2904** entities (171 quarantined; barrier overrides 609→300, all same-UCID fragment) | Surface NER pollution without silent fix | Auto-merge hygiene into accuracy claims | `tests/`, `baseline_hygiene_from_cache.json` |
| 2026-08-03 | Reprioritize: Path B timeboxed/non-blocking; ship gold-free FJC eval + human audit packet as phase-1 proof | Unblock judgment without waiting on SpaCy-slow V2 | Keep Path B as critical path | `fjc_anchored_eval.md`, `human_audit_packet.md`, `phase1_proof_package.md` |
| 2026-08-04 | Docket NER truncation bug (`Consent F` / `Assignment T`); name-validity gate; three-stage gold eval | Procedural titles captured via optional middle-initial without period | Leave pollution / silent drop | `docket_ner.py`, `name_validity.py`, `eval_three_stage.md` |
| 2026-08-04 | **Phase A gates** A1–A6 into cascade | Colab cache had cross-surname MATCHes; validity gate too blacklisted; leading-initial over-quarantine | Leave gates advisory-only | `name_compat.py`, `name_validity.py`, `tiers.py`, `test_phase_a_gates.py` |
| 2026-08-05 | **Phase B** re-extract: kept=13026, quarantined=490 (was 885) | Leading-initial recall + principled A2 dictionary gate | Ship noisy pool into baseline | `data/reports/phase_b/` |
| 2026-08-05 | **FAISS SIGSEGV root cause:** spaCy+FAISS dual OpenMP; pin `TIER_V3_FAISS_THREADS=1` | Multi-thread FAISS silently dropped 2 true pairs (942 vs 944) and could SIGSEGV | Journal-replay workaround alone | `embeddings.py`, `test_faiss_openmp.py`, `forensics_crash_path/FAISS_SIGSEGV_root_cause.md` |
| 2026-08-05 | **A1 surname resolution** via corpus token profile (protected vs noise) | Trailing docket prose (`… sentencing`, `… web page`) defeated raw-surname gate — blocked true pairs and let shared-prose false merges through | Rely on `/usr/share/dict/words` alone (too broad / misses `website`) | `name_compat.build_token_profile`, `test_name_token_profile.py` |
| 2026-08-05 | Gatefix 7b re-run → **OK** (errors=0, cross-surname MATCH=0); **not** official Phase C baseline | Prove gate+FAISS before Colab 14b | Treat old 7b as baseline into Phase D | `data/runs/gatefix_v3_7b_20260805_gatefix/` |
| 2026-08-05 | Official Phase C baseline = **Colab `qwen2.5:14b`**, empty cache, independent of 7b | User requirement; 7b retained for comparison only | Seed 14b from 7b cache | `colab/Tier_V3_colab.ipynb`, bundle `Tier_V3_bundle_14b/` |
| 2026-08-05 | **Incident: acceptance metric had a definitional hole.** Gatefix reported `cross-surname MATCH=0` while the cache held Walter/Walsh, william/Wimes, robert/robinson, john/jpp. Root cause: (1) A4 "first-name-only" exception treated ambiguous tokens (`walter`, `william`, `robert`) as given names and allowed any same-UCID merge — fatal for district+magistrate cases; (2) the report asked the name gate whether it *approved* each merge, so gate-sanctioned errors could never count against the gate. | Replace A4 with **within-UCID anchoring**; A2 stripper for `ftr - <name>` / trailing initials; quarantine initials-only (`jpp`); ungameable raw last-token metric + full-name invariant | Keep first-name exception / gate-sanctioned exclusions | `ucid_anchor.py`, `name_repair.py`, `check_cross_surname.py`, `test_ucid_anchor_and_stripper.py`, `data/runs/gatefix4_v3_7b_20260805/` |
| 2026-08-06 | **Colab 14b Phase C succeeded** after flat `pilot_1000_json.zip` fix (prior attempt: JSON count=0). Official baseline locked. | Independent empty-cache 14b run | Seed from 7b / treat empty zip as OK | `data/runs/final_v3_14b_colab/` |
| 2026-08-06 | Phase D harness on 14b: FJC purity/cohesion 100%; probes PASS; holdout PASS; invariants soft-fail (2 negative-list counsel names). 7b↔14b: 93/119 common pairs MERGE→UNCERTAIN. | Close Phase D on official baseline | Treat 7b as official | `scripts/phase_d_harness.py`, `reports/phase_d_summary.md`, `reports/compare_7b_gatefix4_vs_14b/` |
| 2026-08-06 | **Gold replaced:** Path B was JED_MAIN `SPACY JNLP2` (party-as-judge + trailing-span noise, ~25% flagged). Probe showed **research_dev** header/parties extractor clears Undray Wells / Motions-due-by defects → regen SEL **1041** / JEL **495**. Old gold archived. | Honest V2 reference without spaCy span bugs | Keep noisy JED_MAIN as sole gold | `data/gold/`, `archive_jed_main_20260806/` |
| 2026-08-06 | **Bug-1 fix** on research_dev `is_valid_name` (accept 2-token first+last) → SEL **1168** / JEL **547**. Audits: Bug1 drop 0%, Bug2 overmerges 0%. | Recover Percy Anderson / Michael North / Keith Starrett class | Keep middle-initial requirement | research_dev `_judge_extract.py` |
| 2026-08-06 | **Gold APPROVED for Phase E.** Header/parties only (not spaCy lines). FJC policy: V3 Tier0 FJC-anchored merges that disagree with gold are **not** auto-counted as V3 errors. | Lock honest gold + scoring rule before metrics | Score against JED_MAIN spaCy gold / treat all gold FN as V3 errors | `data/gold/README.md`, `scripts/phase_e_eval.py` |
| 2026-08-06 | **Identical-name fix:** Tier0 `exact_normalized_name_same_court` (≥2 tokens; FJC/transfer still block) + prompt rule 12. Cascade → `final_v3_14b_identfix` (674 court merges). Cross-surname OK; Tier3 errors=0. Phase E F1 0.987→**0.999**, B³ 0.955→**0.996**. | Close 14b UNCERTAIN on identical full names | Leave identical pairs to LLM abstention | `configs/judges.yaml`, `prompts/tier3_adjudicate.txt`, `data/runs/final_v3_14b_identfix/` |
| 2026-08-06 | **Phase F:** SKOS pref/alt + validity in `rdf_emit.py` (3683 skos lines). Oxigraph SPARQL a/b/c OK. Tentris: connection refused `:9080`. | Live KG acceptance queries | Skip SPARQL | `scripts/phase_f_sparql.py`, `…/reports/phase_f/` |
| 2026-08-06 | **Firms config complete**; cascade **STOPPED** — extract.py has no generic nested-path walker for counsel `entity_info`. | Config-only generality without firm-specific engine forks | Hardcode firm paths in extract.py | `configs/firms.yaml`, `data/reports/firms_engine_blocker.md` |
| 2026-08-10 | **Generic extract walker approved** (`engine/path_extract.py`); firms pilot extract+Tier0–2 OK (`firms_pilot_v1`). | Proceed firms cascade | Firm-only forks | `path_extract.py`, `configs/firms.yaml` |
| 2026-08-11 | Firms Tier3 aborted mid-band (1 Ollama disconnect → 1.32% error). Retries + `--from-mentions` + embed reuse; resume from 75-cache. | Finish firms Tier3 + verify/audit | Treat aborted entity counts as baseline | `firms_pilot_v1/`, `scripts/firms_verify.py` |
| 2026-08-11 | **Judges noise-clean (research_dev reference):** expanded `name_validity` (LEGAL_TERMS, droppers, ≥2 tokens, web-page/date reject) + fixed over-quarantine of real judges (hyphen/O'/middle initials/English names). Run `judges_clean_v1`: 11736 mentions, 91 quarantine, **1053 entities, Bug1=0, splits=0**, Phase E F1 **0.9994**, align **99.57%**, cross-surname OK. Stale `data/clusters/judges_entities.jsonl` must not be used. | Strict no-noise + keep all real judges | Soften quarantine / leave procedural entities | `engine/name_validity.py`, `data/runs/judges_clean_v1/` |
| 2026-08-11 | **Judges clean_v2:** deterministic Class A/B strip/reject + LLM `llm_name_validation` micro-pass (cached). Fixed docket_ner mid-name `page` cut (Denise Page Hood). Run `judges_clean_v2`: **955 ents**, Class A=0 B=0 C resolved, Phase E F1 **0.9994**, cross-surname OK. Engelhardt 21-mention clean; Garcia.(Cdomadi collapsed. | Clear residual Class A/B from clean_v1 audit | Lexicon-kill real names / leave polluted singletons | `name_validity.py`, `llm_name_validity.py`, `docket_ner.py`, `data/runs/judges_clean_v2/` |

---

## 6. Current status

### Phase status (definitive-run plan)

| Phase | Status | Notes |
|-------|--------|-------|
| **A** — gate defects A1–A6 | **DONE** | Plus A4→ucid_anchor and A2 stripper extensions |
| **B** — re-extract + human review samples | **DONE** | `data/reports/phase_b/` |
| **C** — clean cascade baseline | **DONE** | Official = **`data/runs/final_v3_14b_colab/`** (`qwen2.5:14b`) |
| **D** — eval harness on official baseline | **DONE** | See `data/runs/final_v3_14b_colab/reports/phase_d_summary.md` |
| **E** — accuracy vs approved gold | **DONE (FINAL)** | `judges_final` F1=**1.000**, B³=0.9996, FN=1 cross-court |
| **F** — live KG (SKOS + SPARQL) | **DONE** | Tentris `:9080`, `judges_final/rdf/judges.ttl`, 136,733 triples |
| **Judges FINAL** | **CLOSED** | Audit 149/150; Garcia fix applied (`dec_00010603` closed) |
| **Judges noise-clean** | superseded | `judges_clean_v2/` → merged into FINAL via suffix Tier0 |
| **Firms** generality | **UNBLOCKED** | Judges audit complete; resume when ready |

### Judges FINAL run (2026-08-12)

- **Path:** `data/runs/judges_final/` (`FINAL_RUN.json`)
- **Change:** `suffix_equiv_generational` Tier0 (Jr/Sr/II/III/IV optional)
- Mentions **11539** · Entities **907** · Phase E F1 **1.000** · B³ **0.9996** · FN **1** (Robert G. James cross-court)
- Verification: Class A/B/C pass · cross-surname cache OK · holdout 14/6/0 · Tentris loaded (907 judges)
- **Human audit:** 149/150 correct (99.3%) — `reports/human_audit_packet_COMPLETED.md`
- **Garcia fix (closed):** `given_names_incompatible` in `name_compat.py`; Tier2 `name_gate` blocks guillermo/marina; Tier0 UCID span merges reunite Marina variants in `ent_000106`

### Official Phase C baseline (historical)

- **Path:** `data/runs/final_v3_14b_colab/`
- **Model:** `qwen2.5:14b` · empty Tier3 cache · FAISS threads=1
- Mentions **13073** · Entities **1490** · Tier3 errors **0** · ungameable metric **OK**
- Comparison-only 7b: `data/runs/gatefix4_v3_7b_20260805/`

### Phase D on 14b (headline)

| Check | Result |
|-------|--------|
| Cross-surname (a)/(c) | PASS |
| Invariants | Soft-fail: 2 counsel names on negative list |
| Probes (split×5 + merge trap) | PASS |
| FJC NID purity / cohesion | **100% / 100%** |
| Incremental holdout | PASS (reused 14, created 6, dup=0) |
| 7b↔14b decision agreement | 21.85% (93 MERGE→UNCERTAIN) |

### Post-closure follow-ups

- ~~Fix audit-flagged Garcia merge (`dec_00010603`)~~ → **done** (2026-08-12)
- Optional: quarantine 2 line_entry negative-list counsel mentions at scale
- Firms/parties/counsel — unblocked

**Explicit:** evaluate judges only from `data/runs/judges_final/clusters/judges_entities.jsonl`.

---

## 7. Next steps (ordered)

1. ~~Judges FINAL cascade + verification~~ → done (`data/runs/judges_final/`).
2. ~~Human audit~~ → done (149/150, 99.3%).
3. ~~Garcia merge fix~~ → done (`dec_00010603` closed; 907 entities).
4. Firms/parties/counsel when ready.

---

## 8. Runbook

### Common commands

```bash
cd Tier_V3   # repo root

# Fast: extract + Tier0–2 + cluster (no LLM)
python3 scripts/run_pilot.py --skip-tier3

# Full pilot including Tier3
python3 scripts/run_pilot.py

# Full 16,670 from existing mentions
KMP_DUPLICATE_LIB_OK=TRUE python3 -u scripts/run_e2e_baseline_16670.py

# Barrier-fix replay (warm cache)
KMP_DUPLICATE_LIB_OK=TRUE python3 -u scripts/run_barrier_fix_from_cache.py

# Mention-hygiene + warm-cache replay
KMP_DUPLICATE_LIB_OK=TRUE python3 -u scripts/run_hygiene_from_cache.py
```

### Environment

| Variable | Role |
|----------|------|
| `TIER_V3_OUTPUT_DIR` | Redirect decisions/cache/reports/clusters/rdf/mentions (use for debug so you do not wipe a live journal) |
| `TIER_V3_DATA_DIR` | Remap all `data/...` |
| `TIER_V3_JSON_DIR` | PACER JSON directory |
| `OLLAMA_HOST` | Ollama base URL |
| `TIER_V3_LLM_MODEL` | Tier3 model (default `qwen2.5:7b`; Colab Phase C uses `qwen2.5:14b`) |
| `TIER_V3_FAISS_THREADS` | FAISS OpenMP threads (**default `1`** — required; multi-thread drops pairs / can SIGSEGV with spaCy) |
| `TIER_V3_PREFLIGHT_TIMEOUT` | Ollama generate ping timeout seconds (Colab 14b cold-load: use ≥600–900) |
| `TIER_V3_TIER2_BACKEND` | e.g. `rapidfuzz` for CPU-only smoke |
| `KMP_DUPLICATE_LIB_OK=TRUE` | Suppresses OpenMP abort on macOS — **does not fix** FAISS; still pin threads to 1 |

### Liveness (important)

- **Poll `wc -l data/decisions/tier3_cache.jsonl`** (and/or journal mtime) — cache line count climbing means progress.
- Do **not** trust a quiet log file alone (stdout may be buffered; embeddings phase is silent for long stretches).
- Long jobs: start with `start_new_session=True` / `nohup`, optionally `caffeinate -dims` on Mac so sleep does not freeze Ollama.

### Crash recovery

1. Keep `tier3_cache.jsonl` (append-only; precious).
2. Re-run cascade with a **fresh journal** against the warm cache (expected: ~0 new LLM calls if the pair set is unchanged).
3. **`data/reports/archive/` is forensics-only** — inspect wiped/partial journals there; do **not** treat archive restore as the recovery path. Recovery = warm-cache re-run.

### Failure lessons (do not sanitize)

- **Journal wipe:** second `run_cascade` truncated the live journal while E2E was mid-Tier3 → corrupted Tier0 section. Archives under `data/reports/archive/` preserve forensics; recover by re-running with warm `tier3_cache.jsonl`.
- **Stuck-run false alarm:** process at 0% CPU was waiting on Ollama `poll`, not dead.
- **Barrier bug:** high-confidence LLM MATCH forced to UNCERTAIN → ~94% abstention and inflated entity count (~2790).
- **FAISS / OpenMP:** spaCy + multi-thread FAISS in one process → SIGSEGV or silent pair loss (942 vs 944). Fix: `TIER_V3_FAISS_THREADS=1`. See `data/runs/final_v3_7b_20260805/forensics_crash_path/FAISS_SIGSEGV_root_cause.md`.
- **Raw-surname name_gate:** trailing docket prose (`sentencing`, `web page`) made one judge look like two different surnames (and two judges look like one). Fix: corpus token profile + `resolve_surname` before compare.

---

*Last updated: 2026-08-12 (judges FINAL run tagged; firms frozen pending audit labels).*
