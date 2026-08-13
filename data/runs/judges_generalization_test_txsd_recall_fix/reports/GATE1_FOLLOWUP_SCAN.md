# GATE 1 follow-up scan — single-token fragmentation + compound truncation

Run: `data/runs/judges_generalization_test_txsd_recall_fix/` (192 entities, 17,225 mentions)

---

## 1. Single-token fragmentation (beyond Guillermo / Dorina)

Single-token *mentions* in batch: **502**. Distinct single-token *names*: **guillermo, dorina, marina, alberto, gonzalez**.

| Token | Cross-UCID fragment ents? | Ents | Mentions | UCIDs | Full-name anchor mention in batch? | office_name on mentions |
|-------|---------------------------|-----:|---------:|------:|------------------------------------|-------------------------|
| `guillermo` | **yes** | **45** | 295 | 45 | **none** (no `guillermo r garcia` mention) | all `guillermo r garcia` |
| `dorina` | **yes** | **33** | 198 | 33 | **none** (no `dorina ramos` mention) | `dorina ramos` (+1 appearances) |
| `alberto` | no (1 UCID) | 1 | 4 | 1 | no | `alberto garcia` / `alberto jr garcia` |
| `marina` | no — already attached | 0 extra | 4 | — | yes → `ent_000004` marina garcia marmolejo | `marina garcia` |
| `gonzalez` | no — already attached | 0 extra | 1 | — | yes → `ent_000005` nelva gonzales | `gonzalez ramos` |

**Other fragmented single-token judge names in this 900-file batch: 0.**

Guillermo/Dorina are the entire cross-UCID single-token problem here. `min_name_tokens:2` correctly stopped the unsafe Tier0 glue; nothing else in this sample is similarly shattered.

---

## 2. Middle-name-as-surname truncation (Quiroga / Toliver pattern)

These are **not missed splits**. They are **already one entity each**. The cross-surname invariant fires because last-token surnames differ after a correct compound merge — same flag Hanovice/Palermo now has.

### Within-entity last-token disagreement (full 192)

| Entity | n | Variants | Last tokens | Class |
|--------|--:|----------|-------------|--------|
| `ent_000004` | 729 | marina / garcia marmolejo / marina garcia marmolejo | marina, marmolejo | compound prefix (known, allowed) |
| `ent_000005` | 599 | nelva gonzales / nelva gonzalez / gonzalez | gonzales, gonzalez | spelling, edit-distance 1 |
| **`ent_000006`** | **576** | **diana song + diana song quiroga** | song, quiroga | **compound prefix — merged** |
| `ent_000011` | 398 | dena hanovice / palermo / full | hanovice, palermo | compound prefix (fix B, approved) |
| **`ent_000082`** | **6** | **renee harris + renee harris toliver** | harris, toliver | **compound prefix — merged** |
| `ent_000118` | 2 | miguel alejandro + miguel alejandro morales | alejandro, morales | compound prefix — merged |

**Unmerged G+M vs G+M+L pairs in the 192:** 1 only — `stephen wm` (1m) vs `stephen smith` (typo/initial fragment, not compound surname).

Fix B’s last-2 block keys **did** put Song/Quiroga and Harris/Toliver in the same block; Tier2/prefix-span then merged them. The invariant still treats last-token mismatch as “cross-surname.”

---

## 3. Recommendation (decide before Part 2)

**Quiroga / Toliver — log as known limitation of the last-token cross-surname *check*, not an ER miss.** Optional later: invariant excuses prefix-span compounds (generic; would also quiet Hanovice/Marina/Morales). No merge fix needed.

**Guillermo / Dorina — log as known limitation in PROJECT.md; do not ship an evidence-gated cross-UCID single-token merge before Part 2.**

Why defer:
- This batch has **no other** cross-UCID single-token fragments — not a silent epidemic.
- Proposed rails (co-mentions, adjacent case numbers, clerk codes) are new engine surface, not a config tweak; easy to false-merge two Guillermos if they ever coexist.
- Every mention already carries `office_name` = assigned judge. Using that cross-UCID without a uniqueness gate *is* the strong key we just banned; with a court-uniqueness gate it would re-fuse these 45+33 (likely correct *here*) but reopens A4. That design belongs with **firms / office_name semantics** (already deferred from Part 1 item C).
- Honest PROJECT.md caveat: *single-token docket NER with no full-name mention in the UCID stays per-case; cross-case attach needs richer evidence (future).*

Hanks / Smith / Hanovice / Jack / Tagle remain signed off.
