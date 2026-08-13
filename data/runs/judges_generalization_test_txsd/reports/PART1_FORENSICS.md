# Part 1 forensics — txsd recall gap (read-only)

Run: `data/runs/judges_generalization_test_txsd/`  
Raw dump: `reports/part1_forensics.json`  
**No engine/config changes were made.**

---

## 1. Docket text — confirmed same person

### Hanks (`txsd;;3:16-cr-00015`, `txsd;;3:18-cr-00027`)

Both dockets name **Judge George C. Hanks, Jr.** as the sitting district judge. Variants `george c hanks` / `george hanks` / `g c hanks` are NER truncations of that same string, not different people.

Examples:

- `3:16-cr-00015` 12/05/2016: *“(Signed by Judge George C Hanks, Jr.)”*
- `3:16-cr-00015` 11/16/2016: *“before Judge George C Hanks Jr Jury Trial…”*
- `3:18-cr-00027` 12/21/2018: *“transferred to the docket of Judge George C. Hanks, Jr.”*
- `3:18-cr-00027` 01/22/2019: *“before Judge George C Hanks Jr”*

**Verdict: confirmed split of one person across `ent_000000` (1970m) / `ent_000068` (3m) / `ent_000119` (1m).**

### Smith (`txsd;;4:17-cr-00516` and shared UCIDs)

Same hearing minutes name **Magistrate Judge Stephen Smith** (often glued as *“Stephen Smith Appearances”*). `stephen wm smith` / `s smith` / `stehen smith` are truncations/typos of that magistrate, frequently on the same docket as Palermo.

- `4:17-cr-00516` 08/03/2017: *“before Magistrate Judge Stephen Smith Appearances: AUSA…”*
- Same entry also: *“before Magistrate Judge Dena Hanovice Palermo”*

**Verdict: confirmed split** (`ent_000043` 100m / `ent_000053` 27m / `ent_000093` `s smith` 1m).

### Hanovice / Palermo (`txsd;;4:16-cr-00215`, `txsd;;3:20-cr-00019`)

Dockets consistently say **Magistrate Judge Dena Hanovice Palermo**. `dena hanovice` / `dena palermo` are truncated spans of that compound surname.

- `4:16-cr-00215`: *“before Magistrate Judge Dena Hanovice Palermo”* (many entries)

**Verdict: confirmed split** (`ent_000015` 324m / `ent_000050` 57m / `ent_000069` 3m).

---

## 2. Why the ambiguous band collapsed (5 pairs)

Cascade thresholds: candidate `min_similarity=0.72`, ambiguous `[0.72, 0.92)`, auto-merge `≥0.92`.  
Tier2 backend: **ollama+faiss**. Only **11 candidate pairs** / **1 ambiguous** / **1 LLM call** on 17,172 mentions.

| Pair | Shared Tier1 block? | Name RF | Embed IP (nomic, compact profile) | Barrier | What excluded it |
|------|---------------------|--------:|----------------------------------:|---------|------------------|
| janis jack ↔ janis graham jack | **yes** `txsd\|jack`, `txsd\|j\|j` | 1.000 | **0.9191** | none | IP just under 0.92 → *should* be ambiguous; never became a candidate |
| george hanks ↔ george c hanks | **yes** `txsd\|hanks`, `txsd\|g\|h` | 1.000 | **0.9481** | none | *should* auto-merge; never a candidate |
| g c hanks ↔ george c hanks | **yes** same | 0.875 | **0.9423** | **initial_heavy** on `g c hanks` | *should* be ambiguous (barrier blocks auto); never a candidate |
| stephen smith ↔ stephen wm smith | **yes** `txsd\|smith`, `txsd\|s\|s` | 1.000 | **0.9654** | none | *should* auto-merge; never a candidate |
| dena hanovice ↔ dena hanovice palermo | **NO** (`hanovice` vs `palermo`; `d\|h` vs `d\|p`) | 1.000 | **0.9627** | none | **no shared block** — Tier2 never sees the pair |
| hilda tagle ↔ hilda g tagle | **yes** `txsd\|tagle`, `txsd\|h\|t` | 1.000 | **0.9374** | none | *should* auto-merge; never a candidate |

`names_compatible` is **true** for all six (Hanovice via `shared_surname_token:hanovice`). UCID overlap exists for all.

### Root cause (generic FAISS candidate bug — not judge-specific)

`tier2_candidates` FAISS path:

1. Dedupes a block to **one mention ID per UF root** (`uniq`, often 2–5 IDs after Tier0).
2. Queries the **global** FAISS index with `top_k=25`.
3. Accepts a neighbor only if `mid_b in set(uniq)` — the exact representative ID, not “any mention in this block / same UF root”.

In txsd, `george c hanks` is **1970 mention vectors**. The 25 nearest global neighbors of `george hanks` are almost always *other instances* of that giant cluster, **none** of which are the single `uniq` representative ID. Filter drops them → **zero candidate** → ambiguous band empty.

Rapidfuzz fallback compares `uniq` pairwise and would have found these pairs (profile RF 0.75–0.88 already ≥0.72). FAISS path does not.

Hanovice is a **second**, independent miss: last-token surname blocking.

---

## 3. Identfix × A4 mega-entities

| Entity | Name | Mentions | UCIDs | Hygiene classify (in-memory) | Full-name mention in same UCID? |
|--------|------|----------:|------:|------------------------------|----------------------------------|
| `ent_000018` | `guillermo` | 295 | 45 | all single-token → `same_ucid_only` | **0** (no `guillermo r garcia` mention exists in batch) |
| `ent_000029` | `dorina` | 197 | 33 | same | **0** (no `dorina ramos` mention exists) |

`guillermo` / `dorina` are **not** in `COMMON_FIRST_NAMES`, but `is_low_information` still flags every single-token name → A4 `same_ucid_only`. That flag is **Tier2/Tier3 only**. Comment in `tiers.py`: *“A4 / pair_allowed is Tier2+Tier3 only — never block Tier0 exact keys.”*

**Cross-UCID glue (confirmed in journal):**

- `guillermo`: `tier0.exact_name_ucid` ×250 (within-case OK) + **`tier0.exact_name_office_court` ×44**
- Key: `["guillermo", "guillermo r garcia", "txsd"]`  
  Every `guillermo` mention has `office_name="guillermo r garcia"` (assigned-judge field copied onto docket NER hits). Rule has **no `min_name_tokens`**, so single-token × office_name × court merges across all 45 UCIDs.

Same pattern for dorina (`office_name="dorina ramos"`).

`ucid_anchor` cannot attach them: there is no full-name *mention* in the UCID, only `office_name`. Anchor runs after Tier0, so the mega-entity already exists.

---

## 4. FJC join failure

Cascade link stats (authoritative; mentions.jsonl does not persist `fjc_nid`):

| | Count |
|--|------:|
| linked_court_unique | 3,582 |
| linked_global_unique | 6 |
| unlinked | 13,584 |
| entities with any NID | **19 / 135** |

FJC row for Hanks: nid `1394776`, normalized **`george carol hanks`** (middle name spelled out; Jr comes from a separate FJC column that `_fjc_full_name` **does not read**).

| Query string | txsd exact hit? |
|--------------|-----------------|
| `george carol hanks` | **yes** → 1394776 |
| `george c hanks` / `george c hanks jr` / `george hanks` / `g c hanks` | **no** |
| `jeffrey vincent brown` | **yes** → 6840201 (`ent_000102`, 1 mention) |
| `jeffrey v brown` | **no** (`ent_000012`, 349m, unlinked) |

Linker is exact `normalized_name` (+ optional court) only. No initial expansion, no middle-name drop, no suffix column.

---

## 5. Compound surnames

Prefix-span **splits** (same-court, often same UCID):

| Shorter | n | Longer | n | UCID overlap? |
|---------|--:|--------|--:|---------------|
| dena hanovice `ent_000050` | 57 | dena hanovice palermo `ent_000015` | 324 | yes (many) |
| janis jack `ent_000071` | 2 | janis graham jack `ent_000041` | 115 | yes |
| hilda tagle `ent_000090` | 1 | hilda g tagle `ent_000022` | 233 | yes |
| (+ smith / hanks covered above) | | | | |

Also `ent_000005` Nelva Gonzales Ramos vs `nelva gonzales` last-token mismatch inside one entity; `ent_000004` Marina Garcia Marmolejo already unified in this run.

Last-token blocking is the miss: `hanovice` vs `palermo`.

---

## 6. Stripper dry-run (not applied)

Proposed trailing lexemes: `Appearances`, `recused`, `Dispositive`, plus bigram `Deft remanded`.

| | n |
|--|--:|
| Quarantine rows matching those tails | 70 |
| Would become `well_formed_person_name` after strip | **67** |
| Still invalid | 3 |

Examples that would be rescued (currently LLM-quarantined):

- `Stephen Smith Appearances` → `stephen smith`
- `Rolando Olvera recused` → `rolando olvera`
- `Nelva Gonzales Ramos Appearances` → `nelva gonzales ramos`
- `Christopher dos Santos Dispositive` → `christopher dos santos`

No config/engine edit was made; this is measurement only.

---

## 7. Fix plan — **STOP here for approval**

See `docs/PART1_FIX_PLAN.md`.
