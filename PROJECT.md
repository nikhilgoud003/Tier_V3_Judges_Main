# Tier_V3 — Judges (PACER entity resolution)

Config-driven 4-tier early-exit cascade (Tier0 strong keys → Tier1 blocks → Tier2 FAISS/rapidfuzz → Tier3 LLM) for **federal PACER judge mentions**. First entity type closed: **judges only**.

This document is the judges write-up for review. Firms / parties / counsel are **out of scope**; see [`docs/FUTURE_WORK_FIRMS_NOTES.md`](docs/FUTURE_WORK_FIRMS_NOTES.md).

---

## 1. Headline numbers

**Run of record (txsd-recall-fixed pilot):** [`data/runs/judges_pilot_recall_fix/`](data/runs/judges_pilot_recall_fix/)

Gold: `data/gold/SEL_pilot1000.jsonl` + `JEL_pilot1000.jsonl` (research_dev header/parties). Phase E vs `judges_final`: **no regression**.

| Metric | Value |
|--------|------:|
| Mentions kept | **11,544** |
| Entities | **896** |
| Gold alignment | **99.06%** (1157 / 1168) |
| Pairwise P / R / F1 | **1.000 / 0.9999 / 1.000** |
| B³ F1 | **0.9996** (recomputed on this run — not copied from `judges_final`) |
| False negatives | **1** (cross-court `robert g james`, known) |
| False positives | **0** |
| Tentris triples (`:9080`) | **137,024** |
| Judge IRIs in KG | **896** |

**B³ provenance:** Phase E was re-run against `judges_pilot_recall_fix` output (`reports/phase_e/phase_e_eval.json` → `"run_dir": ".../judges_pilot_recall_fix"`, `"b3_shared_universe": {"precision": 1.0, "recall": 0.9991, "f1": 0.9996, "n_mentions": 1157}`). The number matches `judges_final` (Δ = 0 in `PILOT_PHASE_E_DELTA.md`); it was **not** carried forward unaudited.

Evidence: `reports/phase_e/phase_e_eval.md`, `reports/PILOT_PHASE_E_DELTA.md`, `reports/phase_f/`.

Prior labeled run (`data/runs/judges_final/`, 11,539 mentions / 907 entities) remains archived. Recall-fix recascade is the live KG and the Phase E check against gold.

---

## 2. Human audit

Labeled on `judges_final` (150 stratified decisions). Garcia false-merge was then root-caused and closed in engine; recall-fix pilot still keeps Guillermo / Marina split.

| Verdict | Count |
|---------|------:|
| Correct | **149** |
| Wrong | **1** (`dec_00010603` — `guillermo r garcia` ↔ `marina garcia`) |
| Can't tell | **0** |
| Accuracy | **99.3%** |

**Wrong decision — closed:** given-name incompatibility in `names_compatible()`; Tier2 `name_gate` NO_MATCH; Tier0 UCID span rules reunite Marina variants. Recall-fix still splits Guillermo (43) from Marina (25). **Victor R. Garcia** (`ent_000132`, 22 mentions, W.D. Tex. only — e.g. `txwd;;2:16-cr-00088`) is a **third, real person** (different given name + different district from S.D. Tex. Guillermo R. Garcia); the given-name gate correctly keeps him out of both clusters, not a leftover of the audit bug.

Artifacts: `data/runs/judges_final/reports/human_audit_packet_COMPLETED.md`, `human_audit_results.json`.

---

## 3. Txsd generalization (GATE 1)

Held-out S.D. Tex. batch (~900 files), not in the pilot gold universe. Fixes A–E (FAISS UF-root + exhaustive small-block pairs, compound-surname last-1/last-2 blocking, `min_name_tokens:2` on `exact_name_office_court`, court-scoped FJC aliases, trailing-lexeme stripper). Independently verified: Hanks, Smith, Hanovice, Jack, Tagle.

| Group | Before | After |
|-------|--------|--------|
| George C. Hanks | 3 ents (1970+3+1) | **1** ent, 1974m, FJC `1394776` (`fjc_alias_match`) |
| Stephen / Wm Smith | 4 ents | `stephen`+`wm` **merged** (139m); residual `s smith` (1m, barrier) + `stehen smith` (typo, 1m) |
| Dena Hanovice Palermo | 3 ents | **1** ent, 398m |
| Janis Graham Jack | 2 ents | **1** ent, 117m, FJC `1382701` |
| Hilda G. Tagle | 2 ents | **1** ent, 234m, FJC `1390611` |

Full tables: `data/runs/judges_generalization_test_txsd_recall_fix/reports/GATE1_BEFORE_AFTER.md`.

**Quiroga / Toliver vs Hanovice (do not confuse).**  
`diana song` + `diana song quiroga` (576m) and `renee harris` + `renee harris toliver` (6m) are **correctly merged compound / middle-name entities**. A last-token-as-surname audit heuristic false-flags them as “cross-surname.” That is **not** the Hanovice-style **truncation** bug (span cut so the middle token was treated as the surname and never blocked with the full form). No ER fix needed for Quiroga/Toliver.

---

## 4. Extraction-layer no-hardcoding proof

Judges extract no longer has hardcoded `path == "judge"` / `referred_judges` / `parties[].judge` / `docket[].docket_text` branches. All `configs/judges.yaml` sources go through `engine.path_extract.walk_path` (`string_or_null`, `list_of_strings`, `ner_span`).

Re-extract on pilot 1000 vs last known-good recall-fix mentions:

| Artifact | n | sha256 | identical |
|----------|--:|--------|-----------|
| `judges_mentions.jsonl` | 11,544 | `98c7cfe0e5afe9dc34eff2e0cefcf686ae3fd7f043481d84fa4e9417d1cfcedd` | **byte-identical** |
| quarantine + transfer clues | 226 / 546 | (see proof) | **byte-identical** |

Write-up: [`docs/GENERIC_WALKER_REGRESSION_PROOF.md`](docs/GENERIC_WALKER_REGRESSION_PROOF.md).

**Honest scope.** This is proof for the **extraction stage** only.

> ### Full cross-entity-type generality — including the **blocking stage** (`build_profile_blocks` still only substitutes `{court}/{surname}/{initials}/{year}`) — is **not demonstrated** and is **not part of judges closure.**
>
> It is planned as the **first firms milestone, separately, after judges sign-off.** Notes: [`docs/FUTURE_WORK_FIRMS_NOTES.md`](docs/FUTURE_WORK_FIRMS_NOTES.md).

---

## 5. Known limitations (judges)

1. **Guillermo / Dorina (single-token, no full-name mention in the sample fragment).** In the 900-file txsd batch: **45** Guillermo ents + **33** Dorina ents, each one UCID; **zero other** cross-UCID single-token victims. `min_name_tokens:2` correctly stopped unsafe Tier0 glue. Evidence-gated cross-UCID merge is **deferred** to the firms phase, where real `office_name` data exists to design it once. Not a silent defect and not a blocker for judges close.

2. **Quiroga / Toliver** — correctly merged compounds; last-token audit heuristic ≠ Hanovice truncation (§3).

3. **Cross-court homonym FN** — `robert g james` (lawd vs nmd). Same-court Tier0 cannot merge; Tier4/RAG deferred.

4. **Gold scope** — Phase E gold is header/parties on pilot 1000, not full docket-line coverage. 11 unmatched gold rows are extraction/normalization edge cases outside the aligned universe.

5. **Scale** — pilot 1000 + one txsd generalization batch. Full-corpus run is next after sign-off.

6. **Line-entry negative list** — 2 pre-existing counsel-like line_entry mentions in entities (same class as `judges_final`); candidate for quarantine at scale.

7. **Extraction generality ≠ cascade generality** — walker byte-diff is extraction-only (§4).

---

## 6. Live KG + SPARQL acceptance

TTL regenerated from recall-fix mentions + entities + decisions: `data/runs/judges_pilot_recall_fix/rdf/judges.ttl`.

Tentris **0.22.5+beta** datastore: `data/tentris_judges_recall_fix_data` (replaces the live pre-fix `:9080` load). Archive kept: `data/tentris_judges_final_data`. Endpoint: `http://127.0.0.1:9080/sparql`.

| Check | Result |
|-------|--------|
| `SELECT (COUNT(*) AS ?c) WHERE { ?s ?p ?o }` | **137024** |
| `COUNT(DISTINCT ?judge)` `a pacer:Judge` | **896** |
| (a) Tier3 MERGE with conf &lt; 80 | **0 bindings** |
| (b) Zagel evidence trail | **100 bindings** (LIMIT) |
| (c) Entities per court | **86 courts** (top: ilnd 73, paed 70, cacd 35, nysd 33, txsd 32) |

Full raw JSON: `data/runs/judges_pilot_recall_fix/reports/phase_f/tentris_sparql_raw.json`.

### (a) raw

```json
{"head":{"vars":["dec","method","conf","decision","rationale","from","to"]},"results":{"bindings":[]}}
```

### (b) raw (first binding; 100 total)

```json
{
  "judge": {"type": "uri", "value": "http://scales-kg.org/id/judge/SJ000020"},
  "pref": {"type": "literal", "value": "James B. Zagel"},
  "sjid": {"type": "literal", "value": "SJ000020"},
  "mention": {"type": "uri", "value": "http://scales-kg.org/id/mention/mnt_130bd54a6a01e35d"},
  "mname": {"type": "literal", "value": "James B. Zagel"},
  "case": {"type": "uri", "value": "http://scales-kg.org/id/case/ilnd%3B%3B1%3A08-cv-04169"},
  "ucid": {"type": "literal", "value": "ilnd;;1:08-cv-04169"},
  "dec": {"type": "uri", "value": "http://scales-kg.org/id/resolution/dec_00002174"},
  "method": {"type": "literal", "value": "tier0.fjc_nid_join"},
  "conf": {"type": "literal", "value": "100"},
  "rationale": {"type": "literal", "value": "Same FJC NID 1390251"}
}
```

Complete 100-row SPARQL JSON: `reports/phase_f/tentris_b_evidence_trail_named_judge.json`.

### (c) raw

```json
{"head":{"vars":["court","n_entities"]},"results":{"bindings":[{"court":{"type":"literal","value":"ilnd"},"n_entities":{"type":"literal","value":"73","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"paed"},"n_entities":{"type":"literal","value":"70","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"cacd"},"n_entities":{"type":"literal","value":"35","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"nysd"},"n_entities":{"type":"literal","value":"33","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"txsd"},"n_entities":{"type":"literal","value":"32","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"cand"},"n_entities":{"type":"literal","value":"26","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"flmd"},"n_entities":{"type":"literal","value":"25","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"njd"},"n_entities":{"type":"literal","value":"23","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"gand"},"n_entities":{"type":"literal","value":"23","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"azd"},"n_entities":{"type":"literal","value":"22","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"flsd"},"n_entities":{"type":"literal","value":"22","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"nyed"},"n_entities":{"type":"literal","value":"21","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"txwd"},"n_entities":{"type":"literal","value":"20","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"ohsd"},"n_entities":{"type":"literal","value":"17","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"casd"},"n_entities":{"type":"literal","value":"17","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"txnd"},"n_entities":{"type":"literal","value":"17","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"caed"},"n_entities":{"type":"literal","value":"14","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"scd"},"n_entities":{"type":"literal","value":"14","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"cod"},"n_entities":{"type":"literal","value":"14","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"nmd"},"n_entities":{"type":"literal","value":"14","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"mad"},"n_entities":{"type":"literal","value":"14","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"nywd"},"n_entities":{"type":"literal","value":"13","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"mnd"},"n_entities":{"type":"literal","value":"13","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"txed"},"n_entities":{"type":"literal","value":"12","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"pamd"},"n_entities":{"type":"literal","value":"12","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"ohnd"},"n_entities":{"type":"literal","value":"12","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"wawd"},"n_entities":{"type":"literal","value":"12","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"nvd"},"n_entities":{"type":"literal","value":"11","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"laed"},"n_entities":{"type":"literal","value":"11","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"mdd"},"n_entities":{"type":"literal","value":"11","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"ksd"},"n_entities":{"type":"literal","value":"10","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"moed"},"n_entities":{"type":"literal","value":"10","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"vaed"},"n_entities":{"type":"literal","value":"9","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"mssd"},"n_entities":{"type":"literal","value":"9","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"lawd"},"n_entities":{"type":"literal","value":"8","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"mied"},"n_entities":{"type":"literal","value":"8","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"nynd"},"n_entities":{"type":"literal","value":"7","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"kywd"},"n_entities":{"type":"literal","value":"7","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"tnmd"},"n_entities":{"type":"literal","value":"7","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"ord"},"n_entities":{"type":"literal","value":"7","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"insd"},"n_entities":{"type":"literal","value":"7","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"gasd"},"n_entities":{"type":"literal","value":"7","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"tnwd"},"n_entities":{"type":"literal","value":"7","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"akd"},"n_entities":{"type":"literal","value":"6","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"ctd"},"n_entities":{"type":"literal","value":"6","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"lamd"},"n_entities":{"type":"literal","value":"6","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"prd"},"n_entities":{"type":"literal","value":"6","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"dcd"},"n_entities":{"type":"literal","value":"6","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"ilsd"},"n_entities":{"type":"literal","value":"6","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"ncmd"},"n_entities":{"type":"literal","value":"5","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"idd"},"n_entities":{"type":"literal","value":"5","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"hid"},"n_entities":{"type":"literal","value":"5","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"tned"},"n_entities":{"type":"literal","value":"5","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"iasd"},"n_entities":{"type":"literal","value":"5","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"iand"},"n_entities":{"type":"literal","value":"5","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"mowd"},"n_entities":{"type":"literal","value":"4","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"sdd"},"n_entities":{"type":"literal","value":"4","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"gud"},"n_entities":{"type":"literal","value":"4","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"wvsd"},"n_entities":{"type":"literal","value":"4","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"wiwd"},"n_entities":{"type":"literal","value":"4","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"flnd"},"n_entities":{"type":"literal","value":"4","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"innd"},"n_entities":{"type":"literal","value":"4","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"oknd"},"n_entities":{"type":"literal","value":"4","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"msnd"},"n_entities":{"type":"literal","value":"3","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"pawd"},"n_entities":{"type":"literal","value":"3","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"nced"},"n_entities":{"type":"literal","value":"3","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"almd"},"n_entities":{"type":"literal","value":"3","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"gamd"},"n_entities":{"type":"literal","value":"3","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"mtd"},"n_entities":{"type":"literal","value":"3","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"alnd"},"n_entities":{"type":"literal","value":"3","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"utd"},"n_entities":{"type":"literal","value":"3","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"kyed"},"n_entities":{"type":"literal","value":"3","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"okwd"},"n_entities":{"type":"literal","value":"3","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"arwd"},"n_entities":{"type":"literal","value":"2","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"ared"},"n_entities":{"type":"literal","value":"2","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"vid"},"n_entities":{"type":"literal","value":"2","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"vawd"},"n_entities":{"type":"literal","value":"2","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"wied"},"n_entities":{"type":"literal","value":"2","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"ilcd"},"n_entities":{"type":"literal","value":"2","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"ndd"},"n_entities":{"type":"literal","value":"2","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"med"},"n_entities":{"type":"literal","value":"2","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"rid"},"n_entities":{"type":"literal","value":"2","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"ncwd"},"n_entities":{"type":"literal","value":"2","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"wvnd"},"n_entities":{"type":"literal","value":"1","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"waed"},"n_entities":{"type":"literal","value":"1","datatype":"http://www.w3.org/2001/XMLSchema#integer"}},{"court":{"type":"literal","value":"nhd"},"n_entities":{"type":"literal","value":"1","datatype":"http://www.w3.org/2001/XMLSchema#integer"}}]}}
```

---

## 7. What to evaluate (and what not to)

**Evaluate:** `data/runs/judges_pilot_recall_fix/` + this `PROJECT.md`.

**Do not use for judges evaluation:** `data/clusters/judges_entities.jsonl`, `data/runs/judges_clean_v2/`, `data/runs/final_v3_14b_identfix/`, `data/runs/firms_generality_proof/`, **`data/tentris_judges_final_data/`** (archived pre-fix Tentris load — stale KG; live store is `data/tentris_judges_recall_fix_data/`).

`data/runs/judges_final/` is the audit-labeled archive (Garcia packet). Live KG and Phase E run of record is **recall-fix**.
