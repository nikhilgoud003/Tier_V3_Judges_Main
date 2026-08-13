# No-hardcoding / generality proof — **not a judges closure deliverable**

**Moved out of judges sign-off.** Firms was pulled into judges closure in error. Keep this file + `data/runs/firms_generality_proof/` as notes. Canonical pointer: [`docs/FUTURE_WORK_FIRMS_NOTES.md`](FUTURE_WORK_FIRMS_NOTES.md).

Judges closure uses only the **extraction-layer** walker proof: [`docs/GENERIC_WALKER_REGRESSION_PROOF.md`](GENERIC_WALKER_REGRESSION_PROOF.md) (byte-identical mentions). Full cross-entity-type generality, including blocking, is **not** claimed.

---

# Original GATE 2 write-up (2026-08-13, archived here)

**Date:** 2026-08-13  
**Claim (firms experiment, not judges sign-off):** Judges and firms share one extract walker + one cascade/cluster/RDF engine. Firms ran on `configs/firms.yaml` with **zero edits** to `engine/tiers.py`, `engine/cluster.py`, `engine/provenance.py`, `engine/rdf_emit.py`.

## 1. Judges extract is the generic walker

Hardcoded `path == "judge"` / `referred_judges` / `parties[].judge` / `docket[].docket_text` branches are **gone**. `extract_from_case` dispatches every enabled source with `kind ∈ {string_or_null, list_of_strings, ner_span}` through `walk_path` (`engine/path_extract.py`).

There is **no** `entity_type == "firm"` / `== "judge"` branch in `engine/extract.py`. Counsel negative-list and `office_name` default are yaml:

| Key | judges.yaml | firms.yaml |
|-----|-------------|------------|
| `extraction.negative_evidence.apply_counsel_names` | `true` | `false` |
| `extraction.office_name_default` | `null` → normalized_name | `raw` |

`$index` = innermost `[]` index; judges carry uses `$party_index`.

**Regression:** `docs/GENERIC_WALKER_REGRESSION_PROOF.md`  
Walker extract vs `data/runs/judges_pilot_recall_fix/mentions/judges_mentions.jsonl`:

- **byte-identical** sha256 `98c7cfe0e5afe9dc34eff2e0cefcf686ae3fd7f043481d84fa4e9417d1cfcedd` (11,544 mentions / 17,014,596 bytes)
- quarantine + transfer clues also byte-identical

## 2. Firms E2E on the same engine

Run: `data/runs/firms_generality_proof/`  
Report: `data/runs/firms_generality_proof/reports/FIRMS_RUN_REPORT.md`

| | |
|--|--|
| Mentions | 4817 (byte-identical to archived `firms_pilot_v1`) |
| Entities | 2016 |
| Tier3 | **OK** (97 calls, 0 errors) |
| RDF | `rdf/firms.ttl` |

Extract path: `parties[].counsel[].entity_info.office_name` + `derive_fields.domain: email_domain` — walker only.

## 3. Engine core untouched during firms (file hashes)

`data/runs/firms_generality_proof/reports/engine_untouched_hashes.json`

| File | sha256 (pre-firms = post-firms) | bytes |
|------|----------------------------------|------:|
| `engine/tiers.py` | `dc40e5d5be486914b42411beb42984ba422bf8df054549955bdf8fc11f1258c5` | 70112 |
| `engine/cluster.py` | `7fe933c657fa4e35f6dd2e502c55a66a30c6c663238f63cde26f2e675fec2446` | 7557 |
| `engine/provenance.py` | `52d93dac8d6ab97e4fd51315798f92f52b9b8522a6fa5153b572bdeb468e413b` | 1856 |
| `engine/rdf_emit.py` | `1d4f7a1abc721f2ee5c5bfbf622b9418b04cefa469fbb9c361cb78339cd2bdb5` | 8529 |

`unchanged_during_firms_e2e`: **true**

`git diff` vs **HEAD** still shows Part 1 A–E recall work on `tiers.py` / `cluster.py` / `rdf_emit.py`. That predates Part 2. Firms did not add hunks.

## 4. What is *not* hardcoded (and what still looks type-specific)

- Tier0 firms rules (`office_domain`, `office_address`, `office_phone`, `biglaw_subclass`) are **yaml conjunctions** + generic `match.require: office_class_equals_big_law` parser (pre-existing, not firms-only Python).
- Office classification is `office_classification` patterns + `data/external/firms_biglaw_cores.txt`.
- Tier3 prompt is `prompts/tier3_adjudicate_firms.txt` (path in yaml), same JSON schema as judges.
- Clustering `id_prefix: SF`, RDF `entity_class: LawFirm` — config.

## 5. Known limitations — reported, not silently patched

1. **Tier1 template no-op (pre-existing).** `build_profile_blocks` only substitutes `{court}`, `{surname}`, `{initials}`, `{year}`. Firms yaml `{domain}`, `{phone}`, `{office_class}`, `{name_prefix}` KeyError → skipped. **Did not fix** (would be an engine change; STOP rule). Consequence: domain/phone blocking does not fire; residual + surname/court blocks only. Contributes to domain-split / multi-domain invariant counts.
2. **Invariant violations (no gold):** 45 multi-domain entities, 131 domain-split, 27 address+phone splits. See `reports/firms_verify.json`. Includes true rebrands (`formanwatkins.com` / `fpwk.com`) and generic `"attorney at law"` glue. Evidence-gated cross-UCID / office_name merge remains **deferred** (user: firms phase design when office_name data is in play — do not invent it twice).
3. **Duplicate mention_ids (pre-existing).** 4817 rows → 4061 unique IDs (570 colliding IDs). Hash omits counsel_enum; same office_name on one party repeats. Not introduced by walker re-point (identical to `firms_pilot_v1`).
4. **Quiroga / Toliver vs Hanovice.** Compound/middle-name entities that are *correctly merged* can trip a last-token-as-surname audit heuristic. That is **not** the Hanovice truncation bug. Noted here so PROJECT.md §5 does not conflate them. Guillermo/Dorina single-token per-UCID fragmentation (45 + 33 in the 900-file txsd batch, zero other single-token victims) stays a §5 limitation; evidence-gated cross-UCID merge deferred.

## 6. Tests added

- `tests/test_path_extract.py` — header/party/docket walk + `$index`
- `tests/test_judges_generic_walker.py` — judges extract via walker on a synthetic case

## GATE 2 stop

Part 3 (Tentris reload + SPARQL) does **not** start until this gate is signed off.
