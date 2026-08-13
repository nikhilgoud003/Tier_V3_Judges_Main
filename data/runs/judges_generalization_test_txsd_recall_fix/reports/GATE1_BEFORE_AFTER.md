# GATE 1 — txsd recall-fix before/after

**Before:** `/Users/nikhilgoudyeminedi/Desktop/SCALES/nikhil_test/Tier_V3/data/runs/judges_generalization_test_txsd` (untouched generalization test)
**After:** `/Users/nikhilgoudyeminedi/Desktop/SCALES/nikhil_test/Tier_V3/data/runs/judges_generalization_test_txsd_recall_fix` (A–E fixes: FAISS root-map, compound surname, `min_name_tokens:2` on office_court, FJC alias match, stripper tails)

## Headline

| | Before | After |
|--|-------:|------:|
| Mentions kept | 17172 | 17225 |
| Entities | 135 | 192 |
| Name-validity quarantine | 367 | 314 |
| Tail-class quarantine (Appearances/recused/Dispositive/Deft remanded) | 70 | 3 |

## After cascade stats

- Tier0 rules_fired: `{'fjc_nid_join': 9002, 'exact_normalized_name_same_ucid': 6834, 'exact_normalized_name_same_court': 1177, 'ucid_truncated_span': 1}`
- exact_name_office_court fires: `0`
- Tier2 candidates: `99` auto_merges=`12` ambiguous=`19`
- Tier3: calls=`0` errors=`0`
- FJC link: exact court `3762` + global `6` + alias court `5266` + alias global `0` / unlinked `8191`

## Hanks

### Before

| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |
|--------|-----------|--:|------:|----------|----------|-----------|
| `ent_000000` | `george c hanks` | 1970 | 119 | `george c hanks`, `george c hanks jr` | — | — |
| `ent_000068` | `george hanks` | 3 | 3 | `george hanks`, `george hanks jr` | — | — |
| `ent_000119` | `g c hanks` | 1 | 1 | `g c hanks` | — | — |


### After

| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |
|--------|-----------|--:|------:|----------|----------|-----------|
| `ent_000000` | `george c hanks` | 1974 | 119 | `g c hanks`, `george c hanks`, `george c hanks jr`, `george hanks`, `george hanks jr` | ['1394776'] | fjc_alias_match |


## Smith

### Before

| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |
|--------|-----------|--:|------:|----------|----------|-----------|
| `ent_000043` | `stephen smith` | 100 | 28 | `stephen smith` | — | — |
| `ent_000053` | `stephen wm smith` | 27 | 11 | `stephen w smith`, `stephen wm smith` | — | — |
| `ent_000093` | `s smith` | 1 | 1 | `s smith` | — | — |
| `ent_000116` | `stehen smith` | 1 | 1 | `stehen smith` | — | — |


### After

| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |
|--------|-----------|--:|------:|----------|----------|-----------|
| `ent_000032` | `stephen smith` | 139 | 28 | `stephen smith`, `stephen w smith`, `stephen wm smith` | — | — |
| `ent_000150` | `s smith` | 1 | 1 | `s smith` | — | — |
| `ent_000171` | `stehen smith` | 1 | 1 | `stehen smith` | — | — |

`stephen` + `wm` merged (139m). Residual splits: **`s smith`** (initial-heavy barrier, 1m) and **`stehen smith`** (typo, 1m). A first-pass global alias had falsely linked `s smith` → Sidney Oslin Smith Jr. (N.D. Ga. nid `1388011`); **closed** — aliases are now court-scoped only, and 2-token `{fi} {last}` forms are not generated. Re-cascade confirmed `s smith` has no NID.

## Hanovice/Palermo

### Before

| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |
|--------|-----------|--:|------:|----------|----------|-----------|
| `ent_000015` | `dena hanovice palermo` | 324 | 54 | `dena hanovice palermo` | — | — |
| `ent_000050` | `dena hanovice` | 57 | 18 | `dena hanovice` | — | — |
| `ent_000069` | `dena palermo` | 3 | 3 | `dena palermo` | — | — |


### After

| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |
|--------|-----------|--:|------:|----------|----------|-----------|
| `ent_000011` | `dena hanovice palermo` | 398 | 54 | `dena hanovice`, `dena hanovice palermo`, `dena palermo` | — | — |


## Jack

### Before

| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |
|--------|-----------|--:|------:|----------|----------|-----------|
| `ent_000041` | `janis graham jack` | 115 | 16 | `janis graham jack` | ['1382701'] | — |
| `ent_000071` | `janis jack` | 2 | 1 | `janis jack` | — | — |


### After

| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |
|--------|-----------|--:|------:|----------|----------|-----------|
| `ent_000040` | `janis graham jack` | 117 | 16 | `janis graham jack`, `janis jack` | ['1382701'] | fjc_alias_match, fjc_exact |


## Tagle

### Before

| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |
|--------|-----------|--:|------:|----------|----------|-----------|
| `ent_000022` | `hilda g tagle` | 233 | 31 | `hilda g tagle` | ['1390611'] | — |
| `ent_000090` | `hilda tagle` | 1 | 1 | `hilda tagle` | — | — |


### After

| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |
|--------|-----------|--:|------:|----------|----------|-----------|
| `ent_000021` | `hilda g tagle` | 234 | 31 | `hilda g tagle`, `hilda tagle` | ['1390611'] | fjc_alias_match, fjc_exact |


## Guillermo

### Before

| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |
|--------|-----------|--:|------:|----------|----------|-----------|
| `ent_000018` | `guillermo` | 295 | 45 | `guillermo` | — | — |


### After

| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |
|--------|-----------|--:|------:|----------|----------|-----------|
| `ent_000049` | `guillermo` | 33 | 1 | `guillermo` | — | — |
| `ent_000052` | `guillermo` | 21 | 1 | `guillermo` | — | — |
| `ent_000054` | `guillermo` | 20 | 1 | `guillermo` | — | — |
| `ent_000056` | `guillermo` | 13 | 1 | `guillermo` | — | — |
| `ent_000057` | `guillermo` | 13 | 1 | `guillermo` | — | — |
| `ent_000058` | `guillermo` | 12 | 1 | `guillermo` | — | — |
| `ent_000059` | `guillermo` | 12 | 1 | `guillermo` | — | — |
| `ent_000060` | `guillermo` | 12 | 1 | `guillermo` | — | — |
| `ent_000061` | `guillermo` | 12 | 1 | `guillermo` | — | — |
| `ent_000062` | `guillermo` | 11 | 1 | `guillermo` | — | — |
| `ent_000066` | `guillermo` | 9 | 1 | `guillermo` | — | — |
| `ent_000067` | `guillermo` | 9 | 1 | `guillermo` | — | — |
| `ent_000068` | `guillermo` | 9 | 1 | `guillermo` | — | — |
| `ent_000070` | `guillermo` | 8 | 1 | `guillermo` | — | — |
| `ent_000072` | `guillermo` | 8 | 1 | `guillermo` | — | — |
| `ent_000073` | `guillermo` | 8 | 1 | `guillermo` | — | — |
| `ent_000083` | `guillermo` | 6 | 1 | `guillermo` | — | — |
| `ent_000084` | `guillermo` | 6 | 1 | `guillermo` | — | — |
| `ent_000085` | `guillermo` | 5 | 1 | `guillermo` | — | — |
| `ent_000087` | `guillermo` | 5 | 1 | `guillermo` | — | — |
| `ent_000090` | `guillermo` | 4 | 1 | `guillermo` | — | — |
| `ent_000092` | `guillermo` | 4 | 1 | `guillermo` | — | — |
| `ent_000097` | `guillermo` | 4 | 1 | `guillermo` | — | — |
| `ent_000098` | `guillermo` | 4 | 1 | `guillermo` | — | — |
| `ent_000100` | `guillermo` | 4 | 1 | `guillermo` | — | — |
| `ent_000101` | `guillermo` | 4 | 1 | `guillermo` | — | — |
| `ent_000104` | `guillermo` | 3 | 1 | `guillermo` | — | — |
| `ent_000110` | `guillermo` | 3 | 1 | `guillermo` | — | — |
| `ent_000111` | `guillermo` | 3 | 1 | `guillermo` | — | — |
| `ent_000112` | `guillermo` | 3 | 1 | `guillermo` | — | — |
| `ent_000113` | `guillermo` | 3 | 1 | `guillermo` | — | — |
| `ent_000114` | `guillermo` | 3 | 1 | `guillermo` | — | — |
| `ent_000120` | `guillermo` | 2 | 1 | `guillermo` | — | — |
| `ent_000121` | `guillermo` | 2 | 1 | `guillermo` | — | — |
| `ent_000122` | `guillermo` | 2 | 1 | `guillermo` | — | — |
| `ent_000123` | `guillermo` | 2 | 1 | `guillermo` | — | — |
| `ent_000125` | `guillermo` | 2 | 1 | `guillermo` | — | — |
| `ent_000128` | `guillermo` | 2 | 1 | `guillermo` | — | — |
| `ent_000130` | `guillermo` | 2 | 1 | `guillermo` | — | — |
| `ent_000132` | `guillermo` | 2 | 1 | `guillermo` | — | — |
| `ent_000144` | `guillermo` | 1 | 1 | `guillermo` | — | — |
| `ent_000161` | `guillermo` | 1 | 1 | `guillermo` | — | — |
| `ent_000164` | `guillermo` | 1 | 1 | `guillermo` | — | — |
| `ent_000176` | `guillermo` | 1 | 1 | `guillermo` | — | — |
| `ent_000186` | `guillermo` | 1 | 1 | `guillermo` | — | — |


## Dorina

### Before

| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |
|--------|-----------|--:|------:|----------|----------|-----------|
| `ent_000029` | `dorina` | 197 | 33 | `dorina` | — | — |


### After

| entity | canonical | n | ucids | variants | fjc_nids | fjc_match |
|--------|-----------|--:|------:|----------|----------|-----------|
| `ent_000047` | `dorina` | 53 | 1 | `dorina` | — | — |
| `ent_000055` | `dorina` | 19 | 1 | `dorina` | — | — |
| `ent_000063` | `dorina` | 10 | 1 | `dorina` | — | — |
| `ent_000064` | `dorina` | 10 | 1 | `dorina` | — | — |
| `ent_000074` | `dorina` | 8 | 1 | `dorina` | — | — |
| `ent_000076` | `dorina` | 7 | 1 | `dorina` | — | — |
| `ent_000077` | `dorina` | 7 | 1 | `dorina` | — | — |
| `ent_000078` | `dorina` | 7 | 1 | `dorina` | — | — |
| `ent_000079` | `dorina` | 7 | 1 | `dorina` | — | — |
| `ent_000081` | `dorina` | 6 | 1 | `dorina` | — | — |
| `ent_000086` | `dorina` | 5 | 1 | `dorina` | — | — |
| `ent_000088` | `dorina` | 5 | 1 | `dorina` | — | — |
| `ent_000091` | `dorina` | 4 | 1 | `dorina` | — | — |
| `ent_000093` | `dorina` | 4 | 1 | `dorina` | — | — |
| `ent_000094` | `dorina` | 4 | 1 | `dorina` | — | — |
| `ent_000096` | `dorina` | 4 | 1 | `dorina` | — | — |
| `ent_000099` | `dorina` | 4 | 1 | `dorina` | — | — |
| `ent_000103` | `dorina` | 4 | 1 | `dorina` | — | — |
| `ent_000105` | `dorina` | 3 | 1 | `dorina` | — | — |
| `ent_000106` | `dorina` | 3 | 1 | `dorina` | — | — |
| `ent_000107` | `dorina` | 3 | 1 | `dorina` | — | — |
| `ent_000108` | `dorina` | 3 | 1 | `dorina` | — | — |
| `ent_000115` | `dorina` | 3 | 1 | `dorina` | — | — |
| `ent_000116` | `dorina` | 3 | 1 | `dorina` | — | — |
| `ent_000119` | `dorina` | 2 | 1 | `dorina` | — | — |
| `ent_000126` | `dorina` | 2 | 1 | `dorina` | — | — |
| `ent_000138` | `dorina` | 2 | 1 | `dorina` | — | — |
| `ent_000147` | `dorina` | 1 | 1 | `dorina` | — | — |
| `ent_000148` | `dorina` | 1 | 1 | `dorina` | — | — |
| `ent_000170` | `dorina` | 1 | 1 | `dorina` | — | — |
| `ent_000178` | `dorina` | 1 | 1 | `dorina` | — | — |
| `ent_000182` | `dorina` | 1 | 1 | `dorina` | — | — |
| `ent_000187` | `dorina` | 1 | 1 | `dorina` | — | — |


## Mega-entity resolution note

Guillermo/Dorina had **zero full-name mentions** in this sample (only `office_name` on docket NER hits). Office-name `ucid_anchor` was **deferred**. Expected after C: no cross-UCID single-token glue; per-UCID short-name entities (or still unattached). Not a fix failure if they do not attach to Guillermo R. Garcia / Dorina Ramos.

- Guillermo before: `{'exact_entities': [{'id': 'ent_000018', 'n': 295, 'ucids': 45, 'variants': ['guillermo']}], 'any_mention_entities': [{'id': 'ent_000018', 'name': 'guillermo', 'n': 295, 'ucids': 45, 'variants': ['guillermo']}]}`
- Guillermo after: `{'exact_entities': [{'id': 'ent_000049', 'n': 33, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000052', 'n': 21, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000054', 'n': 20, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000056', 'n': 13, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000057', 'n': 13, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000058', 'n': 12, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000059', 'n': 12, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000060', 'n': 12, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000061', 'n': 12, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000062', 'n': 11, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000066', 'n': 9, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000067', 'n': 9, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000068', 'n': 9, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000070', 'n': 8, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000072', 'n': 8, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000073', 'n': 8, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000083', 'n': 6, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000084', 'n': 6, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000085', 'n': 5, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000087', 'n': 5, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000090', 'n': 4, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000092', 'n': 4, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000097', 'n': 4, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000098', 'n': 4, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000100', 'n': 4, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000101', 'n': 4, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000104', 'n': 3, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000110', 'n': 3, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000111', 'n': 3, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000112', 'n': 3, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000113', 'n': 3, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000114', 'n': 3, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000120', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000121', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000122', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000123', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000125', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000128', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000130', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000132', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000144', 'n': 1, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000161', 'n': 1, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000164', 'n': 1, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000176', 'n': 1, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000186', 'n': 1, 'ucids': 1, 'variants': ['guillermo']}], 'any_mention_entities': [{'id': 'ent_000049', 'name': 'guillermo', 'n': 33, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000052', 'name': 'guillermo', 'n': 21, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000054', 'name': 'guillermo', 'n': 20, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000056', 'name': 'guillermo', 'n': 13, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000057', 'name': 'guillermo', 'n': 13, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000058', 'name': 'guillermo', 'n': 12, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000059', 'name': 'guillermo', 'n': 12, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000060', 'name': 'guillermo', 'n': 12, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000061', 'name': 'guillermo', 'n': 12, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000062', 'name': 'guillermo', 'n': 11, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000066', 'name': 'guillermo', 'n': 9, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000067', 'name': 'guillermo', 'n': 9, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000068', 'name': 'guillermo', 'n': 9, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000070', 'name': 'guillermo', 'n': 8, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000072', 'name': 'guillermo', 'n': 8, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000073', 'name': 'guillermo', 'n': 8, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000083', 'name': 'guillermo', 'n': 6, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000084', 'name': 'guillermo', 'n': 6, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000085', 'name': 'guillermo', 'n': 5, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000087', 'name': 'guillermo', 'n': 5, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000090', 'name': 'guillermo', 'n': 4, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000092', 'name': 'guillermo', 'n': 4, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000097', 'name': 'guillermo', 'n': 4, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000098', 'name': 'guillermo', 'n': 4, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000100', 'name': 'guillermo', 'n': 4, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000101', 'name': 'guillermo', 'n': 4, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000104', 'name': 'guillermo', 'n': 3, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000110', 'name': 'guillermo', 'n': 3, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000111', 'name': 'guillermo', 'n': 3, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000112', 'name': 'guillermo', 'n': 3, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000113', 'name': 'guillermo', 'n': 3, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000114', 'name': 'guillermo', 'n': 3, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000120', 'name': 'guillermo', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000121', 'name': 'guillermo', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000122', 'name': 'guillermo', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000123', 'name': 'guillermo', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000125', 'name': 'guillermo', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000128', 'name': 'guillermo', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000130', 'name': 'guillermo', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000132', 'name': 'guillermo', 'n': 2, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000144', 'name': 'guillermo', 'n': 1, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000161', 'name': 'guillermo', 'n': 1, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000164', 'name': 'guillermo', 'n': 1, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000176', 'name': 'guillermo', 'n': 1, 'ucids': 1, 'variants': ['guillermo']}, {'id': 'ent_000186', 'name': 'guillermo', 'n': 1, 'ucids': 1, 'variants': ['guillermo']}]}`
- Dorina before: `{'exact_entities': [{'id': 'ent_000029', 'n': 197, 'ucids': 33, 'variants': ['dorina']}], 'any_mention_entities': [{'id': 'ent_000029', 'name': 'dorina', 'n': 197, 'ucids': 33, 'variants': ['dorina']}]}`
- Dorina after: `{'exact_entities': [{'id': 'ent_000047', 'n': 53, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000055', 'n': 19, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000063', 'n': 10, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000064', 'n': 10, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000074', 'n': 8, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000076', 'n': 7, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000077', 'n': 7, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000078', 'n': 7, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000079', 'n': 7, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000081', 'n': 6, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000086', 'n': 5, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000088', 'n': 5, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000091', 'n': 4, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000093', 'n': 4, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000094', 'n': 4, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000096', 'n': 4, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000099', 'n': 4, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000103', 'n': 4, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000105', 'n': 3, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000106', 'n': 3, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000107', 'n': 3, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000108', 'n': 3, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000115', 'n': 3, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000116', 'n': 3, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000119', 'n': 2, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000126', 'n': 2, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000138', 'n': 2, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000147', 'n': 1, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000148', 'n': 1, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000170', 'n': 1, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000178', 'n': 1, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000182', 'n': 1, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000187', 'n': 1, 'ucids': 1, 'variants': ['dorina']}], 'any_mention_entities': [{'id': 'ent_000047', 'name': 'dorina', 'n': 53, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000055', 'name': 'dorina', 'n': 19, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000063', 'name': 'dorina', 'n': 10, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000064', 'name': 'dorina', 'n': 10, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000074', 'name': 'dorina', 'n': 8, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000076', 'name': 'dorina', 'n': 7, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000077', 'name': 'dorina', 'n': 7, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000078', 'name': 'dorina', 'n': 7, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000079', 'name': 'dorina', 'n': 7, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000081', 'name': 'dorina', 'n': 6, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000086', 'name': 'dorina', 'n': 5, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000088', 'name': 'dorina', 'n': 5, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000091', 'name': 'dorina', 'n': 4, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000093', 'name': 'dorina', 'n': 4, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000094', 'name': 'dorina', 'n': 4, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000096', 'name': 'dorina', 'n': 4, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000099', 'name': 'dorina', 'n': 4, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000103', 'name': 'dorina', 'n': 4, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000105', 'name': 'dorina', 'n': 3, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000106', 'name': 'dorina', 'n': 3, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000107', 'name': 'dorina', 'n': 3, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000108', 'name': 'dorina', 'n': 3, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000115', 'name': 'dorina', 'n': 3, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000116', 'name': 'dorina', 'n': 3, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000119', 'name': 'dorina', 'n': 2, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000126', 'name': 'dorina', 'n': 2, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000138', 'name': 'dorina', 'n': 2, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000147', 'name': 'dorina', 'n': 1, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000148', 'name': 'dorina', 'n': 1, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000170', 'name': 'dorina', 'n': 1, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000178', 'name': 'dorina', 'n': 1, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000182', 'name': 'dorina', 'n': 1, 'ucids': 1, 'variants': ['dorina']}, {'id': 'ent_000187', 'name': 'dorina', 'n': 1, 'ucids': 1, 'variants': ['dorina']}]}`
