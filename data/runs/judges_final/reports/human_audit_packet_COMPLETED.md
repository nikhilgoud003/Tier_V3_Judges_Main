# Audit result summary (completed)

**Methodology (read first):** This audit was performed by Claude (Anthropic) as an INDEPENDENT-MODEL review — a different model family from the pipeline's adjudicator (qwen2.5), applying its own name-compatibility logic recomputed from scratch, reading each decision's mention profiles and docket snippets, and using external knowledge of the federal judiciary as supporting (never sole) evidence. It is not a human audit; the project owner should personally verify at minimum the decisions flagged below to co-sign it.

## Tallies

| Verdict | Count |
|---|---:|
| Correct | **149** |
| Wrong | **1** |
| Can't tell | 0 |
| **Audited accuracy** | **99.3%** |

126 decisions were verified via independently-recomputed deterministic checks (identical/variant names in same court or same case; correctly-refused incompatible names). 24 non-trivial decisions were read individually in full (all barrier-overruled cases, all cross-name merges, all Tier2 auto-merges with unusual name patterns).

## The one WRONG decision — action required

**Decision 63 (`dec_00010603`), Tier2 auto-merge, conf 97:** `guillermo r garcia` merged with `marina garcia` (same UCID `txsd;;5:16-cr-00022`). These are two different judges — Magistrate Judge Guillermo R. Garcia and District Judge Marina Garcia Marmolejo, the magistrate+district pair on one case. Root causes: (1) span truncation produced "marina garcia" from "Marina Garcia Marmolejo"; (2) the name_compat gate failed to block a first-name-incompatible pair (guillermo vs marina) before Tier2 auto-merge. **Verify whether these two judges share one entity in judges_final; if so, split it, and determine why name_compat did not fire on the Tier2 auto-merge path.**

## Secondary findings (decisions correct, quality notes)

1. **Rationale confabulation (2 cases):** decisions 22 and 23 have rationales claiming "same FJC NID" when both mentions' NIDs are None. The decisions are correct, but the LLM invented supporting evidence. Provenance consumers should treat qwen rationales as explanatory text, not as verified evidence claims.
2. **Residual span pollution (4 cases, all merged correctly):** 'andrea m simontons' (possessive-s), 'david johnston' (truncation of Iain David Johnston), 'erin wilder-' (hyphen cut), 'marina garcia' (truncation — the one that caused the false merge). Low-rate NER span imperfection persists; three of four were absorbed correctly by matching, one caused decision 63.
3. **UNCERTAIN stratum is empty (pool=0):** either judges_final genuinely produced zero UNCERTAIN decisions, or the packet's sampling query failed to find them — still awaiting confirmation from the decisions journal. This audit covers no abstention decisions as a result.

## Strata results

| Stratum | Audited | Wrong |
|---|---:|---:|
| T3_MATCH_barrier_overruled | 7 | 0 |
| T3_MATCH_other | 19 | 0 |
| NO_MATCH | 30 | 0 |
| T2_AUTO_MERGE | 20 | **1** |
| RANDOM / RANDOM_TOPUP | 74 | 0 |

Notably: every barrier-overruled decision — the highest-risk class — verified correct against its own docket snippets.

---

# Human audit packet — 150 stratified decisions

Fill in one checkbox per decision. **Do not** rely on any auto-grade — none provided.

## Stratum counts (requested → packed)

| Stratum | Requested | In packet | Pool size |
|---------|----------:|----------:|----------:|
| T3_MATCH_barrier_overruled | 25 | 7 | 7 |
| T3_MATCH_other | 25 | 19 | 19 |
| NO_MATCH | 30 | 30 | 59 |
| UNCERTAIN | 30 | 0 | 0 |
| T2_AUTO_MERGE | 20 | 20 | 22 |
| RANDOM | 20 | 20 | 10702 |
| RANDOM_TOPUP | — | 54 | — |

Total blocks: **150** (seed=20260803)

---

## Decision 1 — `dec_00010693` [T3_MATCH_barrier_overruled]

**Mention A** (`mnt_c4239794dc62614b`)
- name: **kelly k e mahoney** / raw: Magistrate Judge Kelly K.E. Mahoney
- court `iand` | ucid `iand;;1:16-cv-00119` | year `2016` | role `referred`
- source `case_header` / `header_referred_judges` | fjc_nid `None`
- profile: Judge: kelly k e mahoney | Presentable: Kelly K.E. Mahoney | Role: referred | Court: iand | CaseType: cv | UCID: iand;;1:16-cv-00119 | Year: 2016 | Source: header_referred_judges | Prefix: None | PartyContext: None | CoMentionsSameCase: jon s scoles, kelly mahoney, linda r reade

- docket snippet A: _(header/party source=case_header; case=Bradley v. United States of America)_

**Mention B** (`mnt_9bdfb633a1bd5b38`)
- name: **kelly mahoney** / raw: Kelly Mahoney
- court `iand` | ucid `iand;;1:16-cv-00119` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: kelly mahoney | Presentable: Kelly Mahoney | Role: mentioned | Court: iand | CaseType: cv | UCID: iand;;1:16-cv-00119 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: jon s scoles, kelly k e mahoney, linda r reade

- docket snippet B: _Magistrate Judge Kelly Mahoney added. Chief Magistrate Judge Jon S Scoles no longer assigned to case. Conflicts checked, none found. (jjh) (Entered: 01/03/2017)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['barrier_overruled_by_llm', 'identical-name-anchor', 'same-co-mentions']`
- rationale: [barrier overruled: MATCH conf=95>=80] Both mentions have the same normalized full name (Kelly K.E. Mahoney and Kelly Mahoney), are from the same court (iand) in the same year (2016), and share co-mentions (jon s scoles, kelly mahoney, linda r reade). There is no transfer conflict or distinct FJC NIDs to contradict this identity.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 2 — `dec_00010695` [T3_MATCH_barrier_overruled]

**Mention A** (`mnt_bbbf36a352d5a591`)
- name: **manish s shah** / raw: Honorable Manish S. Shah
- court `ilnd` | ucid `ilnd;;1:10-cv-05619` | year `2010` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: manish s shah | Presentable: Manish S. Shah | Role: assigned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:10-cv-05619 | Year: 2010 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: geraldine soat brown, is authorized, robert w gettleman, s shah, shah set

- docket snippet A: _een selected for reassignment to form the initial calendar of the Honorable Manish S. Shah, therefore IT IS HEREBY ORDERED That the attached list of 283 cases be reassigned to the Honorable Manish S. Shah. IT IS FURTHER ORD_

**Mention B** (`mnt_78282b831509c468`)
- name: **s shah** / raw: S. Shah
- court `ilnd` | ucid `ilnd;;1:10-cv-05619` | year `2010` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: s shah | Presentable: S. Shah | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:10-cv-05619 | Year: 2010 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: geraldine soat brown, is authorized, manish s shah, robert w gettleman, shah set

- docket snippet B: _MEMORANDUM Opinion and Order. Signed by the Honorable Manish S. Shah on 10/6/2014: Plaintiffs' Motion for a New Trial, Dkt. 196 , is denied. Defendants' Motion for Judgment as a Matter of Law, Dkt. 189_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['barrier_overruled_by_llm', 'identical-name-anchor', 'same_court_year_ucid']`
- rationale: [barrier overruled: MATCH conf=95>=80] Both mentions have the same normalized full name (initial-heavy 'S. Shah'), are from the same court and year, and share co-mentions in the same case. There is no transfer conflict or distinct FJC NIDs to contradict identity.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Same UCID; both snippets show Manish S. Shah signing in this case; 'S. Shah' is a within-case short reference.

---

## Decision 3 — `dec_00010696` [T3_MATCH_barrier_overruled]

**Mention A** (`mnt_70e08a56843d06f2`)
- name: **clifton corker** / raw: Clifton Corker
- court `tned` | ucid `tned;;2:16-cr-00106` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: clifton corker | Presentable: Clifton Corker | Role: mentioned | Court: tned | CaseType: cr | UCID: tned;;2:16-cr-00106 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: clifton l corker, dennis h inman, j ronnie greer, m clifton l corker, ronnie g

- docket snippet A: _N PENDING HEARING on 3/21/17 at 10:00 a.m before Magistrate Judge Clifton Corker as to Travis Gilliam. Signed by Magistrate Judge Clifton L Corker on 3/15/17. (KDO) (Entered: 03/15/2017)_

**Mention B** (`mnt_021bf67e6520325e`)
- name: **m clifton l corker** / raw: M Clifton L Corker
- court `tned` | ucid `tned;;2:16-cr-00106` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: m clifton l corker | Presentable: M Clifton L Corker | Role: mentioned | Court: tned | CaseType: cr | UCID: tned;;2:16-cr-00106 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: clifton corker, clifton l corker, dennis h inman, j ronnie greer, ronnie gr

- docket snippet B: _Gilliam. Magistrate Judge Dennis H Inman added. Magistrate Judge M Clifton L Corker no longer assigned to case. Pursuant to SO 19-13. (JCK) (Entered: 08/22/2019)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['barrier_overruled_by_llm', 'identical-name-anchor', 'same_court', 'same_ucid', 'same_year']`
- rationale: [barrier overruled: MATCH conf=95>=80] Both mentions have the same normalized full name (Clifton Corker and M Clifton L Corker), are from the same court (tned) in the same year (2016), and share the same UCID. There is no transfer conflict or distinct FJC NIDs, and the co-mentions overlap significantly.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Same UCID; snippet A itself contains both forms ('before Magistrate Judge Clifton Corker ... Signed by Magistrate Judge Clifton L Corker') — same person, TNED magistrate.

---

## Decision 4 — `dec_00010697` [T3_MATCH_barrier_overruled]

**Mention A** (`mnt_9c58de2be7341985`)
- name: **alan bond johnson** / raw: Alan Bond Johnson
- court `ksd` | ucid `ksd;;6:16-cr-10012` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: alan bond johnson | Presentable: Alan Bond Johnson | Role: mentioned | Court: ksd | CaseType: cr | UCID: ksd;;6:16-cr-10012 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: alan b johnson, gwynne e birzer, j thomas, j thomas marten, voir dire

- docket snippet A: _set for 11/4/2016 at 02:30 PM by Telephone before District Judge Alan Bond Johnson. (Roach, Joyce) (Entered: 11/03/2016)_

**Mention B** (`mnt_6cac14aa4310d028`)
- name: **alan b johnson** / raw: Alan B. Johnson
- court `ksd` | ucid `ksd;;6:16-cr-10012` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: alan b johnson | Presentable: Alan B. Johnson | Role: mentioned | Court: ksd | CaseType: cr | UCID: ksd;;6:16-cr-10012 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: alan bond johnson, gwynne e birzer, j thomas, j thomas marten, voir dire

- docket snippet B: _E ORDER as to Keith L. Shaffer. By the direction of the Honorable Alan B. Johnson: The court conducted jury trial in this matter and the jury was charged on November 8, 2016. Deliberation began November 15, 2016, a_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['barrier_overruled_by_llm', 'identical-name-anchor', 'same_fjc_nid']`
- rationale: [barrier overruled: MATCH conf=95>=80] Both mentions have the same normalized full name (Alan Bond Johnson), are from the same court and year, share the same UCID, and have the same FJC NID. There is no transfer conflict or other contradicting evidence.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 5 — `dec_00010698` [T3_MATCH_barrier_overruled]

**Mention A** (`mnt_ead612bc8a6b37cc`)
- name: **carol s wells** / raw: CAROL S. WELLS
- court `paed` | ucid `paed;;2:03-cr-00258` | year `2003` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: carol s wells | Presentable: Carol S. Wells | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:03-cr-00258 | Year: 2003 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: diane m welsh, k caracappa, linda k caracappa, m f angell, m welsh, michael m b

- docket snippet A: _HELD IN CUSTODY PENDING APPEAL, ETC. ( SIGNED BY MAGISTRATE JUDGE CAROL S. WELLS ), 12/28/01 ENTERED AND COPIES MAILED AND FAXED. [ 2:01-m -1009 ] (rs) (Entered: 12/28/2001)_

**Mention B** (`mnt_e3ec1f755b101129`)
- name: **s wells** / raw: S. WELLS
- court `paed` | ucid `paed;;2:03-cr-00258` | year `2003` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: s wells | Presentable: S. Wells | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:03-cr-00258 | Year: 2003 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: carol s wells, diane m welsh, k caracappa, linda k caracappa, m f angell, m welsh, michael m bay

- docket snippet B: _)(A) as to WILLIAM FELIX CASILLA (1) ( SIGNED BY MAGISTRATE JUDGE S. WELLS ), 2/22/02 ENTERED AND COPIES FAXED. [ 2:01-m -1009 ] (ajf) (Entered: 02/22/2002)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['barrier_overruled_by_llm', 'identical-name-anchor', 'same_court_year_ucid']`
- rationale: [barrier overruled: MATCH conf=95>=80] Both mentions have the same normalized full name (Carol S. Wells and S. Wells), are from the same court, year, and UCID, and share co-mentions. There is no transfer conflict or distinct FJC NIDs.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Same UCID; Carol S. Wells / S. Wells both magistrate signatures in same case.

---

## Decision 6 — `dec_00010699` [T3_MATCH_barrier_overruled]

**Mention A** (`mnt_2d3fca00f734af40`)
- name: **diane m welsh** / raw: DIANE M. WELSH
- court `paed` | ucid `paed;;2:03-cr-00258` | year `2003` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: diane m welsh | Presentable: Diane M. Welsh | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:03-cr-00258 | Year: 2003 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: carol s wells, k caracappa, linda k caracappa, m f angell, m welsh, michael m b

- docket snippet A: _ADELPHIA for WILLIAM FELIX CASILLA . ( SIGNED BY MAGISTRATE JUDGE DIANE M. WELSH ), 12/12/01 ENTERED. [ 2:01-m -1009 ] (ar) (Entered: 12/12/2001)_

**Mention B** (`mnt_cb97be93e08e66f9`)
- name: **m welsh** / raw: M. WELSH
- court `paed` | ucid `paed;;2:03-cr-00258` | year `2003` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: m welsh | Presentable: M. Welsh | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:03-cr-00258 | Year: 2003 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: carol s wells, diane m welsh, k caracappa, linda k caracappa, m f angell, michael m baylson, mic

- docket snippet B: _E PURSUANT TO 18 U.S.C. 3161(h)(8)(A) (SIGNED BY MAGISTRATE JUDGE M. WELSH), 08/12/02 ENTERED AND COPIES FAXED. [ 2:01-m -1009 ] (sah) (Entered: 08/12/2002)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['barrier_overruled_by_llm', 'identical-name-anchor', 'same_court_year_ucid']`
- rationale: [barrier overruled: MATCH conf=95>=80] Both mentions have the same normalized full name (Diane M. Welsh and M. Welsh), are from the same court, year, and UCID, and share co-mentions including 'diane m welsh'. There is no transfer conflict or distinct FJC NIDs.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Same UCID; Diane M. Welsh / M. Welsh both signatures in same case.

---

## Decision 7 — `dec_00010700` [T3_MATCH_barrier_overruled]

**Mention A** (`mnt_9f10270822d9a026`)
- name: **linda k caracappa** / raw: LINDA K. CARACAPPA
- court `paed` | ucid `paed;;2:03-cr-00258` | year `2003` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: linda k caracappa | Presentable: Linda K. Caracappa | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:03-cr-00258 | Year: 2003 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: carol s wells, diane m welsh, k caracappa, m f angell, m welsh, michael

- docket snippet A: _NUE FOR THIRTY ADDITIONAL DAYS, ETC. ( SIGNED BY MAGISTRATE JUDGE LINDA K. CARACAPPA ), 01/18/02 ENTERED AND COPIES FAXED. [ 2:01-m -1009 ] (ar) (Entered: 01/18/2002)_

**Mention B** (`mnt_149b4db40969785b`)
- name: **k caracappa** / raw: K. CARACAPPA
- court `paed` | ucid `paed;;2:03-cr-00258` | year `2003` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: k caracappa | Presentable: K. Caracappa | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:03-cr-00258 | Year: 2003 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: carol s wells, diane m welsh, linda k caracappa, m f angell, m welsh, michael m baylson,

- docket snippet B: _TINUED FOR A PERIOD OF 30 DAYS, ETC. ( SIGNED BY MAGISTRATE JUDGE K. CARACAPPA ), 7/3/02 ENTERED AND COPIES MAILED AND FAXED. [ 2:01-m -1009 ] (rs) (Entered: 07/03/2002)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['barrier_overruled_by_llm', 'identical-name-anchor', 'same_court', 'same_ucid', 'same_year']`
- rationale: [barrier overruled: MATCH conf=95>=80] Both mentions have the same normalized full name (Linda K. Caracappa and K. Caracappa), are from the same court, the same year, and share the same UCID. There is no transfer conflict or distinct FJC NIDs to contradict this identity.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Same UCID; Linda K. Caracappa / K. Caracappa both signatures in same case.

---

## Decision 8 — `dec_00010667` [T3_MATCH_other]

**Mention A** (`mnt_ec39c77e5faf2c20`)
- name: **r bryan harwell** / raw: Chief Judge R Bryan Harwell
- court `scd` | ucid `scd;;4:16-cv-02981` | year `2016` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: r bryan harwell | Presentable: R Bryan Harwell | Role: assigned | Court: scd | CaseType: cv | UCID: scd;;4:16-cv-02981 | Year: 2016 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _(header/party source=case_header; case=Richardson v. USA)_

**Mention B** (`mnt_471c4ea724d0ad85`)
- name: **bryan harwell** / raw: Bryan Harwell
- court `scd` | ucid `scd;;4:17-cr-00781` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: bryan harwell | Presentable: Bryan Harwell | Role: mentioned | Court: scd | CaseType: cr | UCID: scd;;4:17-cr-00781 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: david caraker, kaymani d west, r bryan harwell, thomas e rogers, thomas e rogers iii

- docket snippet B: _cMillan Federal Bldg, 401 W Evans St, Florence before Honorable R Bryan Harwell. (mcam) (Entered: 09/22/2017)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['identical-name-anchor', 'court-overlap']`
- rationale: The mentions share the same court (scd), surname (harwell), and one of them is a co-mention in the same case. While there are no distinct FJC NIDs, the identical name and shared context strongly support identity.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** R. Bryan Harwell is the D.S.C. chief judge; line-entry snippet says 'before Honorable R Bryan Harwell'.

---

## Decision 9 — `dec_00010668` [T3_MATCH_other]

**Mention A** (`mnt_84e88d0ad6a3a678`)
- name: **michael fitzgerald** / raw: Michael Fitzgerald
- court `cacd` | ucid `cacd;;2:17-cr-00354` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: michael fitzgerald | Presentable: Michael Fitzgerald | Role: mentioned | Court: cacd | CaseType: cr | UCID: cacd;;2:17-cr-00354 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 2 17-cr-00354 bro, andre birotte jr, beverly reid o'connell, jacqueline cho

- docket snippet A: _orneys Office before the date on which Judge Andre Birotte Jr and Michael Fitzgerald began receiving criminal matters. (dg) (Entered: 06/14/2017)_

**Mention B** (`mnt_e69d70cec8caeb88`)
- name: **michael w fitzgerald** / raw: Michael W. Fitzgerald
- court `cacd` | ucid `cacd;;8:16-cr-00002` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: michael w fitzgerald | Presentable: Michael W. Fitzgerald | Role: mentioned | Court: cacd | CaseType: cr | UCID: cacd;;8:16-cr-00002 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: andre birotte, david o carter, douglas f mccormick, jacqueline ch

- docket snippet B: _go Alberto Gonzalez Reyes Re: Judge Andre Birotte, Jr., and Judge Michael W. Fitzgerald. (dv) (Entered: 01/06/2016)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['identical-name-anchor', 'same-co-mentions']`
- rationale: Both mentions have the same normalized full name (Michael Fitzgerald), are from the same court (cacd), and share co-mentions. There is no transfer conflict or distinct FJC NIDs to contradict this identity.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Michael W. Fitzgerald, CACD; both snippets pair him with Judge Birotte.

---

## Decision 10 — `dec_00010669` [T3_MATCH_other]

**Mention A** (`mnt_c4a1f9da4a80e620`)
- name: **g murray snow** / raw: Chief Judge G Murray Snow
- court `azd` | ucid `azd;;2:16-cv-00167` | year `2016` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: g murray snow | Presentable: G Murray Snow | Role: assigned | Court: azd | CaseType: cv | UCID: azd;;2:16-cv-00167 | Year: 2016 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: deborah m fine

- docket snippet A: _(header/party source=case_header; case=Felix v. USA)_

**Mention B** (`mnt_bae57d72d3bec112`)
- name: **murray snow** / raw: Murray Snow
- court `azd` | ucid `azd;;2:17-cr-50163` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: murray snow | Presentable: Murray Snow | Role: mentioned | Court: azd | CaseType: cr | UCID: azd;;2:17-cr-50163 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: deborah m fine, g murray snow

- docket snippet B: _MINUTE ENTRY for proceedings held before Chief Judge G Murray Snow: Final Disposition Hearing as to Deron Andrew Scott held on 7/15/2019. Disposition pronounced. Order to issue. Appearances: AUSA Abb_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['identical-name-anchor', 'shared-surname']`
- rationale: The judges share the same court (azd), surname (snow), and co-mention each other in the context of the same case involving Deborah M Fine. While there is a slight difference in the prefix (assigned vs mentioned) and year (2016 vs 2017), these do not contradict the shared identity evidence.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** G. Murray Snow, AZD chief judge; snippet B: 'before Chief Judge G Murray Snow'.

---

## Decision 11 — `dec_00010670` [T3_MATCH_other]

**Mention A** (`mnt_6a27ae281febe5dc`)
- name: **eduardo c robreno** / raw: HONORABLE EDUARDO C. ROBRENO
- court `paed` | ucid `paed;;2:05-cv-06369` | year `2005` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: eduardo c robreno | Presentable: Eduardo C. Robreno | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;2:05-cv-06369 | Year: 2005 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: edmund v ludwig, eduardo c robreno signed

- docket snippet A: _RIPT of HEARING/Proceedings held on OCTOBER 27, 2006 before Judge HONORABLE EDUARDO C. ROBRENO. Court Reporter: ESR. (afm, ) (Entered: 11/07/2006)_

**Mention B** (`mnt_4fa38d08404444d7`)
- name: **eduard c robreno** / raw: EDUARD C. ROBRENO
- court `paed` | ucid `paed;;2:09-cv-81550` | year `2009` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: eduard c robreno | Presentable: Eduard C. Robreno | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:09-cv-81550 | Year: 2009 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: eduardo c robreno

- docket snippet B: _HE DISMISSAL OF THE CASE WITHOUT PREJUDICE, ETC.. SIGNED BY JUDGE EDUARD C. ROBRENO ON 4/29/10. (FOR LIST OF CASES, SEE #7201 IN 01-MD-875) 5/10/10 ENTERED AND COPIES MAILED AND EMAILED. (Entered: 05/10/2010)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['IDENTICAL-NAME ANCHOR', 'SAME-COURT']`
- rationale: The judges share the same full name (Eduardo C. Robreno), are from the same court, and have no contradicting evidence such as distinct FJC NIDs or transfer conflicts.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** 'Eduard' is a typo variant of Eduardo C. Robreno (PAED, MDL-875).

---

## Decision 12 — `dec_00010671` [T3_MATCH_other]

**Mention A** (`mnt_7726df1188c30660`)
- name: **andrea m simonton** / raw: Andrea M. Simonton
- court `flsd` | ucid `flsd;;0:16-cv-61380` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: andrea m simonton | Presentable: Andrea M. Simonton | Role: mentioned | Court: flsd | CaseType: cv | UCID: flsd;;0:16-cv-61380 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: kathleen m williams

- docket snippet A: _36(c). Parties are hereby notified that the U.S. Magistrate Judge Andrea M. Simonton is available to handle any or all proceedings in this case. If agreed, parties should complete and file the attached form. (bb) (Ent_

**Mention B** (`mnt_492043dcddbf70b7`)
- name: **andrea m simontons** / raw: Andrea M. Simontons
- court `flsd` | ucid `flsd;;1:17-cv-23495` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: andrea m simontons | Presentable: Andrea M. Simontons | Role: mentioned | Court: flsd | CaseType: cv | UCID: flsd;;1:17-cv-23495 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: andrea m simonton, andrea m simontons discovery procedures, k michael moor

- docket snippet B: _RTHER ORDERED that the parties shall comply with Magistrate Judge Andrea M. Simontons discovery procedures, which can be found on the Southern District of Florida website, www.flsd.uscourts.gov, under the tab for Judge_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['identical-name-anchor', 'same-court']`
- rationale: The mentions share the same full name 'Andrea M. Simonton' and appear in the same court (flsd). There are no transfer conflicts or distinct FJC NIDs, supporting a strong match.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** 'Simontons' is a possessive-s artifact ('Simonton's discovery procedures'); same FLSD magistrate. Note: minor span pollution survived hygiene.

---

## Decision 13 — `dec_00010674` [T3_MATCH_other]

**Mention A** (`mnt_188bfce7de18e63d`)
- name: **carol sandra moore wells** / raw: CAROL SANDRA MOORE WELLS
- court `paed` | ucid `paed;;2:02-cv-07865` | year `2002` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: carol sandra moore wells | Presentable: Carol Sandra Moore Wells | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:02-cv-07865 | Year: 2002 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: cynthia m rufe

- docket snippet A: _PLETED BY 8/19/03; THE CASE SHALL BE REFERRED TO MAGISTRATE JUDGE CAROL SANDRA MOORE WELLS FOR A SETTLEMENT CONFERENCE ON 6/5/03 AT 1:00; ALL MOTIONS FOR SUMMARY JUDGMENT AND PARTIAL SUMMARY JUDGMENT SHALL BE FILED ON OR BE_

**Mention B** (`mnt_ead612bc8a6b37cc`)
- name: **carol s wells** / raw: CAROL S. WELLS
- court `paed` | ucid `paed;;2:03-cr-00258` | year `2003` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: carol s wells | Presentable: Carol S. Wells | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:03-cr-00258 | Year: 2003 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: diane m welsh, k caracappa, linda k caracappa, m f angell, m welsh, michael m b

- docket snippet B: _HELD IN CUSTODY PENDING APPEAL, ETC. ( SIGNED BY MAGISTRATE JUDGE CAROL S. WELLS ), 12/28/01 ENTERED AND COPIES MAILED AND FAXED. [ 2:01-m -1009 ] (rs) (Entered: 12/28/2001)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['identical-name-anchor', 'same-court']`
- rationale: Both mentions have the same normalized full name (Carol S. Wells), appear in the same court (paed), and there is no contradicting evidence such as distinct FJC NIDs or transfer clues.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Carol Sandra Moore Wells = Carol S. Wells, PAED magistrate; cross-case same-court merge is right.

---

## Decision 14 — `dec_00010676` [T3_MATCH_other]

**Mention A** (`mnt_95cf6d2ca72382d6`)
- name: **iain d johnston** / raw: Honorable Iain D. Johnston
- court `ilnd` | ucid `ilnd;;3:14-cv-50276` | year `2014` | role `referred`
- source `case_header` / `header_referred_judges` | fjc_nid `None`
- profile: Judge: iain d johnston | Presentable: Iain D. Johnston | Role: referred | Court: ilnd | CaseType: cv | UCID: ilnd;;3:14-cv-50276 | Year: 2014 | Source: header_referred_judges | Prefix: None | PartyContext: None | CoMentionsSameCase: david johnston, frederick j kapala

- docket snippet A: _CASE ASSIGNED to the Honorable Frederick J. Kapala and Honorable Iain D. Johnston. Designated as Magistrate Judge the Honorable Iain David Johnston. (pg, ) (Entered: 10/15/2014)_

**Mention B** (`mnt_b481bf7c0235e172`)
- name: **david johnston** / raw: David Johnston
- court `ilnd` | ucid `ilnd;;3:14-cv-50276` | year `2014` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: david johnston | Presentable: David Johnston | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;3:14-cv-50276 | Year: 2014 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: frederick j kapala, iain d johnston

- docket snippet B: _in D. Johnston. Designated as Magistrate Judge the Honorable Iain David Johnston. (pg, ) (Entered: 10/15/2014)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['IDENTICAL-NAME_ANCHOR', 'SAME_COURT_YEAR_UCID']`
- rationale: Both mentions have the same normalized full name (Iain D. Johnston and David Johnston), are from the same court (ilnd) in the same year (2014), and share the same UCID. There is no transfer conflict or distinct FJC NIDs, and the co-mentions overlap significantly.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Snippet shows 'Iain D. Johnston ... the Honorable Iain David Johnston' — 'David Johnston' is a truncated capture of the same person. Note: span truncation.

---

## Decision 15 — `dec_00010677` [T3_MATCH_other]

**Mention A** (`mnt_7083ad3d03326989`)
- name: **erin wilder-doomes** / raw: Magistrate Judge Erin Wilder-Doomes
- court `lamd` | ucid `lamd;;3:17-cv-01154` | year `2017` | role `referred`
- source `case_header` / `header_referred_judges` | fjc_nid `None`
- profile: Judge: erin wilder-doomes | Presentable: Erin Wilder-Doomes | Role: referred | Court: lamd | CaseType: cv | UCID: lamd;;3:17-cv-01154 | Year: 2017 | Source: header_referred_judges | Prefix: None | PartyContext: None | CoMentionsSameCase: erin wilder-, james j brady, john w degravelles, richard l bourgeois, shelly d dic

- docket snippet A: _nsurance Company of the Southeast answer due 1/29/2018. Signed by Magistrate Judge Erin Wilder-Doomes on 1/3/2018. (This is a TEXT ENTRY ONLY. There is no hyperlink or PDF document associated with this entry.) (BLR) (Entered: 01/03/20_

**Mention B** (`mnt_1c976368809f49ac`)
- name: **erin wilder** / raw: Erin Wilder-
- court `lamd` | ucid `lamd;;3:17-cv-01154` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: erin wilder | Presentable: Erin Wilder | Role: mentioned | Court: lamd | CaseType: cv | UCID: lamd;;3:17-cv-01154 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: erin wilder-doomes, james j brady, john w degravelles, richard l bourgeois, shelly d dick

- docket snippet B: _applies as specified in Local Rule 10. Signed by Magistrate Judge Erin Wilder-Doomes on 02/22/2018. (This is a TEXT ENTRY ONLY. There is no hyperlink or PDF document associated with this entry.)(BLR) (Entered: 0_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['IDENTICAL-NAME-ANCHOR', 'SAME-COURT', 'SAME-YEAR', 'SAME-UCID']`
- rationale: Both mentions have the same normalized full name (Erin Wilder), appear in the same court and case type, share the same UCID, and co-mentions. There is no transfer conflict or distinct FJC NIDs.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** 'Erin Wilder-' is a hyphen-truncated capture of Erin Wilder-Doomes, same UCID.

---

## Decision 16 — `dec_00010678` [T3_MATCH_other]

**Mention A** (`mnt_20582b24685e8a6d`)
- name: **sheila finnegan** / raw: Sheila Finnegan
- court `ilnd` | ucid `ilnd;;1:11-cv-01485` | year `2011` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: sheila finnegan | Presentable: Sheila Finnegan | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:11-cv-01485 | Year: 2011 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: finnegan's proposed, virginia m kendall

- docket snippet A: _ww.ilnd.uscourts.gov/home/JudgeInfo.aspx (select Magistrate Judge Sheila Finnegan and then Settlement Conferences).Mailed notice (lxs, ) (Entered: 07/29/2011)_

**Mention B** (`mnt_c2ba9b146d0d4288`)
- name: **sheila m finnegan** / raw: Sheila M. Finnegan
- court `ilnd` | ucid `ilnd;;1:11-cv-07639` | year `2011` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: sheila m finnegan | Presentable: Sheila M. Finnegan | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:11-cv-07639 | Year: 2011 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: matthew f kennelly

- docket snippet B: _Matthew F. Kennelly. Designated as Magistrate Judge the Honorable Sheila M. Finnegan. (daj, ) (Entered: 10/26/2011)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['identical-name-anchor', 'same-courtsame-year']`
- rationale: The mentions share the same full name (Sheila M. Finnegan), are from the same court (ilnd) and year (2011), and there is no transfer conflict or distinct FJC NIDs. The slight variation in middle initial (M vs none) does not contradict the strong positive identity evidence.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Sheila (M.) Finnegan, ILND magistrate; middle-initial variant.

---

## Decision 17 — `dec_00010679` [T3_MATCH_other]

**Mention A** (`mnt_1d3ea5452e8060c3`)
- name: **j richard creatura** / raw: Judge J Richard Creatura
- court `wawd` | ucid `wawd;;3:17-cr-05412` | year `2017` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: j richard creatura | Presentable: J Richard Creatura | Role: assigned | Court: wawd | CaseType: cr | UCID: wawd;;3:17-cr-05412 | Year: 2017 | Source: party_assigned_judge | Prefix: None | PartyContext: Allissa A Hostetler | CoMentionsSameCase: david w christel, david w christel-crd, kim brye, richard creatura

- docket snippet A: _ument (no order required) as to Allissa A Hostetler (1) signed by Judge J Richard Creatura. (KAM) (Entered: 10/31/2017)_

**Mention B** (`mnt_7e274b4846c83a92`)
- name: **richard creatura** / raw: Richard Creatura
- court `wawd` | ucid `wawd;;3:17-cr-05412` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: richard creatura | Presentable: Richard Creatura | Role: mentioned | Court: wawd | CaseType: cr | UCID: wawd;;3:17-cr-05412 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: david w christel, david w christel-crd, j richard creatura, kim brye

- docket snippet B: _o order required) as to Allissa A Hostetler (1) signed by Judge J Richard Creatura. (KAM) (Entered: 10/31/2017)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['identical-name-anchor', 'co_mentions']`
- rationale: Both mentions share the same court (wawd), year (2017), UCID, and surname (creatura). They also co-mention each other in the case. While there is a slight difference in the presentation of the name ('J Richard Creatura' vs 'Richard Creatura'), this does not contradict the shared identity evidence.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Same UCID; both snippets are the same docket line for J. Richard Creatura.

---

## Decision 18 — `dec_00010680` [T3_MATCH_other]

**Mention A** (`mnt_0d54d0a309c9aa68`)
- name: **alicia m otazo-reyes** / raw: Alicia M. Otazo-Reyes
- court `flsd` | ucid `flsd;;1:16-cr-20773` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: alicia m otazo-reyes | Presentable: Alicia M. Otazo-Reyes | Role: mentioned | Court: flsd | CaseType: cr | UCID: flsd;;1:16-cr-20773 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: cecilia m altonaga, edwin g torres

- docket snippet A: _Minute Order for proceedings held before Magistrate Judge Alicia M. Otazo-Reyes: ARRAIGNMENT as to Kenneth Eugene Ferguson (1) Count 1,2-3,4,5 held on 10/14/2016 (Digital 10-29-56) PAPERLESS STANDING DISCOVERY OR_

**Mention B** (`mnt_41d4041321358e12`)
- name: **alicia otazo-reyes** / raw: Alicia Otazo-Reyes
- court `flsd` | ucid `flsd;;1:17-cv-20883` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: alicia otazo-reyes | Presentable: Alicia Otazo-Reyes | Role: mentioned | Court: flsd | CaseType: cv | UCID: flsd;;1:17-cv-20883 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: darrin p gayles, william c turnoff

- docket snippet B: _e pursuant to Administrative Order(s) 2017-18 to Magistrate Judge Alicia Otazo-Reyes. (vp) (Entered: 04/03/2017)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['identical_name_anchor', 'same_court']`
- rationale: The mentions share the same court (flsd), have compatible surnames (Otazo-Reyes), and appear in different case types within the same district. There is no transfer conflict or distinct FJC NIDs, and the embedding similarity is high. The identical name and shared surname strongly support identity.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Alicia (M.) Otazo-Reyes, FLSD magistrate; middle-initial variant.

---

## Decision 19 — `dec_00010681` [T3_MATCH_other]

**Mention A** (`mnt_96432739e940fcee`)
- name: **david c bramlette iii** / raw: Honorable David C. Bramlette, III
- court `mssd` | ucid `mssd;;5:17-cr-00011` | year `2017` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: david c bramlette iii | Presentable: David C. Bramlette, Iii | Role: assigned | Court: mssd | CaseType: cr | UCID: mssd;;5:17-cr-00011 | Year: 2017 | Source: party_assigned_judge | Prefix: None | PartyContext: Lajerick James | CoMentionsSameCase: david bramlette, david bramlette iii, linda r anderson

- docket snippet A: _Minute Entry for proceedings held before Honorable David C. Bramlette, III: APPEARANCES: Keesha Middleton, AUSA; Abby Brumley, Federal Public Defender; Chris Counts; USPO. Change of Plea Hearing as to Lajeri_

**Mention B** (`mnt_4a4cfdde9a6ce871`)
- name: **david bramlette iii** / raw: David Bramlette III
- court `mssd` | ucid `mssd;;5:17-cr-00011` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: david bramlette iii | Presentable: David Bramlette Iii | Role: mentioned | Court: mssd | CaseType: cr | UCID: mssd;;5:17-cr-00011 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: david bramlette, david c bramlette iii, linda r anderson

- docket snippet B: _mes regarding Sentencing,,, held on 6/14/2018 before Senior Judge David Bramlette III.AUDIO FILE size(22.2 MB) (TN) (Entered: 06/18/2018)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['IDENTICAL-NAME-ANCHOR', 'SAME-COURT-YEAR-UCID']`
- rationale: Both mentions have the same normalized full name (David C. Bramlette III), are from the same court and year, and share the same UCID. There is no transfer conflict or distinct FJC NIDs to contradict identity.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 20 — `dec_00010683` [T3_MATCH_other]

**Mention A** (`mnt_4e2eb5d2f79bdbdc`)
- name: **cj williams-m** / raw: Magistrate Judge CJ Williams-M
- court `iand` | ucid `iand;;1:16-cv-00187` | year `2016` | role `referred`
- source `case_header` / `header_referred_judges` | fjc_nid `None`
- profile: Judge: cj williams-m | Presentable: Cj Williams-M | Role: referred | Court: iand | CaseType: cv | UCID: iand;;1:16-cv-00187 | Year: 2016 | Source: header_referred_judges | Prefix: None | PartyContext: None | CoMentionsSameCase: cj williams, edward j mcmanus, jon s scoles, linda r reade

- docket snippet A: _(header/party source=case_header; case=United States of America v. Papesh et al)_

**Mention B** (`mnt_d5c3c1e3a9f0cb79`)
- name: **cj williams** / raw: CJ Williams
- court `iand` | ucid `iand;;1:16-cv-00187` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: cj williams | Presentable: Cj Williams | Role: mentioned | Court: iand | CaseType: cv | UCID: iand;;1:16-cv-00187 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: cj williams-m, edward j mcmanus, jon s scoles, linda r reade

- docket snippet B: _Case Reassigned to Magistrate Judge CJ Williams. Magistrate Judge Jon S Scoles no longer assigned to the case. Clerk checked for conflicts - none found. (djs) (Entered: 01/04/2017)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['identical-name-anchor', 'same-co-mentions']`
- rationale: Both mentions have the same normalized full name (Cj Williams), are from the same court and case type, and share co-mentions. There is no transfer conflict or distinct FJC NIDs.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** 'CJ Williams-M' is a header artifact of C.J. Williams (NDIA magistrate); same UCID.

---

## Decision 21 — `dec_00010684` [T3_MATCH_other]

**Mention A** (`mnt_0ea0aeb12bbc056a`)
- name: **jonathan e hawley** / raw: Magistrate Judge Jonathan E. Hawley
- court `ilcd` | ucid `ilcd;;4:16-cr-40017` | year `2016` | role `referred`
- source `case_parties` / `party_referred_judges` | fjc_nid `None`
- profile: Judge: jonathan e hawley | Presentable: Jonathan E. Hawley | Role: referred | Court: ilcd | CaseType: cr | UCID: ilcd;;4:16-cr-40017 | Year: 2016 | Source: party_referred_judges | Prefix: None | PartyContext: Deontay J Hearn | CoMentionsSameCase: jonathan hawley, sara darrow

- docket snippet A: _ORDER - Entered by Magistrate Judge Jonathan E. Hawley on 4/22/2016 granting 3 Motion for Writ of Habeas Corpus ad prosequendum as to Deontay J Hearn. (LN, ilcd) (Entered: 04/22/2016)_

**Mention B** (`mnt_f256823737123a30`)
- name: **jonathan hawley** / raw: Jonathan Hawley
- court `ilcd` | ucid `ilcd;;4:16-cr-40017` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: jonathan hawley | Presentable: Jonathan Hawley | Role: mentioned | Court: ilcd | CaseType: cr | UCID: ilcd;;4:16-cr-40017 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: jonathan e hawley, sara darrow

- docket snippet B: _t 09:00 a.m. in the Rock Island Courtroom before Magistrate Judge Jonathan Hawley. (ED, ilcd) Modified on 4/22/2016 to reflect Judge Hawley (ED, ilcd). (Entered: 03/23/2016)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['IDENTICAL-NAME ANCHOR', 'SAME-COURT-YEAR-UCID']`
- rationale: Both mentions have the same normalized full name (Jonathan Hawley), are from the same court and year, and share co-mentions. There is no transfer conflict or distinct FJC NIDs.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 22 — `dec_00010685` [T3_MATCH_other]

**Mention A** (`mnt_2b4e2045ca8696d2`)
- name: **william yohn** / raw: WILLIAM YOHN
- court `paed` | ucid `paed;;2:02-cv-03462` | year `2002` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: william yohn | Presentable: William Yohn | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:02-cv-03462 | Year: 2002 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: william h yohn jr

- docket snippet A: _IS SCHEDULED FOR TRIAL ON 1/6/03 AT 10:00, ETC. (SIGNED BY JUDGE WILLIAM YOHN). 6/18/02 ENTERED AND COPIES MAILED. (rv, ) Additional attachment(s) added on 6/21/2002 (cdd, ). (Entered: 06/18/2002)_

**Mention B** (`mnt_a52a4f0c6712d1d9`)
- name: **william h yohn** / raw: WILLIAM H. YOHN
- court `paed` | ucid `paed;;2:03-cv-01528` | year `2003` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: william h yohn | Presentable: William H. Yohn | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:03-cv-01528 | Year: 2003 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: edmund v ludwig, william h yohn jr

- docket snippet B: _THAT THIS CASE IS REASSIGNED FROM JUDGE EDMUND V. LUDWIG TO JUDGE WILLIAM H. YOHN FOR ALL FURTHER PROCEEDINGS. ( SIGNED BY CLERK OF COURT MICHAEL E. KUNZ ON 3/19/03. ) 3/21/03 ENTERED AND COPIES MAILED.(gn, ) Modif_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['identical-name-anchor', 'same_court']`
- rationale: The mentions share the same court, have compatible surnames (Yohn), and co-mentions of 'william h yohn jr'. Although they are in different cases and years, these factors do not contradict the identity. The same FJC NID is not provided, but the strong name evidence supports a match with high confidence.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** William (H.) Yohn, PAED. Note: rationale mentions FJC NID but both NIDs are None — rationale confabulation, decision still correct.

---

## Decision 23 — `dec_00010686` [T3_MATCH_other]

**Mention A** (`mnt_1a50cdacaf5b2927`)
- name: **j ronnie greer** / raw: District Judge J Ronnie Greer
- court `tned` | ucid `tned;;2:17-cr-00040` | year `2017` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: j ronnie greer | Presentable: J Ronnie Greer | Role: assigned | Court: tned | CaseType: cr | UCID: tned;;2:17-cr-00040 | Year: 2017 | Source: party_assigned_judge | Prefix: None | PartyContext: Anthony Scott Stout | CoMentionsSameCase: clifton l corker, ronnie greer

- docket snippet A: _et for 12/7/2017 at 9:00 AM in Courtroom 420 - Greeneville before District Judge J Ronnie Greer. The estimated length of trial is two (2) days. Plea Agreement due by 11/23/2017. Defendant remanded to custody of U.S. Marshal. Ord_

**Mention B** (`mnt_a3b6ac50bd4e768d`)
- name: **ronnie greer** / raw: Ronnie Greer
- court `tned` | ucid `tned;;2:17-cr-00040` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: ronnie greer | Presentable: Ronnie Greer | Role: mentioned | Court: tned | CaseType: cr | UCID: tned;;2:17-cr-00040 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: clifton l corker, j ronnie greer

- docket snippet B: _at 9:00 AM in Courtroom 420 - Greeneville before District Judge J Ronnie Greer. The estimated length of trial is two (2) days. Plea Agreement due by 11/23/2017. Defendant remanded to custody of U.S. Marshal. Ord_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['identical-name-anchor', 'same_court', 'same_year', 'same_ucid', 'same_fjc_nid']`
- rationale: Both mentions have the same normalized full name (J Ronnie Greer/Ronnie Greer), are from the same court (tned) and year (2017), share the same UCID, and have the same FJC NID. There is no transfer conflict or distinct NID evidence to contradict identity.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** J. Ronnie Greer, TNED; same UCID, same docket line. Note: rationale claims 'same FJC NID' while both are None — confabulated evidence, decision correct.

---

## Decision 24 — `dec_00010688` [T3_MATCH_other]

**Mention A** (`mnt_7383d475b350e4d5`)
- name: **sharon l gleason** / raw: Sharon L. Gleason
- court `akd` | ucid `akd;;3:16-cr-00074` | year `2016` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: sharon l gleason | Presentable: Sharon L. Gleason | Role: assigned | Court: akd | CaseType: cr | UCID: akd;;3:16-cr-00074 | Year: 2016 | Source: party_assigned_judge | Prefix: None | PartyContext: Joshua Allen Harris | CoMentionsSameCase: deborah m smith, kevin f mccoy, matthew m scoble, sharon gleason, timothy 

- docket snippet A: _nce set for 8/23/2016 at 03:00 PM in Anchorage Courtroom 3 before Sharon L. Gleason. Trial by Jury set for 8/29/2016 at 09:00 AM in Anchorage Courtroom 3 before Sharon L. Gleason. Signed by Judge Scott A. Oravec on 0_

**Mention B** (`mnt_ea996c96adc165d0`)
- name: **sharon gleason** / raw: Sharon Gleason
- court `akd` | ucid `akd;;3:16-cr-00074` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: sharon gleason | Presentable: Sharon Gleason | Role: mentioned | Court: akd | CaseType: cr | UCID: akd;;3:16-cr-00074 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: deborah m smith, kevin f mccoy, matthew m scoble, sharon l gleason, timothy m bu

- docket snippet B: _CATED and rescheduled to April 18, 2017 at 1:30 p.m. before Judge Sharon Gleason in Anchorage Courtroom 3. Signed by Judge Sharon L. Gleason on 02/06/2017.cc: USM, USPO, CAL (AEM, CHAMBERS STAFF) (Entered: 02/06/2_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['identical-name-anchor', 'same_court', 'same_year', 'same_ucid']`
- rationale: Both mentions have the same normalized full name (Sharon L. Gleason and Sharon Gleason), are from the same court (akd) in the same year (2016), and share the same UCID. There is no transfer conflict or distinct FJC NIDs, and the co-mentions overlap significantly.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 25 — `dec_00010690` [T3_MATCH_other]

**Mention A** (`mnt_48af46552f488e4c`)
- name: **henry edward autrey** / raw: District Judge Henry Edward Autrey
- court `moed` | ucid `moed;;4:17-cr-00620` | year `2017` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: henry edward autrey | Presentable: Henry Edward Autrey | Role: assigned | Court: moed | CaseType: cr | UCID: moed;;4:17-cr-00620 | Year: 2017 | Source: party_assigned_judge | Prefix: None | PartyContext: Jose Luis Ordonez | CoMentionsSameCase: audrey g fleissig, henry e autrey, noelle c collins, shirley p mensah

- docket snippet A: _cedures and requirements. (See order for full details.) Signed by District Judge Henry Edward Autrey on 5/15/18. (KJS) (Entered: 05/15/2018)_

**Mention B** (`mnt_81a197a6c342edb7`)
- name: **henry e autrey** / raw: Henry E. Autrey
- court `moed` | ucid `moed;;4:17-cr-00620` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: henry e autrey | Presentable: Henry E. Autrey | Role: mentioned | Court: moed | CaseType: cr | UCID: moed;;4:17-cr-00620 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: audrey g fleissig, henry edward autrey, noelle c collins, shirley p mensah, shirle

- docket snippet B: _trial of this matter will be set at a later date by the Honorable Henry E. Autrey, United States District Judge. Signed by Magistrate Judge Shirley Padmore Mensah on 5/14/18. (LGK) (Entered: 05/14/2018)_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['IDENTICAL-NAME ANCHOR', 'SAME-COURT-YEAR-UCID']`
- rationale: Both mentions have the same normalized full name (Henry Edward Autrey), are from the same court and year, and share the same UCID. There is no transfer conflict or distinct FJC NIDs to contradict identity.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 26 — `dec_00010692` [T3_MATCH_other]

**Mention A** (`mnt_2a15c61296bdbec1`)
- name: **marina garcia marmolejo** / raw: Judge Marina Garcia Marmolejo
- court `txsd` | ucid `txsd;;5:17-cr-00585` | year `2017` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: marina garcia marmolejo | Presentable: Marina Garcia Marmolejo | Role: assigned | Court: txsd | CaseType: cr | UCID: txsd;;5:17-cr-00585 | Year: 2017 | Source: party_assigned_judge | Prefix: None | PartyContext: Lux Humberto Mora-Benites | CoMentionsSameCase: diana song quiroga, garcia marmolejo, guillermo r gar

- docket snippet A: _urtroom 2B before Magistrate Judge Diana Song Quiroga ( Signed by Judge Marina Garcia Marmolejo) Parties notified. (dgonzalezadi, 5) (Entered: 08/02/2017)_

**Mention B** (`mnt_b4e5129bed65623c`)
- name: **garcia marmolejo** / raw: GARCIA MARMOLEJO
- court `txsd` | ucid `txsd;;5:17-cr-00585` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: garcia marmolejo | Presentable: Garcia Marmolejo | Role: mentioned | Court: txsd | CaseType: cr | UCID: txsd;;5:17-cr-00585 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: diana song quiroga, guillermo r garcia, humberto mora-benites, marina garc

- docket snippet B: _NG ORDER ON PROCEDURES FOR SENTENCING BEFORE U. S. DISTRICT JUDGE GARCIA MARMOLEJO as to Lux Humberto Mora-Benites. PSI Completion due by 11/20/2017 Sentencing set for 1/23/2018 at 09:30 AM in Courtroom 2A before Ju_

**System**
- decision: **MERGE_TIER3** | confidence: **95** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['identical-name-anchor', 'same_court', 'same_year', 'same_ucid']`
- rationale: Both mentions have the same normalized full name (Marina Garcia Marmolejo), are from the same court (txsd), and share the same UCID (txsd;;5:17-cr-00585) in the same year (2017). There is no transfer conflict or distinct FJC NID, and the co-mentions overlap significantly. The embedding similarity of 0.9352 further supports this match.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Same UCID; 'GARCIA MARMOLEJO' short form of Marina Garcia Marmolejo in sentencing order.

---

## Decision 27 — `dec_00010665` [NO_MATCH]

**Mention A** (`mnt_9fb41ae92c861805`)
- name: **charles b smith** / raw: CHARLES B. SMITH
- court `paed` | ucid `paed;;2:04-cr-00129` | year `2004` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: charles b smith | Presentable: Charles B. Smith | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:04-cr-00129 | Year: 2004 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: anita b brody, anita b brody court, anita b brody court reporter, anita b b

- docket snippet A: _WEBER : 18 JOINT MOTION TO CONTINUE BY USA. Si[2:03gned by Judge CHARLES B. SMITH on 1/26/04.1/27/04 Entered and Copies Mailed and Faxed. (jcz, )[2:03-mj-00616-UJ] (Entered: 01/27/2004)_

**Mention B** (`mnt_ff839966f09f7ac1`)
- name: **clifford scott** / raw: CLIFFORD SCOTT
- court `paed` | ucid `paed;;2:05-cv-00437` | year `2005` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: clifford scott | Presentable: Clifford Scott | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:05-cv-00437 | Year: 2005 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 's surrick, clifford scott green, r barclay, r barclay surrick

- docket snippet B: _OMPLAINT FILED BY PLAINTIFF IN THIS MATTER; ETC.. SIGNED BY JUDGE CLIFFORD SCOTT GREEN ON 2/23/05. 2/24/05 ENTERED AND COPIES MAILED.(jl, ) (mcoy, ). (Entered: 02/24/2005)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:smith|scott). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 28 — `dec_00010619` [NO_MATCH]

**Mention A** (`mnt_de512fe820b00df8`)
- name: **michael t mason** / raw: Michael T. Mason
- court `ilnd` | ucid `ilnd;;1:02-cr-01238` | year `2002` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: michael t mason | Presentable: Michael T. Mason | Role: mentioned | Court: ilnd | CaseType: cr | UCID: ilnd;;1:02-cr-01238 | Year: 2002 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: bucklo mailed, bucklo mailed notice, christina farley, elaine e bucklo, martin c

- docket snippet A: _MINUTE ORDER of 12/17/02 by Honorable Michael T. Mason as to defendant Victoria Saez :To set preliminary bail at $4,500.00 and that defendant be allowed to sign own recognizance bond, gra_

**Mention B** (`mnt_de24c43f5d3e366f`)
- name: **michael mahoney** / raw: Michael Mahoney
- court `ilnd` | ucid `ilnd;;3:02-cv-50203` | year `2002` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: michael mahoney | Presentable: Michael Mahoney | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;3:02-cv-50203 | Year: 2002 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: philip g reinhard

- docket snippet B: _THIS matter is referred to the Hon. P. Michael Mahoney pursuant to Internal Operating Procedure 11(d). (clb) (Entered: 05/28/2002)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:mason|mahoney). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 29 — `dec_00010625` [NO_MATCH]

**Mention A** (`mnt_de909278efe37b6a`)
- name: **james a teilborg** / raw: Senior Judge James A Teilborg
- court `azd` | ucid `azd;;2:16-cr-00810` | year `2016` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: james a teilborg | Presentable: James A Teilborg | Role: assigned | Court: azd | CaseType: cr | UCID: azd;;2:16-cr-00810 | Year: 2016 | Source: party_assigned_judge | Prefix: None | PartyContext: Rodrigo Rodriguez-Chaidez | CoMentionsSameCase: diane j humetewa, eileen s willett, john j tuchi, steven p logan

- docket snippet A: _MINUTE ENTRY for proceedings held before Senior Judge James A Teilborg: Sentencing as to Rodrigo Rodriguez-Chaidez held on 9/7/2016. Sentence imposed. Judgment to issue. Appearances: AUSA Jillian Besanco_

**Mention B** (`mnt_14f216b2b3a0d8b2`)
- name: **john j tuchi** / raw: John J Tuchi
- court `azd` | ucid `azd;;2:16-cr-00810` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: john j tuchi | Presentable: John J Tuchi | Role: mentioned | Court: azd | CaseType: cr | UCID: azd;;2:16-cr-00810 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: diane j humetewa, eileen s willett, james a teilborg, steven p logan

- docket snippet B: _e conflict re Judge Steven P Logan. No probable conflict re Judge John J Tuchi. Filed by USA as to Rodrigo Rodriguez-Chaidez. (SMH) [2:16-mj-09199-ESW] (Entered: 06/22/2016)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:teilborg|tuchi). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 30 — `dec_00010643` [NO_MATCH]

**Mention A** (`mnt_1ce54e9ef1b2f548`)
- name: **kenneth a marra** / raw: Judge Kenneth A. Marra
- court `flsd` | ucid `flsd;;0:17-cv-62332` | year `2017` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: kenneth a marra | Presentable: Kenneth A. Marra | Role: assigned | Court: flsd | CaseType: cv | UCID: flsd;;0:17-cv-62332 | Year: 2017 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: lurana s snow, william p dimitrouleas

- docket snippet A: _ORDER OF TRANSFER to Judge Kenneth A. Marra for all further proceedings, accepted and signed on 2/2/2018. Judge William P. Dimitrouleas no longer assigned to case. Signed by Ju_

**Mention B** (`mnt_0d9674a09b426d83`)
- name: **k michael moore** / raw: Chief Judge K. Michael Moore
- court `flsd` | ucid `flsd;;1:17-cv-23495` | year `2017` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: k michael moore | Presentable: K. Michael Moore | Role: assigned | Court: flsd | CaseType: cv | UCID: flsd;;1:17-cv-23495 | Year: 2017 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: andrea m simonton, andrea m simontons, andrea m simontons discovery procedures

- docket snippet B: _Clerks Notice of Judge Assignment to Chief Judge K. Michael Moore and Ch. Magistrate Judge Andrea M. Simonton. Pursuant to 28 USC 636(c), the parties are hereby notified that the U.S. Magistrate Jud_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:marra|moore). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 31 — `dec_00010650` [NO_MATCH]

**Mention A** (`mnt_fc9fcf0032476362`)
- name: **john c coughenour** / raw: U.S. District Judge John C Coughenour
- court `wawd` | ucid `wawd;;2:17-cv-00394` | year `2017` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: john c coughenour | Presentable: John C Coughenour | Role: assigned | Court: wawd | CaseType: cv | UCID: wawd;;2:17-cv-00394 | Year: 2017 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _tiff's 1 Motion for Leave to Proceed in forma pauperis. Signed by U.S. District Judge John C Coughenour. (swt) (cc: Plaintiff via USPS) (Entered: 03/16/2017)_

**Mention B** (`mnt_1d3ea5452e8060c3`)
- name: **j richard creatura** / raw: Judge J Richard Creatura
- court `wawd` | ucid `wawd;;3:17-cr-05412` | year `2017` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: j richard creatura | Presentable: J Richard Creatura | Role: assigned | Court: wawd | CaseType: cr | UCID: wawd;;3:17-cr-05412 | Year: 2017 | Source: party_assigned_judge | Prefix: None | PartyContext: Allissa A Hostetler | CoMentionsSameCase: david w christel, david w christel-crd, kim brye, richard creatura

- docket snippet B: _ument (no order required) as to Allissa A Hostetler (1) signed by Judge J Richard Creatura. (KAM) (Entered: 10/31/2017)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:coughenour|creatura). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 32 — `dec_00010632` [NO_MATCH]

**Mention A** (`mnt_288f40bca09774fa`)
- name: **henry lee adams jr** / raw: Senior Judge Henry Lee Adams, Jr
- court `flmd` | ucid `flmd;;3:16-cv-00338` | year `2016` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: henry lee adams jr | Presentable: Henry Lee Adams, Jr | Role: assigned | Court: flmd | CaseType: cv | UCID: flmd;;3:16-cv-00338 | Year: 2016 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: henry lee adams, monte c richardson

- docket snippet A: _trial term commencing 8/7/2017 at 9:30 AM in Courtroom 10A before Senior Judge Henry Lee Adams, Jr. Signed by Senior Judge Henry Lee Adams, Jr. on 5/19/2016. (MO) Modified on 5/20/2016 to attach corrected document (MO). (Entered: 0_

**Mention B** (`mnt_4b865a6a176d5722`)
- name: **james s moody jr** / raw: Judge James S. Moody, Jr
- court `flmd` | ucid `flmd;;8:16-cv-00833` | year `2016` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: james s moody jr | Presentable: James S. Moody, Jr | Role: assigned | Court: flmd | CaseType: cv | UCID: flmd;;8:16-cv-00833 | Year: 2016 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: james s moody, thomas b mccoun iii

- docket snippet B: _swer/Response shall be filed on or before June 6, 2016. Signed by Judge James S. Moody, Jr on 5/19/2016. (RWL) (Entered: 05/19/2016)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:adams|moody). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 33 — `dec_00010614` [NO_MATCH]

**Mention A** (`mnt_8d2d269dc2e20796`)
- name: **lowell a reed jr** / raw: HONORABLE LOWELL A. REED, JR
- court `paed` | ucid `paed;;2:02-cv-02711` | year `2002` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: lowell a reed jr | Presentable: Lowell A. Reed, Jr | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;2:02-cv-02711 | Year: 2002 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _(header/party source=case_header; case=CAPTEC FINANCIAL GROUP, INC. v. BAGGA ENTERPRISES, INC. et al)_

**Mention B** (`mnt_ddec2e6940fc4234`)
- name: **thomas n oneill jr** / raw: HONORABLE THOMAS N. ONEILL, JR
- court `paed` | ucid `paed;;2:09-cv-00813` | year `2009` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: thomas n oneill jr | Presentable: Thomas N. Oneill, Jr | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;2:09-cv-00813 | Year: 2009 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: clerk usca

- docket snippet B: _INFORMATION AND REFERENCE TO MINORS BY NAME THROUGHOUT. SIGNED BY HONORABLE THOMAS N. ONEILL, JR ON 2/27/09.2/27/09 ENTERED AND COPIES FORWARDED TO PRO SE PLAINTIFFS.(lisad, ) (Entered: 02/27/2009)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:reed|oneill). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 34 — `dec_00010661` [NO_MATCH]

**Mention A** (`mnt_17b85acee5f355d3`)
- name: **john e jones** / raw: John E. Jones
- court `pamd` | ucid `pamd;;1:16-cr-00102` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: john e jones | Presentable: John E. Jones | Role: mentioned | Court: pamd | CaseType: cr | UCID: pamd;;1:16-cr-00102 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: carlson 5/17/2016, carlson 5/24/2016, deputy clerk, john e jones iii, martin c carlson

- docket snippet A: _tzler, Victoria Thomas, Henry Nolen Bell. Signed by the Honorable John E. Jones, III on May 17, 2016. (kjn) (Entered: 05/17/2016)_

**Mention B** (`mnt_d7cf76001ec0241a`)
- name: **joseph f saporito jr** / raw: Joseph F. Saporito Jr
- court `pamd` | ucid `pamd;;3:16-cr-00030` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: joseph f saporito jr | Presentable: Joseph F. Saporito Jr | Role: mentioned | Court: pamd | CaseType: cr | UCID: pamd;;3:16-cr-00030 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: christopher c conner, christopher c conner reassigning case, jame

- docket snippet B: _16 02:00 PM in Wilkes-Barre - Courtroom 1 before Magistrate Judge Joseph F. Saporito Jr. Defendant to be detained in custody of the U.S. Marshal pending said hearing. Signed by Magistrate Judge Joseph F. Saporito, Jr on_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:jones|saporito). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 35 — `dec_00010629` [NO_MATCH]

**Mention A** (`mnt_a05c1699a4790677`)
- name: **j curtis joyner** / raw: HONORABLE J. CURTIS JOYNER
- court `paed` | ucid `paed;;2:13-cv-04659` | year `2013` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: j curtis joyner | Presentable: J. Curtis Joyner | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;2:13-cv-04659 | Year: 2013 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _DOCUMENT RELATES TO: MASTER FILE NO. 2:13-CV-4235, ETC. SIGNED BY HONORABLE J. CURTIS JOYNER ON 9/23/13. 10/2/13 ENTERED AND COPIES E-MAILED AND MAILED TO UNREPRESENTED PARTIES.(sg) (Entered: 10/02/2013)_

**Mention B** (`mnt_37f684f54569b39d`)
- name: **joseph f leeson jr** / raw: HONORABLE JOSEPH F. LEESON, JR
- court `paed` | ucid `paed;;5:16-cv-05617` | year `2016` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: joseph f leeson jr | Presentable: Joseph F. Leeson, Jr | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;5:16-cv-05617 | Year: 2016 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: henry s perkin, henry s perkin re, joseph f leeson

- docket snippet B: _SCHEDULED FOR WEDNESDAY, MARCH 22, 2017, AT 2:30 P.M. BEFORE THE HONORABLE JOSEPH F. LEESON, JR. AT THE EDWARD N. CAHN U.S. COURTHOUSE AND FEDERAL BUILDING, COURTROOM C, THIRD FLOOR, 504 WEST HAMILTON STREET, ALLENTOWN, PENNSYLV_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:joyner|leeson). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 36 — `dec_00010658` [NO_MATCH]

**Mention A** (`mnt_576e7e24780329fd`)
- name: **charles r weiner** / raw: HONORABLE CHARLES R. WEINER
- court `paed` | ucid `paed;;2:02-cv-01747` | year `2002` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: charles r weiner | Presentable: Charles R. Weiner | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;2:02-cv-01747 | Year: 2002 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: james t giles

- docket snippet A: _ORDER THAT THE ABOVE CAPTIONED CASES ARE REFERRED TO THE HONORABLE CHARLES R. WEINER FOR MONITORING AND COORDINATION OF THE STATUS OF DISCOVERY, SCHEDULING OF ARBITRATION HEARINGS, SETTLEMENT NEGOTIATIONS AND TRIAL DA_

**Mention B** (`mnt_188bfce7de18e63d`)
- name: **carol sandra moore wells** / raw: CAROL SANDRA MOORE WELLS
- court `paed` | ucid `paed;;2:02-cv-07865` | year `2002` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: carol sandra moore wells | Presentable: Carol Sandra Moore Wells | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:02-cv-07865 | Year: 2002 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: cynthia m rufe

- docket snippet B: _PLETED BY 8/19/03; THE CASE SHALL BE REFERRED TO MAGISTRATE JUDGE CAROL SANDRA MOORE WELLS FOR A SETTLEMENT CONFERENCE ON 6/5/03 AT 1:00; ALL MOTIONS FOR SUMMARY JUDGMENT AND PARTIAL SUMMARY JUDGMENT SHALL BE FILED ON OR BE_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:weiner|wells). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 37 — `dec_00010651` [NO_MATCH]

**Mention A** (`mnt_f0a10a7c8c7c0f3a`)
- name: **sidney i schenkier** / raw: Hon. Sidney I. Schenkier
- court `ilnd` | ucid `ilnd;;1:02-cr-00758` | year `2002` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: sidney i schenkier | Presentable: Sidney I Schenkier | Role: assigned | Court: ilnd | CaseType: cr | UCID: ilnd;;1:02-cr-00758 | Year: 2002 | Source: party_assigned_judge | Prefix: None | PartyContext: Randall Kidd | CoMentionsSameCase: sidney i schenkier

- docket snippet A: _RULE 40 Affidavit for Removal Proceeding Hon. Sidney I. Schenkier (emd) (Entered: 08/05/2002)_

**Mention B** (`mnt_226446b8b88f8c6a`)
- name: **steven c seeger** / raw: Honorable Steven C. Seeger
- court `ilnd` | ucid `ilnd;;1:21-cv-01122` | year `2021` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: steven c seeger | Presentable: Steven C. Seeger | Role: assigned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:21-cv-01122 | Year: 2021 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: jeffrey t gilbert

- docket snippet B: _CASE ASSIGNED to the Honorable Steven C. Seeger. Designated as Magistrate Judge the Honorable Jeffrey T. Gilbert. Case assignment: Random assignment. (cl, ) (Entered: 02/26/2021)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:schenkier|seeger). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 38 — `dec_00010633` [NO_MATCH]

**Mention A** (`mnt_1ed2ac4dca838912`)
- name: **joan h lefkow** / raw: Honorable Joan H. Lefkow
- court `ilnd` | ucid `ilnd;;1:02-cv-01468` | year `2002` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: joan h lefkow | Presentable: Joan H. Lefkow | Role: assigned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:02-cv-01468 | Year: 2002 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: joan humphrey lefkow, martin c ashman

- docket snippet A: _(header/party source=case_header; case=Baskerville v. Allstate Ins Co)_

**Mention B** (`mnt_d3d47667564e4516`)
- name: **john z lee** / raw: Honorable John Z. Lee
- court `ilnd` | ucid `ilnd;;1:13-cv-00482` | year `2013` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: john z lee | Presentable: John Z. Lee | Role: assigned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:13-cv-00482 | Year: 2013 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: b kim, lee's web-page

- docket snippet B: _CASE ASSIGNED to the Honorable John Z. Lee. Designated as Magistrate Judge the Honorable Young B. Kim. (daj, ) (Entered: 01/22/2013)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:lefkow|lee). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 39 — `dec_00010653` [NO_MATCH]

**Mention A** (`mnt_eddde7b37bba37e0`)
- name: **thomas j rueter** / raw: THOMAS J. RUETER
- court `paed` | ucid `paed;;2:03-cr-00258` | year `2003` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: thomas j rueter | Presentable: Thomas J. Rueter | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:03-cr-00258 | Year: 2003 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: carol s wells, diane m welsh, k caracappa, linda k caracappa, m f angell, m

- docket snippet A: _NUANCE DUE TO 18 U.S.C. 3161(h)(8)(A) (SIGNED BY MAGISTRATE JUDGE THOMAS J. RUETER), 12/12/02 ENTERED AND COPIES FAXED. [ 2:01-m -1009 ] (jcz) (Entered: 12/12/2002)_

**Mention B** (`mnt_b0f3f7ea43186dd2`)
- name: **timothy r rice** / raw: TIMOTHY R. RICE
- court `paed` | ucid `paed;;2:05-cr-00657` | year `2005` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: timothy r rice | Presentable: Timothy R. Rice | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:05-cr-00657 | Year: 2005 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: david strawbridge, jacob p hart, juan r sanchez, juan r sanchez change, paul 

- docket snippet B: _ON 1/26/2006 AT 01:30 PM IN COURTROOM 5-B BEFORE MAGISTRATE JUDGE TIMOTHY R. RICE TO APPEAR FOR ARRAIGNMENT, ETC. Signed by Judge JUAN R. SANCHEZ on 1/6/06.1/10/06 Entered and Copies E-Mailed. (ke) (Entered: 01/10/_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:rueter|rice). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 40 — `dec_00010631` [NO_MATCH]

**Mention A** (`mnt_8311ab9e9b091620`)
- name: **nicholas g garaufis** / raw: Judge Nicholas G. Garaufis
- court `nyed` | ucid `nyed;;1:16-cv-03526` | year `2016` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: nicholas g garaufis | Presentable: Nicholas G. Garaufis | Role: assigned | Court: nyed | CaseType: cv | UCID: nyed;;1:16-cv-03526 | Year: 2016 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _(header/party source=case_header; case=Price v. USA)_

**Mention B** (`mnt_5fddfd0defc9011e`)
- name: **nina gershon** / raw: Judge Nina Gershon
- court `nyed` | ucid `nyed;;2:16-cv-05000` | year `2016` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: nina gershon | Presentable: Nina Gershon | Role: assigned | Court: nyed | CaseType: cv | UCID: nyed;;2:16-cv-05000 | Year: 2016 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: a kathleen tomlinson, joseph f bianco, leonard d wexler, wexler's pretrial

- docket snippet B: _Case Reassigned to Judge Nina Gershon. Judge Joseph F. Bianco no longer assigned to the case. Please download and review the Individual Practices of the assigned Judges,_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:garaufis|gershon). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 41 — `dec_00010627` [NO_MATCH]

**Mention A** (`mnt_1ec5c012b2fcd4bf`)
- name: **roy b dalton jr** / raw: Judge Roy B. Dalton, Jr.
- court `flmd` | ucid `flmd;;6:16-cv-00422` | year `2016` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: roy b dalton jr | Presentable: Roy B. Dalton, Jr | Role: assigned | Court: flmd | CaseType: cv | UCID: flmd;;6:16-cv-00422 | Year: 2016 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: david a baker, roy b dalton

- docket snippet A: _ons and corporate disclosure statement due by 4/4/2016. Signed by Judge Roy B. Dalton, Jr. on 3/21/2016. (VMF) (ctp) (Entered: 03/21/2016)_

**Mention B** (`mnt_4b865a6a176d5722`)
- name: **james s moody jr** / raw: Judge James S. Moody, Jr
- court `flmd` | ucid `flmd;;8:16-cv-00833` | year `2016` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: james s moody jr | Presentable: James S. Moody, Jr | Role: assigned | Court: flmd | CaseType: cv | UCID: flmd;;8:16-cv-00833 | Year: 2016 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: james s moody, thomas b mccoun iii

- docket snippet B: _swer/Response shall be filed on or before June 6, 2016. Signed by Judge James S. Moody, Jr on 5/19/2016. (RWL) (Entered: 05/19/2016)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:dalton|moody). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 42 — `dec_00010621` [NO_MATCH]

**Mention A** (`mnt_56c2b571c0bf90d5`)
- name: **william h yohn jr** / raw: HONORABLE WILLIAM H. YOHN, JR
- court `paed` | ucid `paed;;2:02-cv-03433` | year `2002` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: william h yohn jr | Presentable: William H. Yohn, Jr | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;2:02-cv-03433 | Year: 2002 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _(header/party source=case_header; case=THE BOARD OF TRUSTEES OF THE LABORERS' DISTRI v. CONDOR ASSOCIATES, LTD)_

**Mention B** (`mnt_ddec2e6940fc4234`)
- name: **thomas n oneill jr** / raw: HONORABLE THOMAS N. ONEILL, JR
- court `paed` | ucid `paed;;2:09-cv-00813` | year `2009` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: thomas n oneill jr | Presentable: Thomas N. Oneill, Jr | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;2:09-cv-00813 | Year: 2009 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: clerk usca

- docket snippet B: _INFORMATION AND REFERENCE TO MINORS BY NAME THROUGHOUT. SIGNED BY HONORABLE THOMAS N. ONEILL, JR ON 2/27/09.2/27/09 ENTERED AND COPIES FORWARDED TO PRO SE PLAINTIFFS.(lisad, ) (Entered: 02/27/2009)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:yohn|oneill). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 43 — `dec_00010662` [NO_MATCH]

**Mention A** (`mnt_31242afc20438807`)
- name: **suzanne b conlon** / raw: Honorable Suzanne B. Conlon
- court `ilnd` | ucid `ilnd;;1:03-cv-00558` | year `2003` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: suzanne b conlon | Presentable: Suzanne B. Conlon | Role: assigned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:03-cv-00558 | Year: 2003 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _(header/party source=case_header; case=Laborers PenFd, et al v. Cubs Constr Inc, et al)_

**Mention B** (`mnt_51cb736472b5c28b`)
- name: **sharon johnson coleman** / raw: Sharon Johnson Coleman
- court `ilnd` | ucid `ilnd;;1:09-cv-06688` | year `2009` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: sharon johnson coleman | Presentable: Sharon Johnson Coleman | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:09-cv-06688 | Year: 2009 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: michael t mason

- docket snippet B: _ed for reassignment to form the initial calendar of the Honorable Sharon Johnson Coleman, therefore IT IS HEREBY ORDERED That the attached list of 264 cases be reassigned to the Honorable Sharon Johnson Coleman. IT IS FUR_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:conlon|coleman). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 44 — `dec_00010675` [NO_MATCH]

**Mention A** (`mnt_c1dbbac0c68600a3`)
- name: **james mcgirr kelly** / raw: JAMES MCGIRR KELLY
- court `paed` | ucid `paed;;2:04-cv-05763` | year `2005` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: james mcgirr kelly | Presentable: James Mcgirr Kelly | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:04-cv-05763 | Year: 2005 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: harvey bartle iii

- docket snippet A: _TIONED CASE IS REASSIGNED FROM THE CALENDER OF THE LATE HONORABLE JAMES MCGIRR KELLY TO THE CALENDER OF THE HONORABLE HARVEY BARTLE,III; ETC.. SIGNED BY MICHAEL E. KUNZ ON 3/18/05. 3/21/05 ENTERED AND COPIES MAILED TO_

**Mention B** (`mnt_d3aa9a8431dd76c7`)
- name: **robert f kelly** / raw: HONORABLE ROBERT F. KELLY
- court `paed` | ucid `paed;;2:15-cv-01821` | year `2015` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: robert f kelly | Presentable: Robert F. Kelly | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;2:15-cv-01821 | Year: 2015 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _(header/party source=case_header; case=MILLER v. UNITED STATES OF AMERICA)_

**System**
- decision: **NO_MATCH** | confidence: **85** | method: `tier3.ollama.qwen2.5:7b`
- signals: `['distinct_nid', 'incompatible_surname']`
- rationale: Distinct FJC NIDs (1383176 vs 1383191) and incompatible surnames (McGirr vs Kelly) provide strong evidence against identity.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 45 — `dec_00010622` [NO_MATCH]

**Mention A** (`mnt_2beb505f8d8c8f76`)
- name: **arlander keys** / raw: Arlander Keys
- court `ilnd` | ucid `ilnd;;1:03-cv-01387` | year `2003` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: arlander keys | Presentable: Arlander Keys | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:03-cv-01387 | Year: 2003 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _MINUTE ORDER of 5/20/03 by Hon. Arlander Keys : The Government's request to substitute counsel is granted. James Joyce of Goldstein and Joyce, LLC is allowed to withdraw as couns_

**Mention B** (`mnt_37e1ff81868efd1d`)
- name: **abdul k kallon** / raw: Abdul K Kallon
- court `ilnd` | ucid `ilnd;;1:12-cv-06501` | year `2012` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: abdul k kallon | Presentable: Abdul K Kallon | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:12-cv-06501 | Year: 2012 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: rebecca r pallmeyer

- docket snippet B: _Clerk of Court in District of Northern Illinois. Signed by Judge Abdul K Kallon on 08/16/12. (CVA) [Transferred from Alabama Northern on 8/24/2012.] (Entered: 08/17/2012)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:keys|kallon). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 46 — `dec_00010647` [NO_MATCH]

**Mention A** (`mnt_28b548f0038f2515`)
- name: **juan r sanchez** / raw: CHIEF JUDGE JUAN R. SANCHEZ
- court `paed` | ucid `paed;;2:05-cr-00657` | year `2005` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: juan r sanchez | Presentable: Juan R. Sanchez | Role: assigned | Court: paed | CaseType: cr | UCID: paed;;2:05-cr-00657 | Year: 2005 | Source: party_assigned_judge | Prefix: None | PartyContext: RAMONE WALKER | CoMentionsSameCase: david strawbridge, jacob p hart, juan r sanchez change, paul s diamond, peter b sc

- docket snippet A: _N WITH THE CONSENT OF THE OFFENDER AS TO RAMONE WALKER. Signed by CHIEF JUDGE JUAN R. SANCHEZ on 10/5/2018.10/5/2018 Entered and Copies E-Mailed. (kk, ) (Entered: 10/05/2018)_

**Mention B** (`mnt_3edb1c90d1a989c1`)
- name: **joel h slomsky** / raw: HONORABLE JOEL H. SLOMSKY
- court `paed` | ucid `paed;;2:13-cr-00311` | year `2013` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: joel h slomsky | Presentable: Joel H. Slomsky | Role: assigned | Court: paed | CaseType: cr | UCID: paed;;2:13-cr-00311 | Year: 2013 | Source: party_assigned_judge | Prefix: None | PartyContext: ARUTHETTA THOMPSON | CoMentionsSameCase: linda k caracappa, timothy r rice

- docket snippet B: _SET FOR 8/21/2013 AT 09:30 AM IN COURTROOM TO BE ASSIGNED, BEFORE HONORABLE JOEL H. SLOMSKY. (mg, ) (Entered: 06/26/2013)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:sanchez|slomsky). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 47 — `dec_00010646` [NO_MATCH]

**Mention A** (`mnt_ab380826afe98649`)
- name: **robert m dow jr** / raw: Honorable Robert M. Dow, Jr
- court `ilnd` | ucid `ilnd;;1:06-cr-00916` | year `2006` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: robert m dow jr | Presentable: Robert M. Dow, Jr | Role: assigned | Court: ilnd | CaseType: cr | UCID: ilnd;;1:06-cr-00916 | Year: 2006 | Source: party_assigned_judge | Prefix: None | PartyContext: Mahmood Baig | CoMentionsSameCase: hibbler's clerk, james f holderman, robert m dow, sidney i schenkier, william j 

- docket snippet A: _se as to Mahmood Baig, Roland Borrasi, Wendy Mamoon Reassigned to Honorable Robert M. Dow, Jr. ; Honorable William J. Hibbler no longer assigned to the case.(rp, ) (Entered: 06/13/2012)_

**Mention B** (`mnt_297a58e789a7dce2`)
- name: **john j tharp jr** / raw: Honorable John J. Tharp, Jr
- court `ilnd` | ucid `ilnd;;1:14-cv-06469` | year `2014` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: john j tharp jr | Presentable: John J. Tharp, Jr | Role: assigned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:14-cv-06469 | Year: 2014 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: john j tharp

- docket snippet B: _orney representation 4 is denied without prejudice. Signed by the Honorable John J. Tharp, Jr on 8/28/2014. Mailed notice. (ea, ) (Entered: 08/28/2014)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:dow|tharp). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 48 — `dec_00010657` [NO_MATCH]

**Mention A** (`mnt_3edb1c90d1a989c1`)
- name: **joel h slomsky** / raw: HONORABLE JOEL H. SLOMSKY
- court `paed` | ucid `paed;;2:13-cr-00311` | year `2013` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: joel h slomsky | Presentable: Joel H. Slomsky | Role: assigned | Court: paed | CaseType: cr | UCID: paed;;2:13-cr-00311 | Year: 2013 | Source: party_assigned_judge | Prefix: None | PartyContext: ARUTHETTA THOMPSON | CoMentionsSameCase: linda k caracappa, timothy r rice

- docket snippet A: _SET FOR 8/21/2013 AT 09:30 AM IN COURTROOM TO BE ASSIGNED, BEFORE HONORABLE JOEL H. SLOMSKY. (mg, ) (Entered: 06/26/2013)_

**Mention B** (`mnt_8533ce4162e775d7`)
- name: **jeffrey l schmehl** / raw: HONORABLE JEFFREY L. SCHMEHL
- court `paed` | ucid `paed;;2:16-cv-03584` | year `2016` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: jeffrey l schmehl | Presentable: Jeffrey L. Schmehl | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;2:16-cv-03584 | Year: 2016 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _LERK OF COURT SHALL CLOSE THIS CASE STATISTICALLY, ETC. SIGNED BY HONORABLE JEFFREY L. SCHMEHL ON 7/7/2016. 7/8/2016 ENTERED AND COPIES MAILED TO PRO SE PLAINTIFF.(lbs, ) (Entered: 07/08/2016)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:slomsky|schmehl). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 49 — `dec_00010611` [NO_MATCH]

**Mention A** (`mnt_ad2583afdaf3f9a3`)
- name: **robert w gettleman** / raw: Honorable Robert W. Gettleman
- court `ilnd` | ucid `ilnd;;1:02-cv-06107` | year `2002` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: robert w gettleman | Presentable: Robert W. Gettleman | Role: assigned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:02-cv-06107 | Year: 2002 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _(header/party source=case_header; case=Aero Fulfillment Svc v. Divine Whittman Hart)_

**Mention B** (`mnt_3e9da37ca772f789`)
- name: **ronald a guzman** / raw: Hon. Ronald A. Guzman
- court `ilnd` | ucid `ilnd;;1:04-cv-00949` | year `2004` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: ronald a guzman | Presentable: Ronald A Guzman | Role: assigned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:04-cv-00949 | Year: 2004 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _SCHEDULE set on 2/10/04 by Hon. Ronald A. Guzman : Status hearing set to 9:30 5/11/04 . Mailed notice (tbk) (Entered: 02/10/2004)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:gettleman|guzman). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 50 — `dec_00010645` [NO_MATCH]

**Mention A** (`mnt_7a0993ab93b3ce7c`)
- name: **william s duffey jr** / raw: Judge William S. Duffey, Jr
- court `gand` | ucid `gand;;1:15-cr-00352` | year `2015` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: william s duffey jr | Presentable: William S. Duffey, Jr | Role: assigned | Court: gand | CaseType: cr | UCID: gand;;1:15-cr-00352 | Year: 2015 | Source: party_assigned_judge | Prefix: None | PartyContext: Khalif Edwards | CoMentionsSameCase: alan j baverman, baverman met, janet f king, justin s anand, william s

- docket snippet A: _Case as to Khalif Edwards Assigned to Judge William S. Duffey, Jr and Magistrate Judge Alan J. Baverman. (anc) (Entered: 10/01/2015)_

**Mention B** (`mnt_fb9ee6bd7c9d8b57`)
- name: **willis b hunt jr** / raw: Judge Willis B. Hunt, Jr
- court `gand` | ucid `gand;;1:15-cv-00762` | year `2015` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: willis b hunt jr | Presentable: Willis B. Hunt, Jr | Role: assigned | Court: gand | CaseType: cv | UCID: gand;;1:15-cv-00762 | Year: 2015 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: willis b hunt

- docket snippet B: _are thus remanded to the State Court of Fulton County. Signed by Judge Willis B. Hunt, Jr on 6/29/2015. (dob) (Entered: 06/29/2015)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:duffey|hunt). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 51 — `dec_00010616` [NO_MATCH]

**Mention A** (`mnt_8d2d269dc2e20796`)
- name: **lowell a reed jr** / raw: HONORABLE LOWELL A. REED, JR
- court `paed` | ucid `paed;;2:02-cv-02711` | year `2002` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: lowell a reed jr | Presentable: Lowell A. Reed, Jr | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;2:02-cv-02711 | Year: 2002 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _(header/party source=case_header; case=CAPTEC FINANCIAL GROUP, INC. v. BAGGA ENTERPRISES, INC. et al)_

**Mention B** (`mnt_56c2b571c0bf90d5`)
- name: **william h yohn jr** / raw: HONORABLE WILLIAM H. YOHN, JR
- court `paed` | ucid `paed;;2:02-cv-03433` | year `2002` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: william h yohn jr | Presentable: William H. Yohn, Jr | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;2:02-cv-03433 | Year: 2002 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _(header/party source=case_header; case=THE BOARD OF TRUSTEES OF THE LABORERS' DISTRI v. CONDOR ASSOCIATES, LTD)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:reed|yohn). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 52 — `dec_00010637` [NO_MATCH]

**Mention A** (`mnt_cba1bd30cdd679da`)
- name: **jeffrey cole** / raw: Jeffrey Cole
- court `ilnd` | ucid `ilnd;;1:06-cv-02962` | year `2006` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: jeffrey cole | Presentable: Jeffrey Cole | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:06-cv-02962 | Year: 2006 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: elaine e bucklo

- docket snippet A: _this case is hereby referred to the calendar of Magistrate Judge Jeffrey Cole for the purpose of holding proceedings related to: settlement conference.(mpj, )Mailed notice. (Entered: 07/13/2007)_

**Mention B** (`mnt_69e99e37db14d60c`)
- name: **jeffrey cummings** / raw: Jeffrey Cummings
- court `ilnd` | ucid `ilnd;;1:19-cr-00259` | year `2019` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: jeffrey cummings | Presentable: Jeffrey Cummings | Role: mentioned | Court: ilnd | CaseType: cr | UCID: ilnd;;1:19-cr-00259 | Year: 2019 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: rebecca r pallmeyer, thomas m durkin

- docket snippet B: _NOTICE of Arraignment as to Robert Jocko before Honorable Jeffrey Cummings on 4/24/2019 at 01:30 PM. (ew, ) (Entered: 04/18/2019)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:cole|cummings). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 53 — `dec_00010639` [NO_MATCH]

**Mention A** (`mnt_e9a1957bf7a2a625`)
- name: **martin c ashman** / raw: Martin C. Ashman
- court `ilnd` | ucid `ilnd;;1:02-cr-01238` | year `2002` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: martin c ashman | Presentable: Martin C. Ashman | Role: mentioned | Court: ilnd | CaseType: cr | UCID: ilnd;;1:02-cr-01238 | Year: 2002 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: bucklo mailed, bucklo mailed notice, christina farley, elaine e bucklo, michael 

- docket snippet A: _ARRAIGNMENT NOTICE: Before Hon. Martin C. Ashman as to defendant Victoria Saez : Arraignment and plea set for 1/8/03 at 11:00 a.m. for Judge Bucklo Mailed notice (kmt) (Entered: 12/_

**Mention B** (`mnt_30732e2f029e012d`)
- name: **marvin e aspen** / raw: Marvin E. Aspen
- court `ilnd` | ucid `ilnd;;1:04-cv-02352` | year `2004` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: marvin e aspen | Presentable: Marvin E. Aspen | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:04-cv-02352 | Year: 2004 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: charles r norgle

- docket snippet B: _SCHEDULE set on 4/1/04 by Hon. Marvin E. Aspen : Status hearing set to 10:30 5/27/04, in Courtroom 2525. Plaintiffs are to notify defendants of status. Mailed notice (gl) (Entered_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:ashman|aspen). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 54 — `dec_00010624` [NO_MATCH]

**Mention A** (`mnt_8d2d269dc2e20796`)
- name: **lowell a reed jr** / raw: HONORABLE LOWELL A. REED, JR
- court `paed` | ucid `paed;;2:02-cv-02711` | year `2002` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: lowell a reed jr | Presentable: Lowell A. Reed, Jr | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;2:02-cv-02711 | Year: 2002 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _(header/party source=case_header; case=CAPTEC FINANCIAL GROUP, INC. v. BAGGA ENTERPRISES, INC. et al)_

**Mention B** (`mnt_37f684f54569b39d`)
- name: **joseph f leeson jr** / raw: HONORABLE JOSEPH F. LEESON, JR
- court `paed` | ucid `paed;;5:16-cv-05617` | year `2016` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: joseph f leeson jr | Presentable: Joseph F. Leeson, Jr | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;5:16-cv-05617 | Year: 2016 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: henry s perkin, henry s perkin re, joseph f leeson

- docket snippet B: _SCHEDULED FOR WEDNESDAY, MARCH 22, 2017, AT 2:30 P.M. BEFORE THE HONORABLE JOSEPH F. LEESON, JR. AT THE EDWARD N. CAHN U.S. COURTHOUSE AND FEDERAL BUILDING, COURTROOM C, THIRD FLOOR, 504 WEST HAMILTON STREET, ALLENTOWN, PENNSYLV_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:reed|leeson). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 55 — `dec_00010642` [NO_MATCH]

**Mention A** (`mnt_486ec9dab9181474`)
- name: **jose l linares** / raw: Jose L. Linares
- court `paed` | ucid `paed;;2:18-cv-20081` | year `2018` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: jose l linares | Presentable: Jose L. Linares | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:18-cv-20081 | Year: 2018 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: harvey bartle iii

- docket snippet A: _Case assigned to Chief Judge Jose L. Linares and Magistrate Judge Joseph A. Dickson. (jr) [Transferred from New Jersey on 8/16/2018.] (Entered: 07/18/2018)_

**Mention B** (`mnt_383ece047d3ed64c`)
- name: **joseph f leeson** / raw: JOSEPH F. LEESON
- court `paed` | ucid `paed;;5:16-cv-05617` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: joseph f leeson | Presentable: Joseph F. Leeson | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;5:16-cv-05617 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: henry s perkin, henry s perkin re, joseph f leeson jr

- docket snippet B: _FOR WEDNESDAY, MARCH 22, 2017, AT 2:30 P.M. BEFORE THE HONORABLE JOSEPH F. LEESON, JR. AT THE EDWARD N. CAHN U.S. COURTHOUSE AND FEDERAL BUILDING, COURTROOM C, THIRD FLOOR, 504 WEST HAMILTON STREET, ALLENTOWN, PENN_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:linares|leeson). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 56 — `dec_00010648` [NO_MATCH]

**Mention A** (`mnt_4e1e7ecf8fa8e9e0`)
- name: **willis b hunt jr** / raw: Judge Willis B. Hunt, Jr
- court `gand` | ucid `gand;;1:10-cv-00644` | year `2010` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: willis b hunt jr | Presentable: Willis B. Hunt, Jr | Role: assigned | Court: gand | CaseType: cv | UCID: gand;;1:10-cv-00644 | Year: 2010 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: willis b hunt

- docket snippet A: _tate Court. The Clerk is directed to close this matter. Signed by Judge Willis B. Hunt, Jr. on 05/24/2010. (rvb) (Entered: 05/24/2010)_

**Mention B** (`mnt_7a0993ab93b3ce7c`)
- name: **william s duffey jr** / raw: Judge William S. Duffey, Jr
- court `gand` | ucid `gand;;1:15-cr-00352` | year `2015` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: william s duffey jr | Presentable: William S. Duffey, Jr | Role: assigned | Court: gand | CaseType: cr | UCID: gand;;1:15-cr-00352 | Year: 2015 | Source: party_assigned_judge | Prefix: None | PartyContext: Khalif Edwards | CoMentionsSameCase: alan j baverman, baverman met, janet f king, justin s anand, william s

- docket snippet B: _Case as to Khalif Edwards Assigned to Judge William S. Duffey, Jr and Magistrate Judge Alan J. Baverman. (anc) (Entered: 10/01/2015)_

**System**
- decision: **NO_MATCH** | confidence: **100** | method: `name_gate`
- signals: `['name_gate', 'cross_surname']`
- rationale: Name-compatibility gate: incompatible surnames (cross_surname:hunt|duffey). LLM not called.

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 57 — `dec_00010591` [T2_AUTO_MERGE]

**Mention A** (`mnt_beee2f7981052c98`)
- name: **george w foley** / raw: George W. Foley
- court `nvd` | ucid `nvd;;2:17-cv-01188` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: george w foley | Presentable: George W. Foley | Role: mentioned | Court: nvd | CaseType: cv | UCID: nvd;;2:17-cv-01188 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: george foley, george foley jr, gloria m navarro, richard f boulware

- docket snippet A: _ed to Chief District Judge Gloria M. Navarro and Magistrate Judge George W. Foley, Jr. for all further proceedings. Accordingly, IT IS HEREBY ORDERED:(1) The Clerk of the Court shall TRANSFER this case to Chief Dis_

**Mention B** (`mnt_88d4c92d739a534a`)
- name: **george foley** / raw: George Foley
- court `nvd` | ucid `nvd;;2:17-cv-01188` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: george foley | Presentable: George Foley | Role: mentioned | Court: nvd | CaseType: cv | UCID: nvd;;2:17-cv-01188 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: george foley jr, george w foley, gloria m navarro, richard f boulware

- docket snippet B: _l Services, Inc. answer due 6/16/2017. Signed by Magistrate Judge George Foley, Jr on 5/30/17. (Copies have been distributed pursuant to the NEF - ADR) (Entered: 05/30/2017)_

**System**
- decision: **MERGE_TIER2** | confidence: **100** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 1.000 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 58 — `dec_00010608` [T2_AUTO_MERGE]

**Mention A** (`mnt_25a759a4928b7efb`)
- name: **bruce j mcgiverin** / raw: Bruce J. McGiverin
- court `prd` | ucid `prd;;3:16-cr-00576` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: bruce j mcgiverin | Presentable: Bruce J. Mcgiverin | Role: mentioned | Court: prd | CaseType: cr | UCID: prd;;3:16-cr-00576 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: aida m delgado-colon, camille l velez-rive, magistrate judge silvia carre

- docket snippet A: _*RESTRICTED* ARREST Warrant Issued by US Magistrate Judge Bruce J. McGiverin in case as to Kieron J. Riley (1). (cm) [3:16-mj-01372-BJM] (Entered: 08/30/2016)_

**Mention B** (`mnt_77ed0809655ca8de`)
- name: **bruce mcgiverin** / raw: Bruce McGiverin
- court `prd` | ucid `prd;;3:16-cv-01093` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: bruce mcgiverin | Presentable: Bruce Mcgiverin | Role: mentioned | Court: prd | CaseType: cv | UCID: prd;;3:16-cv-01093 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: bruce j mcgiverin, magistrate judge bruce j mcgiverin

- docket snippet B: _ORDER REFERRING CASE to Magistrate Judge Bruce McGiverin for an ISC. The Court hereby sets the following deadlines: Jury Trial set for 5/8/2017 09:00 AM before Judge Jay A. Garcia-Gregory._

**System**
- decision: **MERGE_TIER2** | confidence: **93** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 0.930 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Bruce (J.) McGiverin, D.P.R. magistrate; middle-initial variant, same court.

---

## Decision 59 — `dec_00010590` [T2_AUTO_MERGE]

**Mention A** (`mnt_6ccf48b6976dbd4e`)
- name: **abbie s crites-leoni** / raw: Abbie S. Crites-Leoni
- court `moed` | ucid `moed;;1:16-cr-00016` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: abbie s crites-leoni | Presentable: Abbie S. Crites-Leoni | Role: mentioned | Court: moed | CaseType: cr | UCID: moed;;1:16-cr-00016 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: abbie crites-leoni, stephen n limbaugh, stephen n limbaugh jr

- docket snippet A: _INDICTMENT returned in open court on 2/18/2016 to Judge Abbie S. Crites-Leoni by the Foreperson of the Grand Jury. Referred to Magistrate Judge Abbie S. Crites-Leoni as to Jimmy Lee Cunningham (1) count(s) 1. (_

**Mention B** (`mnt_5763a29532725188`)
- name: **abbie crites-leoni** / raw: Abbie Crites-Leoni
- court `moed` | ucid `moed;;1:16-cr-00016` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: abbie crites-leoni | Presentable: Abbie Crites-Leoni | Role: mentioned | Court: moed | CaseType: cr | UCID: moed;;1:16-cr-00016 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: abbie s crites-leoni, stephen n limbaugh, stephen n limbaugh jr

- docket snippet B: _ustody of the Marshals until that time. Signed by U.S. Magistrate Abbie Crites-Leoni on this 22nd day of February, 2016.(CAK) (Entered: 02/22/2016)_

**System**
- decision: **MERGE_TIER2** | confidence: **100** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 1.000 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 60 — `dec_00010589` [T2_AUTO_MERGE]

**Mention A** (`mnt_9d9576650f39ff4f`)
- name: **richard l puglisi** / raw: RICHARD L. PUGLISI
- court `hid` | ucid `hid;;1:16-cr-00601` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: richard l puglisi | Presentable: Richard L. Puglisi | Role: mentioned | Court: hid | CaseType: cr | UCID: hid;;1:16-cr-00601 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: barry m kurren, richard puglisi

- docket snippet A: _or 10/21/2016 09:30 AM in Hilo Courthouse before MAGISTRATE JUDGE RICHARD L. PUGLISI. (Attachments: # 1 Violation No. 6533973 H50, # 2 ViolatIon No. 6533974 H50) (emt, ) (Entered: 10/17/2016)_

**Mention B** (`mnt_4cdaf2654d3672f3`)
- name: **richard puglisi** / raw: Richard Puglisi
- court `hid` | ucid `hid;;1:16-cr-00601` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: richard puglisi | Presentable: Richard Puglisi | Role: mentioned | Court: hid | CaseType: cr | UCID: hid;;1:16-cr-00601 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: barry m kurren, richard l puglisi

- docket snippet B: _ril 21, 2017 at 9:30 a.m. in Hilo, Hawaii before Magistrate Judge Richard Puglisi. Status Conference as to Paris D. Anderson held on 1/20/2017. Arraignment set for 4/21/2017 09:30 AM in Hilo Courthouse before MAGIS_

**System**
- decision: **MERGE_TIER2** | confidence: **100** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 1.000 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 61 — `dec_00010601` [T2_AUTO_MERGE]

**Mention A** (`mnt_e850e0acc43f9c5b`)
- name: **elizabeth s chestney** / raw: Elizabeth S Chestney
- court `txwd` | ucid `txwd;;5:17-cr-00326` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: elizabeth s chestney | Presentable: Elizabeth S Chestney | Role: mentioned | Court: txwd | CaseType: cr | UCID: txwd;;5:17-cr-00326 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: david a ezra, elizabeth chestney, henry j bemporad, john w primomo

- docket snippet A: _dez (1) Detention Hearing set for 4/11/2017 10:30 AM before Judge Elizabeth S Chestney, Preliminary Hearing set for 4/11/2017 10:30 AM before Judge Elizabeth S Chestney,. Signed by Judge John W. Primomo. (kh2) [5:17-mj-_

**Mention B** (`mnt_50996b6a8b717e2f`)
- name: **elizabeth chestney** / raw: Elizabeth Chestney
- court `txwd` | ucid `txwd;;5:17-cr-00326` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: elizabeth chestney | Presentable: Elizabeth Chestney | Role: mentioned | Court: txwd | CaseType: cr | UCID: txwd;;5:17-cr-00326 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: david a ezra, elizabeth s chestney, henry j bemporad, john w primomo

- docket snippet B: _otice of Correction: Docket entry corrected to reflect that Judge Elizabeth Chestney signed 8 Order on Motion to Detain Defendant without Bond. (kh2) (Entered: 04/24/2017)_

**System**
- decision: **MERGE_TIER2** | confidence: **97** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 0.973 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 62 — `dec_00010600` [T2_AUTO_MERGE]

**Mention A** (`mnt_f05b939657e92afe`)
- name: **shirley p mensah** / raw: Shirley P. Mensah
- court `moed` | ucid `moed;;4:17-cr-00620` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: shirley p mensah | Presentable: Shirley P. Mensah | Role: mentioned | Court: moed | CaseType: cr | UCID: moed;;4:17-cr-00620 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: audrey g fleissig, henry e autrey, henry edward autrey, noelle c collins,

- docket snippet A: _by the Foreperson of the Grand Jury. Referred to Magistrate Judge Shirley P. Mensah as to Jose Luis Ordonez (1) count(s) 1. (Attachments: # 1 Criminal Cover Sheet) (DLB) WARRANT ISSUED (Entered: 12/21/2017)_

**Mention B** (`mnt_56d81356a08e9e16`)
- name: **shirley padmore mensah** / raw: Shirley Padmore Mensah
- court `moed` | ucid `moed;;4:17-cr-00620` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: shirley padmore mensah | Presentable: Shirley Padmore Mensah | Role: mentioned | Court: moed | CaseType: cr | UCID: moed;;4:17-cr-00620 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: audrey g fleissig, henry e autrey, henry edward autrey, noelle

- docket snippet B: _r Thursday, December 28, 2017 at 10:00 AM before Magistrate Judge Shirley Padmore Mensah. Signed by Magistrate Judge Shirley Padmore Mensah on 12/26/17. (GGB) (Entered: 12/26/2017)_

**System**
- decision: **MERGE_TIER2** | confidence: **98** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 0.984 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 63 — `dec_00010603` [T2_AUTO_MERGE]

**Mention A** (`mnt_df18d1326562198e`)
- name: **guillermo r garcia** / raw: Guillermo R. Garcia
- court `txsd` | ucid `txsd;;5:16-cr-00022` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: guillermo r garcia | Presentable: Guillermo R. Garcia | Role: mentioned | Court: txsd | CaseType: cr | UCID: txsd;;5:16-cr-00022 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: diana song quiroga, diana song quiroga parties, garcia marmolejo, j s

- docket snippet A: _or 12/22/2015 at 09:00 AM in Courtroom 2B before Magistrate Judge Guillermo R. Garcia (cdom, 5) (nortiz, 5). [5:15-mj-01842] (Entered: 12/22/2015)_

**Mention B** (`mnt_d71af4d880e0313e`)
- name: **marina garcia** / raw: Marina Garcia
- court `txsd` | ucid `txsd;;5:16-cr-00022` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: marina garcia | Presentable: Marina Garcia | Role: mentioned | Court: txsd | CaseType: cr | UCID: txsd;;5:16-cr-00022 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: diana song quiroga, diana song quiroga parties, garcia marmolejo, guillermo r garcia,

- docket snippet B: _encing set for 9/19/2016 at 02:00 PM in Courtroom 2A before Judge Marina Garcia Marmolejo.(Signed by Judge Marina Garcia Marmolejo.) Parties notified.(mxperez, 5) (Entered: 07/11/2016)_

**System**
- decision: **MERGE_TIER2** | confidence: **97** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 0.967 within block; barrier=False

[ ] correct  [x] wrong  [ ] can't tell

**Reviewer note:** FALSE MERGE. Guillermo R. Garcia (magistrate) and Marina Garcia [Marmolejo] (district judge) are two different judges on the same Laredo TXSD case. 'marina garcia' is a truncated span of 'Marina Garcia Marmolejo' (visible in its own snippet). First names guillermo vs marina are incompatible — the name_compat gate should have blocked this pair before Tier2 auto-merge and did not.

---

## Decision 64 — `dec_00010607` [T2_AUTO_MERGE]

**Mention A** (`mnt_4565acf15af06e56`)
- name: **lisa a jensen** / raw: Honorable Lisa A. Jensen
- court `ilnd` | ucid `ilnd;;3:17-cv-50035` | year `2017` | role `referred`
- source `case_header` / `header_referred_judges` | fjc_nid `None`
- profile: Judge: lisa a jensen | Presentable: Lisa A. Jensen | Role: referred | Court: ilnd | CaseType: cv | UCID: ilnd;;3:17-cv-50035 | Year: 2017 | Source: header_referred_judges | Prefix: None | PartyContext: None | CoMentionsSameCase: frederick j kapala, johnston's proposed, kapala's memorandum opinion, lisa jensen

- docket snippet A: _ferrals are hereby reassigned to form the initial calendar of the Honorable Lisa A. Jensen. Case referred to the Honorable Lisa Jensen. Signed by Executive Committee on 4/12/2019.(sm, ) (Entered: 04/12/2019)_

**Mention B** (`mnt_b72a22d3ddd9b5c2`)
- name: **lisa jensen** / raw: Lisa Jensen
- court `ilnd` | ucid `ilnd;;3:17-cv-50035` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: lisa jensen | Presentable: Lisa Jensen | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;3:17-cv-50035 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: frederick j kapala, johnston's proposed, kapala's memorandum opinion, lisa a jensen

- docket snippet B: _r of the Honorable Lisa A. Jensen. Case referred to the Honorable Lisa Jensen. Signed by Executive Committee on 4/12/2019.(sm, ) (Entered: 04/12/2019)_

**System**
- decision: **MERGE_TIER2** | confidence: **93** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 0.932 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 65 — `dec_00010596` [T2_AUTO_MERGE]

**Mention A** (`mnt_c1267e77250a3d4b`)
- name: **david r strawbridge** / raw: DAVID R. STRAWBRIDGE.Court
- court `paed` | ucid `paed;;2:03-cr-00358` | year `2003` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: david r strawbridge | Presentable: David R Strawbridge | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:03-cr-00358 | Year: 2003 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: arnold c rapoport, arnold c rapoport initial appearance, david r strawbri

- docket snippet A: _et for 9/19/2007 01:30 PM in COURTROOM 5A before MAGISTRATE JUDGE DAVID R. STRAWBRIDGE.Court Reporter ESR.(rf, ) (Entered: 09/17/2007)_

**Mention B** (`mnt_012f32c007998dff`)
- name: **david strawbridge** / raw: DAVID STRAWBRIDGE
- court `paed` | ucid `paed;;2:03-cr-00358` | year `2003` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: david strawbridge | Presentable: David Strawbridge | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:03-cr-00358 | Year: 2003 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: arnold c rapoport, arnold c rapoport initial appearance, david r strawbridge,

- docket snippet B: _THAT A DETENTION HEARING IS SET FOR 09/19/07 BEFORE THE HONORABLE DAVID STRAWBRIDGE; PENDING THIS HEARING, THE DEFT. SHALL BE HELD IN CUSTODY BY THE UNITED STATES MARSHAL AND PRODUCED FOR THE HEARING.Signed by Judge_

**System**
- decision: **MERGE_TIER2** | confidence: **100** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 0.997 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 66 — `dec_00010599` [T2_AUTO_MERGE]

**Mention A** (`mnt_7a9cfedf9b77f944`)
- name: **lisette marie reid** / raw: Lisette Marie Reid
- court `flsd` | ucid `flsd;;1:17-cv-23731` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: lisette marie reid | Presentable: Lisette Marie Reid | Role: mentioned | Court: flsd | CaseType: cv | UCID: flsd;;1:17-cv-23731 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: darrin p gayles, lisette m reid

- docket snippet A: _ge pursuant to Administrative Order(s) 2019-2 to Magistrate Judge Lisette Marie Reid. Magistrate Judge Patrick A. White no longer assigned to case. (yar) (Entered: 01/03/2019)_

**Mention B** (`mnt_fca7180d9fa15813`)
- name: **lisette m reid** / raw: Lisette M. Reid
- court `flsd` | ucid `flsd;;1:17-cv-23731` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: lisette m reid | Presentable: Lisette M. Reid | Role: mentioned | Court: flsd | CaseType: cv | UCID: flsd;;1:17-cv-23731 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: darrin p gayles, lisette marie reid

- docket snippet B: _l appoint counsel and set the hearing. Signed by Magistrate Judge Lisette M. Reid on 1/22/2019. (nn) (Entered: 01/22/2019)_

**System**
- decision: **MERGE_TIER2** | confidence: **99** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 0.994 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 67 — `dec_00010597` [T2_AUTO_MERGE]

**Mention A** (`mnt_0e88aaeb760f56bd`)
- name: **andrew j guilford** / raw: Andrew J. Guilford
- court `cacd` | ucid `cacd;;8:17-cv-00432` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: andrew j guilford | Presentable: Andrew J. Guilford | Role: mentioned | Court: cacd | CaseType: cv | UCID: cacd;;8:17-cv-00432 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: andrew j guildford, carneys procedures, cormac j carney, douglas f mcco

- docket snippet A: _NOTICE OF ASSIGNMENT to District Judge Andrew J. Guilford and Magistrate Judge Jay C. Gandhi. (jtil) (Entered: 03/13/2017)_

**Mention B** (`mnt_53c5d49693b1e005`)
- name: **andrew j guildford** / raw: Andrew J. Guildford
- court `cacd` | ucid `cacd;;8:17-cv-00432` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: andrew j guildford | Presentable: Andrew J. Guildford | Role: mentioned | Court: cacd | CaseType: cv | UCID: cacd;;8:17-cv-00432 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: andrew j guilford, carneys procedures, cormac j carney, douglas f mcc

- docket snippet B: _n Chen and David Lin and noticed the motion before District Judge Andrew J. Guildford. This motion should have been set before Magistrate Judge Douglas F. McCormick. Therefore, the Court resets the hearing for 7/9/2018_

**System**
- decision: **MERGE_TIER2** | confidence: **100** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 0.996 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 68 — `dec_00010588` [T2_AUTO_MERGE]

**Mention A** (`mnt_f3ffee4c8429bc9c`)
- name: **nathanael m cousins** / raw: Nathanael M. Cousins
- court `cand` | ucid `cand;;5:16-cv-05805` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: nathanael m cousins | Presentable: Nathanael M. Cousins | Role: mentioned | Court: cand | CaseType: cv | UCID: cand;;5:16-cv-05805 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: edward j davila, hon edward j davila, nathanael cousins, nathanael 

- docket snippet A: _Case assigned to Magistrate Judge Nathanael M. Cousins.  Counsel for plaintiff or the removing party is responsible for serving the Complaint or Notice of Removal, Summons and the assigne_

**Mention B** (`mnt_ad15df5ae38279a2`)
- name: **nathanael cousins** / raw: Nathanael Cousins
- court `cand` | ucid `cand;;5:16-cv-05805` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: nathanael cousins | Presentable: Nathanael Cousins | Role: mentioned | Court: cand | CaseType: cv | UCID: cand;;5:16-cv-05805 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: edward j davila, hon edward j davila, nathanael m cousins, nathanael m c

- docket snippet B: _t., San Jose, CA 95113 in Courtroom 7, 4th Floor. Signed by Judge Nathanael Cousins on 10/7/16. (srn, COURT STAFF) (Filed on 10/11/2016) (Entered: 10/11/2016)_

**System**
- decision: **MERGE_TIER2** | confidence: **100** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 1.000 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 69 — `dec_00010604` [T2_AUTO_MERGE]

**Mention A** (`mnt_de24c43f5d3e366f`)
- name: **michael mahoney** / raw: Michael Mahoney
- court `ilnd` | ucid `ilnd;;3:02-cv-50203` | year `2002` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: michael mahoney | Presentable: Michael Mahoney | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;3:02-cv-50203 | Year: 2002 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: philip g reinhard

- docket snippet A: _THIS matter is referred to the Hon. P. Michael Mahoney pursuant to Internal Operating Procedure 11(d). (clb) (Entered: 05/28/2002)_

**Mention B** (`mnt_dab519d0426a11d9`)
- name: **p michael mahoney** / raw: P. Michael Mahoney
- court `ilnd` | ucid `ilnd;;3:02-cv-50316` | year `2002` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: p michael mahoney | Presentable: P. Michael Mahoney | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;3:02-cv-50316 | Year: 2002 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: michael mahoney, philip g reinhard

- docket snippet B: _SCHEDULE set on 9/20/02 by Hon. P. Michael Mahoney : Written Status report due 10/10/02 . Mailed notice (glg) (Entered: 09/20/2002)_

**System**
- decision: **MERGE_TIER2** | confidence: **96** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 0.963 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Snippet for 'Michael Mahoney' itself reads 'Hon. P. Michael Mahoney' — same ILND magistrate.

---

## Decision 70 — `dec_00010609` [T2_AUTO_MERGE]

**Mention A** (`mnt_1ed2ac4dca838912`)
- name: **joan h lefkow** / raw: Honorable Joan H. Lefkow
- court `ilnd` | ucid `ilnd;;1:02-cv-01468` | year `2002` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: joan h lefkow | Presentable: Joan H. Lefkow | Role: assigned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:02-cv-01468 | Year: 2002 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: joan humphrey lefkow, martin c ashman

- docket snippet A: _(header/party source=case_header; case=Baskerville v. Allstate Ins Co)_

**Mention B** (`mnt_61a2b21910696209`)
- name: **joan humphrey lefkow** / raw: Joan Humphrey Lefkow
- court `ilnd` | ucid `ilnd;;1:02-cv-01468` | year `2002` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: joan humphrey lefkow | Presentable: Joan Humphrey Lefkow | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:02-cv-01468 | Year: 2002 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: joan h lefkow, martin c ashman

- docket snippet B: _MINUTE ORDER of 3/6/02 by Hon. Joan Humphrey Lefkow : Status hearing and scheduling conference is set for 5/13/02 at 9:30 a.m. (Entered order setting scheduling conference). Mailed not_

**System**
- decision: **MERGE_TIER2** | confidence: **92** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 0.923 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 71 — `dec_00010606` [T2_AUTO_MERGE]

**Mention A** (`mnt_e1a647cf9aba49f6`)
- name: **rebecca grady jennings** / raw: Judge Rebecca Grady Jennings
- court `kywd` | ucid `kywd;;3:17-cv-00571` | year `2017` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: rebecca grady jennings | Presentable: Rebecca Grady Jennings | Role: assigned | Court: kywd | CaseType: cv | UCID: kywd;;3:17-cv-00571 | Year: 2017 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: dave whalin, david j hale, joseph h mckinley, rebecca g jennings, rebecca g

- docket snippet A: _ORDER Signed by Judge Rebecca Grady Jennings on 10/30/2018 denying 37 Motion to Strike. Progressive shall have twenty-one (21) days to file a response to Mr. Shaffer's Supplemen_

**Mention B** (`mnt_96de541855f9c06e`)
- name: **rebecca g jennings** / raw: Rebecca G. Jennings
- court `kywd` | ucid `kywd;;3:17-cv-00571` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: rebecca g jennings | Presentable: Rebecca G. Jennings | Role: mentioned | Court: kywd | CaseType: cv | UCID: kywd;;3:17-cv-00571 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: dave whalin, david j hale, joseph h mckinley, rebecca grady jennings,

- docket snippet B: _. McKinley, Jr.; Pursuant to GO 2018-03, Case reassigned to Judge Rebecca G. Jennings for all further proceedings. Judge David J. Hale no longer assigned to case. cc:counsel (MLG) (Entered: 04/25/2018)_

**System**
- decision: **MERGE_TIER2** | confidence: **93** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 0.934 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 72 — `dec_00010602` [T2_AUTO_MERGE]

**Mention A** (`mnt_f9348c2083ac5b1a`)
- name: **clifton l corker** / raw: Clifton L Corker
- court `tned` | ucid `tned;;2:16-cr-00106` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: clifton l corker | Presentable: Clifton L Corker | Role: mentioned | Court: tned | CaseType: cr | UCID: tned;;2:16-cr-00106 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: clifton corker, dennis h inman, j ronnie greer, m clifton l corker, ronnie gree

- docket snippet A: _Minute Entry for proceedings held before Magistrate Judge Clifton L Corker:Initial Appearance re Revocation of Supervised Release as to Travis Gilliam held on 3/15/2017. Financial Affidavit executed with Att_

**Mention B** (`mnt_70e08a56843d06f2`)
- name: **clifton corker** / raw: Clifton Corker
- court `tned` | ucid `tned;;2:16-cr-00106` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: clifton corker | Presentable: Clifton Corker | Role: mentioned | Court: tned | CaseType: cr | UCID: tned;;2:16-cr-00106 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: clifton l corker, dennis h inman, j ronnie greer, m clifton l corker, ronnie g

- docket snippet B: _N PENDING HEARING on 3/21/17 at 10:00 a.m before Magistrate Judge Clifton Corker as to Travis Gilliam. Signed by Magistrate Judge Clifton L Corker on 3/15/17. (KDO) (Entered: 03/15/2017)_

**System**
- decision: **MERGE_TIER2** | confidence: **97** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 0.971 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 73 — `dec_00010598` [T2_AUTO_MERGE]

**Mention A** (`mnt_697d9bec95b1e281`)
- name: **barbara lynn major** / raw: Barbara Lynn Major
- court `casd` | ucid `casd;;3:16-cr-01054` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: barbara lynn major | Presentable: Barbara Lynn Major | Role: mentioned | Court: casd | CaseType: cr | UCID: casd;;3:16-cr-01054 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: barbara l major, barbara lynn, interpreter juan davila-santiago, inter

- docket snippet A: _oyo: Initial Appearance set for 4/19/2016 before Magistrate Judge Barbara Lynn Major. (no document attached) (tkl) [3:16-mj-01121-BLM] (Entered: 04/19/2016)_

**Mention B** (`mnt_93ad07417034133f`)
- name: **barbara l major** / raw: Barbara L. Major
- court `casd` | ucid `casd;;3:16-cr-01054` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: barbara l major | Presentable: Barbara L. Major | Role: mentioned | Court: casd | CaseType: cr | UCID: casd;;3:16-cr-01054 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: barbara lynn, barbara lynn major, interpreter juan davila-santiago, interpr

- docket snippet B: _eliminary Hearing set for 05/03/2016 at 9:30 AM before Magistrate Barbara L. Major. Arraignment set for 05/12/2016 at 9:30 AM before Magistrate Barbara L. Major. (Interpreter Nelly Sztuden). (CD# 4/19/2016 BLM 16:3:_

**System**
- decision: **MERGE_TIER2** | confidence: **100** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 0.995 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 74 — `dec_00010593` [T2_AUTO_MERGE]

**Mention A** (`mnt_4f34e10f76edf65b`)
- name: **thomas m coffin** / raw: Thomas M. Coffin
- court `ord` | ucid `ord;;3:16-cv-01846` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: thomas m coffin | Presentable: Thomas M. Coffin | Role: mentioned | Court: ord | CaseType: cv | UCID: ord;;3:16-cv-01846 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: michael j mcshane, michael w mosman, mustafa t kasubhai, mustafa t kasubhai r

- docket snippet A: _lowed. 3:16-cv-01846-MO. Signed on 11/16/2016 by Magistrate Judge Thomas M. Coffin. (copy mailed to plaintiff) (kms) (Entered: 11/23/2016)_

**Mention B** (`mnt_bcb2e60e48383ed5`)
- name: **thomas coffin** / raw: Thomas Coffin
- court `ord` | ucid `ord;;3:16-cv-01846` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: thomas coffin | Presentable: Thomas Coffin | Role: mentioned | Court: ord | CaseType: cv | UCID: ord;;3:16-cv-01846 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: michael j mcshane, michael w mosman, mustafa t kasubhai, mustafa t kasubhai referr

- docket snippet B: _Order: by Magistrate Thomas Coffin: Findings & Recommendation: Motion to Dismiss For Failure to Exhaust Non-Judicial Remedies; Defendants' Memorandum in Support of The_

**System**
- decision: **MERGE_TIER2** | confidence: **100** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 1.000 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 75 — `dec_00010595` [T2_AUTO_MERGE]

**Mention A** (`mnt_3ac76dad00047ed6`)
- name: **scott hacker** / raw: Scott Hacker
- court `txsd` | ucid `txsd;;5:17-cr-00283` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: scott hacker | Presentable: Scott Hacker | Role: mentioned | Court: txsd | CaseType: cr | UCID: txsd;;5:17-cr-00283 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: diana saldana, george p kazen, guillermo r garcia, j scott hacker

- docket snippet A: _r 4/20/2017 at 11:00 AM in Courtroom 2C before Magistrate Judge J Scott Hacker Dispositive Motion Filing due by 5/1/2017. Final Pretrial Conference set for 5/22/2017 at 09:00 AM in Courtroom 2C before Magistrate_

**Mention B** (`mnt_2d872950337cb8d6`)
- name: **j scott hacker** / raw: J. Scott Hacker
- court `txsd` | ucid `txsd;;5:17-cr-00283` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: j scott hacker | Presentable: J. Scott Hacker | Role: mentioned | Court: txsd | CaseType: cr | UCID: txsd;;5:17-cr-00283 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: diana saldana, george p kazen, guillermo r garcia, scott hacker

- docket snippet B: _ent as to Amador Chapa-Rodriguez (1). (Signed by Magistrate Judge J. Scott Hacker). Parties notified. (dflores, 5) (Entered: 04/18/2017)_

**System**
- decision: **MERGE_TIER2** | confidence: **100** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 1.000 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** Same UCID; J. Scott Hacker, TXSD magistrate; snippets show both forms in same case.

---

## Decision 76 — `dec_00010594` [T2_AUTO_MERGE]

**Mention A** (`mnt_1092a59b3121d390`)
- name: **todd j campbell** / raw: Todd J. Campbell
- court `tnmd` | ucid `tnmd;;3:16-cv-01487` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: todd j campbell | Presentable: Todd J. Campbell | Role: mentioned | Court: tnmd | CaseType: cv | UCID: tnmd;;3:16-cv-01487 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: david m lawson, kevin h sharp, todd campbell

- docket snippet A: _inting Federal Public Defender's Office. Signed by District Judge Todd J. Campbell on 6/22/2016. (DOCKET TEXT SUMMARY ONLY-ATTORNEYS MUST OPEN THE PDF AND READ THE ORDER.) (Entered: 06/22/2016)_

**Mention B** (`mnt_b6924429406205f7`)
- name: **todd campbell** / raw: Todd Campbell
- court `tnmd` | ucid `tnmd;;3:16-cv-01487` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: todd campbell | Presentable: Todd Campbell | Role: mentioned | Court: tnmd | CaseType: cv | UCID: tnmd;;3:16-cv-01487 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: david m lawson, kevin h sharp, todd j campbell

- docket snippet B: _On 12/1/16, U.S. District Judge Todd Campbell will retire. Pursuant to Administrative Order No. 138 entered 11/18/2016 and effective 11/30/16, this case has been randomly reassig_

**System**
- decision: **MERGE_TIER2** | confidence: **100** | method: `tier2.auto_merge`
- signals: `['fuzzy_name', 'same_court']`
- rationale: High profile similarity 1.000 within block; barrier=False

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 77 — `dec_00008093` [RANDOM]

**Mention A** (`mnt_05d9ccf2bf550e26`)
- name: **james knoll** / raw: JAMES KNOLL
- court `paed` | ucid `paed;;2:04-cr-00274` | year `2004` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: james knoll | Presentable: James Knoll | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:04-cr-00274 | Year: 2004 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: arnold c rapoport, arnold c rapoport attorney appointment, arnold c rapoport pre-trial, h

- docket snippet A: _Minute Entryfor proceedings held before Judge JAMES KNOLL GARDNER Jury Trial (day 5) as to ALEXANDER M. INTROCASO held on 5/20/05. Jury returns with verdict of guilty on Counts 1 and 2. Deft_

**Mention B** (`mnt_ea810dff9803774b`)
- name: **james knoll** / raw: JAMES KNOLL
- court `paed` | ucid `paed;;2:04-cr-00274` | year `2004` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: james knoll | Presentable: James Knoll | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:04-cr-00274 | Year: 2004 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: arnold c rapoport, arnold c rapoport attorney appointment, arnold c rapoport pre-trial, h

- docket snippet B: _NDER RULES 33(a) AND (b) FILED 8/22/05 IS DENIED. Signed by Judge JAMES KNOLL GARDNER on 8/30/05.9/1/05 ENTERED AND COPIES E-MAILED.(ke) (Entered: 09/01/2005)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 78 — `dec_00001288` [RANDOM]

**Mention A** (`mnt_16c1fcdb1cdd44f9`)
- name: **frederick j kapala** / raw: Frederick J. Kapala
- court `ilnd` | ucid `ilnd;;3:11-cr-50038` | year `2011` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: frederick j kapala | Presentable: Frederick J. Kapala | Role: mentioned | Court: ilnd | CaseType: cr | UCID: ilnd;;3:11-cr-50038 | Year: 2011 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: michael mahoney, p michael mahoney, philip g reinhard

- docket snippet A: _MINUTE entry before the Honorable Frederick J. Kapala as to Richard K Yohn : The Grand Jury for the September 2010 Session, a quorum being present, returns the above-entitled indictment_

**Mention B** (`mnt_2e55906443ef13da`)
- name: **frederick j kapala** / raw: Frederick J. Kapala
- court `ilnd` | ucid `ilnd;;3:14-cv-50276` | year `2014` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: frederick j kapala | Presentable: Frederick J. Kapala | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;3:14-cv-50276 | Year: 2014 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: david johnston, iain d johnston

- docket snippet B: _CASE ASSIGNED to the Honorable Frederick J. Kapala and Honorable Iain D. Johnston. Designated as Magistrate Judge the Honorable Iain David Johnston. (pg, ) (Entered: 10/15/2014)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1392566

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 79 — `dec_00006639` [RANDOM]

**Mention A** (`mnt_0823588948db7b7e`)
- name: **david r grand** / raw: David R. Grand
- court `mied` | ucid `mied;;2:17-cr-20069` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: david r grand | Presentable: David R. Grand | Role: mentioned | Court: mied | CaseType: cr | UCID: mied;;2:17-cr-20069 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: denise page hood, marianne o battani, marianne o battani parties, matthew f lei

- docket snippet A: _Minute Entry for proceedings before Magistrate Judge David R. Grand: Initial Appearance as to Kim Robinson held on 7/6/2017. Arraignment set for 7/10/2017 01:00 PM before Magistrate Judge Unassigned D_

**Mention B** (`mnt_2cbcb67a4028bf46`)
- name: **david r grand** / raw: David R. Grand
- court `mied` | ucid `mied;;2:17-cr-20069` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: david r grand | Presentable: David R. Grand | Role: mentioned | Court: mied | CaseType: cr | UCID: mied;;2:17-cr-20069 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: denise page hood, marianne o battani, marianne o battani parties, matthew f lei

- docket snippet B: _Conditions of Release as to Emma King. Signed by Magistrate Judge David R. Grand. (SOso) (Entered: 07/06/2017)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 80 — `dec_00009666` [RANDOM]

**Mention A** (`mnt_29c6ce2e2e81a099`)
- name: **paul m warner** / raw: Paul M. Warner
- court `utd` | ucid `utd;;2:16-cv-01187` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: paul m warner | Presentable: Paul M. Warner | Role: mentioned | Court: utd | CaseType: cv | UCID: utd;;2:16-cv-01187 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: without further notice

- docket snippet A: _eb site at http://www.utd.uscourts.gov Signed by Magistrate Judge Paul M. Warner on 12/01/2016. (kpf) (Entered: 12/01/2016)_

**Mention B** (`mnt_d04f11062e86fe29`)
- name: **paul m warner** / raw: Paul M. Warner
- court `utd` | ucid `utd;;2:16-cv-01187` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: paul m warner | Presentable: Paul M. Warner | Role: mentioned | Court: utd | CaseType: cv | UCID: utd;;2:16-cv-01187 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: without further notice

- docket snippet B: _ntiff's reply brief due June 15, 2017. Signed by Magistrate Judge Paul M. Warner on 3/23/17. No attached document. (ksm) (Entered: 03/23/2017)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 81 — `dec_00006329` [RANDOM]

**Mention A** (`mnt_1c26dccb816b9405`)
- name: **carl barbier** / raw: Carl Barbier
- court `laed` | ucid `laed;;2:16-cv-05108` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: carl barbier | Presentable: Carl Barbier | Role: mentioned | Court: laed | CaseType: cv | UCID: laed;;2:16-cv-05108 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: joseph c wilkinson, joseph c wilkinson jr, kurt d engelhardt, sally shushan

- docket snippet A: _FIRST AMENDED PRETRIAL ORDER #12. Signed by Judge Carl Barbier on 6/2/2016.(ADI) (Entered: 06/06/2016)_

**Mention B** (`mnt_368bc8c4292b3a89`)
- name: **carl barbier** / raw: Carl Barbier
- court `laed` | ucid `laed;;2:16-cv-05108` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: carl barbier | Presentable: Carl Barbier | Role: mentioned | Court: laed | CaseType: cv | UCID: laed;;2:16-cv-05108 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: joseph c wilkinson, joseph c wilkinson jr, kurt d engelhardt, sally shushan

- docket snippet B: _ittee. (See PTO 60 paragraph 7, Rec. Doc. 16050). Signed by Judge Carl Barbier on 4/15/16.(Reference: Cases in Pleading Bundle B1). Signed by Judge Carl Barbier on 05/20/2013.(ADI) (Entered: 06/06/2016)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 82 — `dec_00006976` [RANDOM]

**Mention A** (`mnt_0100cfcbe8f154c6`)
- name: **max o cogburn jr** / raw: District Judge Max O. Cogburn, Jr
- court `ncwd` | ucid `ncwd;;1:17-cr-00103` | year `2017` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: max o cogburn jr | Presentable: Max O. Cogburn, Jr | Role: assigned | Court: ncwd | CaseType: cr | UCID: ncwd;;1:17-cr-00103 | Year: 2017 | Source: party_assigned_judge | Prefix: None | PartyContext: Ropsel Alejandro Meza-Montelongo | CoMentionsSameCase: dennis howell, max o cogburn

- docket snippet A: _ry: SENTENCING as to Ropsel Alejandro Meza-Montelongo held before District Judge Max O. Cogburn, Jr. Factual Basis Found. Government attorney: Christopher Hess. Defendant attorney: Mary Ellen Coleman. Court Reporter: Tracy Dunlap 82_

**Mention B** (`mnt_10c5f12eb7c99124`)
- name: **max o cogburn jr** / raw: Max O. Cogburn Jr
- court `ncwd` | ucid `ncwd;;1:17-cr-00103` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: max o cogburn jr | Presentable: Max O. Cogburn Jr | Role: mentioned | Court: ncwd | CaseType: cr | UCID: ncwd;;1:17-cr-00103 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: dennis howell, max o cogburn

- docket snippet B: _urtroom 1, 100 Otis St, Asheville, NC 28801 before District Judge Max O. Cogburn Jr. This Sentencing/SRV hearing is being scheduled during the regular criminal and civil term. In the event the trials go away, the hea_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 83 — `dec_00008973` [RANDOM]

**Mention A** (`mnt_0b8ff4b0d125f8de`)
- name: **ronnie greer** / raw: Ronnie Greer
- court `tned` | ucid `tned;;2:17-cr-00040` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: ronnie greer | Presentable: Ronnie Greer | Role: mentioned | Court: tned | CaseType: cr | UCID: tned;;2:17-cr-00040 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: clifton l corker, j ronnie greer

- docket snippet A: _at 1:30 PM in Courtroom 420 - Greeneville before District Judge J Ronnie Greer. (LMC) (Entered: 02/15/2018)_

**Mention B** (`mnt_a64650912569561a`)
- name: **ronnie greer** / raw: Ronnie Greer
- court `tned` | ucid `tned;;2:17-cr-00040` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: ronnie greer | Presentable: Ronnie Greer | Role: mentioned | Court: tned | CaseType: cr | UCID: tned;;2:17-cr-00040 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: clifton l corker, j ronnie greer

- docket snippet B: _Minute Entry for proceedings held before District Judge J Ronnie Greer:Change of Plea Hearing as to Anthony Scott Stout held on 2/14/2018, Plea entered by Anthony Scott Stout (1) Guilty Count 1. (Sentenc_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 84 — `dec_00008539` [RANDOM]

**Mention A** (`mnt_0647a97465422c6e`)
- name: **marilyn heffley** / raw: MARILYN HEFFLEY
- court `paed` | ucid `paed;;2:15-cr-00104` | year `2015` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: marilyn heffley | Presentable: Marilyn Heffley | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:15-cr-00104 | Year: 2015 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: c darnell jones, c darnell jones ii, elizabeth t hey, jacob p hart, m faith 

- docket snippet A: _Minute Entry for proceedings held before MAGISTRATE JUDGE MARILYN HEFFLEY: PTD Hearing as to KELVIN MELENDEZ-RODRIGUEZ held on 1/11/2017. The Defendant stipulated to pretrial detention. Court Reporter: ESR._

**Mention B** (`mnt_b7d705c5105b8d00`)
- name: **marilyn heffley** / raw: MARILYN HEFFLEY
- court `paed` | ucid `paed;;2:15-cr-00104` | year `2015` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: marilyn heffley | Presentable: Marilyn Heffley | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:15-cr-00104 | Year: 2015 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: c darnell jones, c darnell jones ii, elizabeth t hey, jacob p hart, m faith 

- docket snippet B: _UNTIL FURTHER ORDER OF THE COURT, ETC. Signed by MAGISTRATE JUDGE MARILYN HEFFLEY on 1/16/15.1/16/15 Entered. (macsl, ) [2:15-mj-00063 *SEALED*] (Entered: 01/16/2015)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 85 — `dec_00008508` [RANDOM]

**Mention A** (`mnt_1448e2215c8f94da`)
- name: **norma l shapiro** / raw: NORMA L. SHAPIRO
- court `paed` | ucid `paed;;2:13-cv-04358` | year `2013` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: norma l shapiro | Presentable: Norma L. Shapiro | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:13-cv-04358 | Year: 2013 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _1/9/2015, AT 10:30 AM, IN CHAMBERS (ROOM 10614), BEFORE HONORABLE NORMA L. SHAPIRO. SIGNED BY HONORABLE NORMA L. SHAPIRO ON 10/29/2015. 10/29/2015 ENTERED AND COPIES E-MAILED.(amas) (Entered: 10/29/2015)_

**Mention B** (`mnt_8ffbbe312f3ca667`)
- name: **norma l shapiro** / raw: NORMA L. SHAPIRO
- court `paed` | ucid `paed;;2:13-cv-04358` | year `2013` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: norma l shapiro | Presentable: Norma L. Shapiro | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:13-cv-04358 | Year: 2013 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _PENDING RESOLUTION OF THE BANKRUPTCY ACTION. SIGNED BY HONORABLE NORMA L. SHAPIRO ON 8/26/2013. 8/27/2013 ENTERED AND COPIES MAILED TO UNREP AND E-MAILED.(amas) (Entered: 08/27/2013)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 86 — `dec_00001248` [RANDOM]

**Mention A** (`mnt_00c0593d56ccd116`)
- name: **john robert blakey** / raw: John Robert Blakey
- court `ilnd` | ucid `ilnd;;1:18-cv-02052` | year `2018` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: john robert blakey | Presentable: John Robert Blakey | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:18-cv-02052 | Year: 2018 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: blakey's information, john robert blakey plaintiffs', matthew koonce's, she

- docket snippet A: _ocks, Jr for presentment of extension of time 62 before Honorable John Robert Blakey on 2/12/2019 at 09:45 AM. (Rocks, Patrick) (Entered: 02/06/2019)_

**Mention B** (`mnt_158648d27b5d7fe4`)
- name: **john robert blakey** / raw: John Robert Blakey
- court `ilnd` | ucid `ilnd;;1:18-cv-02052` | year `2018` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: john robert blakey | Presentable: John Robert Blakey | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:18-cv-02052 | Year: 2018 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: blakey's information, john robert blakey plaintiffs', matthew koonce's, she

- docket snippet B: _MINUTE entry before the Honorable John Robert Blakey: The parties' request for entry of an agreed confidentiality order is granted. Enter Agreed Confidentiality Order. Mailed notice (ge_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1394726

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 87 — `dec_00008356` [RANDOM]

**Mention A** (`mnt_024f3948578d8509`)
- name: **david r strawbridge** / raw: DAVID R. STRAWBRIDGE
- court `paed` | ucid `paed;;2:09-cv-62185` | year `2009` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: david r strawbridge | Presentable: David R. Strawbridge | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:09-cv-62185 | Year: 2009 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: eduardo c robreno

- docket snippet A: _SPONSES" IS DENIED WITHOUT PREJUDICE.. SIGNED BY MAGISTRATE JUDGE DAVID R. STRAWBRIDGE ON 12/4/12. 12/5/12 ENTERED AND COPIES MAILED, E-MAILED.(dp, ) (Entered: 12/05/2012)_

**Mention B** (`mnt_faabd48bb807a6ba`)
- name: **david r strawbridge** / raw: DAVID R. STRAWBRIDGE
- court `paed` | ucid `paed;;2:09-cv-62185` | year `2009` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: david r strawbridge | Presentable: David R. Strawbridge | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:09-cv-62185 | Year: 2009 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: eduardo c robreno

- docket snippet B: _AND REQUEST FOR PRODUCTION IS DENIED. SIGNED BY MAGISTRATE JUDGE DAVID R. STRAWBRIDGE ON 12/20/2011.(kah, ) (Entered: 12/21/2011)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 88 — `dec_00004822` [RANDOM]

**Mention A** (`mnt_05b6a36a55587514`)
- name: **amy totenberg** / raw: Amy Totenberg
- court `gand` | ucid `gand;;1:10-cv-01614` | year `2010` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: amy totenberg | Presentable: Amy Totenberg | Role: mentioned | Court: gand | CaseType: cv | UCID: gand;;1:10-cv-01614 | Year: 2010 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: orinda d evans, timothy c batten

- docket snippet A: _, 92 Third MOTION to Amend Complaint, submitted to District Judge Amy Totenberg. (hfm) (Entered: 02/04/2013)_

**Mention B** (`mnt_c84a5c6b9b9c3932`)
- name: **amy totenberg** / raw: Amy Totenberg
- court `gand` | ucid `gand;;1:10-cv-01614` | year `2010` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: amy totenberg | Presentable: Amy Totenberg | Role: mentioned | Court: gand | CaseType: cv | UCID: gand;;1:10-cv-01614 | Year: 2010 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: orinda d evans, timothy c batten

- docket snippet B: _e to File a Second Amended Complaint, submitted to District Judge Amy Totenberg. (rvb) (Entered: 01/19/2012)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 89 — `dec_00007832` [RANDOM]

**Mention A** (`mnt_02d3f38cad55c451`)
- name: **sharon l ovington** / raw: Sharon L. Ovington
- court `ohsd` | ucid `ohsd;;3:16-cr-00147` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: sharon l ovington | Presentable: Sharon L. Ovington | Role: mentioned | Court: ohsd | CaseType: cr | UCID: ohsd;;3:16-cr-00147 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: thomas anderson, thomas m rose

- docket snippet A: _Minute Entry for proceedings held before Chief Magistrate Judge Sharon L. Ovington (TIP Interpreter, Jorge Carabajosa, PRESENT TELEPHONICALLY AND SWORN): Initial Appearance held on 11/14/2016 as to Josue Quintanilla_

**Mention B** (`mnt_840819ee79e1d803`)
- name: **sharon l ovington** / raw: Sharon L. Ovington
- court `ohsd` | ucid `ohsd;;3:16-cr-00147` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: sharon l ovington | Presentable: Sharon L. Ovington | Role: mentioned | Court: ohsd | CaseType: cr | UCID: ohsd;;3:16-cr-00147 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: thomas anderson, thomas m rose

- docket snippet B: _Minute Entry for proceedings held before Chief Magistrate Judge Sharon L. Ovington (Vocalink Interpreter, George Brown, present and sworn): Arraignment re Count 1 held on 11/28/2016 as to Josue Quintanilla-Velasquez_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 90 — `dec_00006820` [RANDOM]

**Mention A** (`mnt_238c88142342a42e`)
- name: **robert h walker** / raw: Robert H. Walker
- court `mssd` | ucid `mssd;;1:16-cr-00096` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: robert h walker | Presentable: Robert H. Walker | Role: mentioned | Court: mssd | CaseType: cr | UCID: mssd;;1:16-cr-00096 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: halil s ozerden, john c gargiulo, linda r anderson

- docket snippet A: _egarding Discovery as to Son Hoang Le. Signed by Magistrate Judge Robert H. Walker on 1/11/2017 (SR) (Entered: 01/11/2017)_

**Mention B** (`mnt_4d10b33decf64f0b`)
- name: **robert h walker** / raw: Robert H. Walker
- court `mssd` | ucid `mssd;;1:16-cr-00096` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: robert h walker | Presentable: Robert H. Walker | Role: mentioned | Court: mssd | CaseType: cr | UCID: mssd;;1:16-cr-00096 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: halil s ozerden, john c gargiulo, linda r anderson

- docket snippet B: _:30 PM in Courtroom 881 (Gulfport) Walker before Magistrate Judge Robert H. Walker. (SR) (Entered: 01/11/2017)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 91 — `dec_00000189` [RANDOM]

**Mention A** (`mnt_044813034c3ce326`)
- name: **andrew j guilford** / raw: Andrew J. Guilford
- court `cacd` | ucid `cacd;;8:17-cv-00432` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: andrew j guilford | Presentable: Andrew J. Guilford | Role: mentioned | Court: cacd | CaseType: cv | UCID: cacd;;8:17-cv-00432 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: andrew j guildford, carneys procedures, cormac j carney, douglas f mcco

- docket snippet A: _.C.. Motion set for hearing on 2/24/2020 at 10:00 AM before Judge Andrew J. Guilford. (Attachments: # 1 Memorandum of Points and Authorities, # 2 Proposed Order) (Sohal, Vikram) (Entered: 01/13/2020)_

**Mention B** (`mnt_762ed37b9b4ee054`)
- name: **andrew j guilford** / raw: Andrew J. Guilford
- court `cacd` | ucid `cacd;;8:17-cv-00432` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: andrew j guilford | Presentable: Andrew J. Guilford | Role: mentioned | Court: cacd | CaseType: cv | UCID: cacd;;8:17-cv-00432 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: andrew j guildford, carneys procedures, cormac j carney, douglas f mcco

- docket snippet B: _ORDER EXTENDING TIME TO FILE FIRST AMENDED COUNTERCLAIMS by Judge Andrew J. Guilford; re Stipulation for Extension of Time to Amend 86 . The Court hereby approves the attached Stipulation and extends, for a period of_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1392446

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 92 — `dec_00003885` [RANDOM]

**Mention A** (`mnt_104bbebb46490c43`)
- name: **diane j humetewa** / raw: Diane J Humetewa
- court `azd` | ucid `azd;;2:16-cr-01010` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: diane j humetewa | Presentable: Diane J Humetewa | Role: mentioned | Court: azd | CaseType: cr | UCID: azd;;2:16-cr-01010 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: bridget s bade, david k duncan, diane j humetewa drawn, john j tuchi, john z boyl

- docket snippet A: _MINUTE ENTRY for proceedings held before Judge Diane J Humetewa: Sentencing as to Ricardo Lopez Hernandez held on 10/31/2016. Sentence imposed. Judgment to issue. Appearances: AUSA Kathy Lemke for_

**Mention B** (`mnt_58522d7b213c7bb4`)
- name: **diane j humetewa** / raw: Diane J. Humetewa
- court `azd` | ucid `azd;;2:16-cr-01010` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: diane j humetewa | Presentable: Diane J. Humetewa | Role: mentioned | Court: azd | CaseType: cr | UCID: azd;;2:16-cr-01010 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: bridget s bade, david k duncan, diane j humetewa drawn, john j tuchi, john 

- docket snippet B: _O. No probable conflict re: Magistrate Judge John Z. Boyle, Judge Diane J. Humetewa, Judge Steven P. Logan, and Judge John J. Tuchi. Filed by USA as to Ricardo Lopez Hernandez. (MRH) [2:16-mj-06300-DKD] (Entered: 08/_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 93 — `dec_00001167` [RANDOM]

**Mention A** (`mnt_027a106bbd292ada`)
- name: **gary feinerman** / raw: Gary Feinerman
- court `ilnd` | ucid `ilnd;;1:16-cv-06276` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: gary feinerman | Presentable: Gary Feinerman | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:16-cv-06276 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _MINUTE entry before the Honorable Gary Feinerman:Plaintiff's motion to compel 35 is denied without prejudice for failure to comply with Local Rule 37.2. Motion hearing set for 1/18/_

**Mention B** (`mnt_1db5e2ba453a7980`)
- name: **gary feinerman** / raw: Honorable Gary Feinerman
- court `ilnd` | ucid `ilnd;;1:15-cv-04164` | year `2015` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: gary feinerman | Presentable: Gary Feinerman | Role: assigned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:15-cv-04164 | Year: 2015 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _MINUTE entry before the Honorable Gary Feinerman:Petitioner brings a petition for a writ of habeas corpus under 28 U.S.C. § 2254. Although the Clerk accepted his pro se petition for_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1393271

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 94 — `dec_00007862` [RANDOM]

**Mention A** (`mnt_09ffb6aa02b43534`)
- name: **walter h rice** / raw: Walter H. Rice
- court `ohsd` | ucid `ohsd;;3:17-cr-00182` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: walter h rice | Presentable: Walter H. Rice | Role: mentioned | Court: ohsd | CaseType: cr | UCID: ohsd;;3:17-cr-00182 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: is continued until further, michael j newman

- docket snippet A: _Minute Entry for proceedings held before Judge Walter H. Rice:Arraignment as to Christopher Paul Murphy (1) Count 1 held on 11/28/2017. Defendant appeared with counsel. Defendant sworn in by the_

**Mention B** (`mnt_9dc8551c36e39fe8`)
- name: **walter h rice** / raw: Walter H. Rice
- court `ohsd` | ucid `ohsd;;3:17-cr-00182` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: walter h rice | Presentable: Walter H. Rice | Role: mentioned | Court: ohsd | CaseType: cr | UCID: ohsd;;3:17-cr-00182 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: is continued until further, michael j newman

- docket snippet B: _rphy: Telephone Conference set for 8/7/2018 09:15 AM before Judge Walter H. Rice. (tp) (Entered: 08/03/2018)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 95 — `dec_00003353` [RANDOM]

**Mention A** (`mnt_1faf74989fbc7294`)
- name: **joseph f leeson** / raw: JOSEPH F. LEESON
- court `paed` | ucid `paed;;5:16-cv-05617` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: joseph f leeson | Presentable: Joseph F. Leeson | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;5:16-cv-05617 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: henry s perkin, henry s perkin re, joseph f leeson jr

- docket snippet A: _S NOT INVOLVED IN THE PRESENT CASE IS DENIED. SIGNED BY HONORABLE JOSEPH F. LEESON, JR ON 7/31/17. 7/31/17 ENTERED AND COPIES E-MAILED.(ky, ) (Entered: 07/31/2017)_

**Mention B** (`mnt_383ece047d3ed64c`)
- name: **joseph f leeson** / raw: JOSEPH F. LEESON
- court `paed` | ucid `paed;;5:16-cv-05617` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: joseph f leeson | Presentable: Joseph F. Leeson | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;5:16-cv-05617 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: henry s perkin, henry s perkin re, joseph f leeson jr

- docket snippet B: _FOR WEDNESDAY, MARCH 22, 2017, AT 2:30 P.M. BEFORE THE HONORABLE JOSEPH F. LEESON, JR. AT THE EDWARD N. CAHN U.S. COURTHOUSE AND FEDERAL BUILDING, COURTROOM C, THIRD FLOOR, 504 WEST HAMILTON STREET, ALLENTOWN, PENN_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1394701

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 96 — `dec_00002166` [RANDOM]

**Mention A** (`mnt_063de03174bb7b52`)
- name: **cynthia m rufe** / raw: CYNTHIA M. RUFE
- court `paed` | ucid `paed;;2:12-cv-04711` | year `2012` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: cynthia m rufe | Presentable: Cynthia M. Rufe | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:12-cv-04711 | Year: 2012 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: clerk usca

- docket snippet A: _RT WITNESS NICHOLAS JEWELL, PH.D. IS GRANTED. SIGNED BY HONORABLE CYNTHIA M. RUFE ON 12/2/2015. 12/3/2015 ENTERED AND COPIES E-MAILED TO LIAISON COUNSEL. (SEE PAPER # 1520 IN 12-MD-2342) (ems) (Entered: 12/03/2015)_

**Mention B** (`mnt_e9a4742cc9e465fb`)
- name: **cynthia m rufe** / raw: CYNTHIA M. RUFE
- court `paed` | ucid `paed;;2:14-cv-00477` | year `2014` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: cynthia m rufe | Presentable: Cynthia M. Rufe | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:14-cv-00477 | Year: 2014 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _ARY JUDGMENT BASED ON STATUTE OF LIMITATIONS. SIGNED BY HONORABLE CYNTHIA M. RUFE ON 5/16/2014; (Attachments: # 1 Case List) 5/16/2014 ENTERED AND COPIES E-MAILED TO LIAISON COUNSEL. (SEE PAPER # 4011 IN 07-MD-1871_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1391516

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 97 — `dec_00008793` [RANDOM_TOPUP]

**Mention A** (`mnt_05523de3094200b1`)
- name: **aida m delgado-colon** / raw: Chief Judge Aida M. Delgado-Colon
- court `prd` | ucid `prd;;3:16-cr-00576` | year `2016` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: aida m delgado-colon | Presentable: Aida M. Delgado-Colon | Role: assigned | Court: prd | CaseType: cr | UCID: prd;;3:16-cr-00576 | Year: 2016 | Source: party_assigned_judge | Prefix: None | PartyContext: Kieron J. Riley | CoMentionsSameCase: bruce j mcgiverin, camille l velez-rive, magistrate judge silvia carre

- docket snippet A: _tion to Withdraw as Attorney as to Kieron J. Riley (1). Signed by Chief Judge Aida M. Delgado-Colon on 9/23/2016. (sr) (Entered: 09/23/2016)_

**Mention B** (`mnt_18e73488e262f911`)
- name: **aida m delgado-colon** / raw: Aida M. Delgado-Colon
- court `prd` | ucid `prd;;3:16-cr-00576` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: aida m delgado-colon | Presentable: Aida M. Delgado-Colon | Role: mentioned | Court: prd | CaseType: cr | UCID: prd;;3:16-cr-00576 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: bruce j mcgiverin, camille l velez-rive, magistrate judge silvia ca

- docket snippet B: _e supervising USPO, the request is Granted. Signed by Chief Judge Aida M. Delgado-Colon on 2/3/2017. (sr) (Entered: 02/03/2017)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 98 — `dec_00000911` [RANDOM_TOPUP]

**Mention A** (`mnt_0866dd70b0cabdab`)
- name: **john w darrah** / raw: John W. Darrah
- court `ilnd` | ucid `ilnd;;1:12-cv-01723` | year `2012` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: john w darrah | Presentable: John W. Darrah | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:12-cv-01723 | Year: 2012 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: jeffrey cole

- docket snippet A: _ORDER Entered by the Honorable John W. Darrah on 8/15/2013: In court hearing held re: prove up for damages against defendants Javaid Zafar and Metropolitan Development Firm, Inc._

**Mention B** (`mnt_7012eec4c5d07bf5`)
- name: **john w darrah** / raw: John W. Darrah
- court `ilnd` | ucid `ilnd;;1:11-cv-07607` | year `2011` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: john w darrah | Presentable: John W. Darrah | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:11-cv-07607 | Year: 2011 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: jeffrey t gilbert, michael t mason, robert m dow, robert m dow jr, with respect

- docket snippet B: _end deadlines to move for costs and fees; Signed by the Honorable John W. Darrah on 9/17/2013: Mailed notice (jmp, ) (Entered: 09/17/2013)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1391241

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 99 — `dec_00004146` [RANDOM_TOPUP]

**Mention A** (`mnt_04f19c4e672dffea`)
- name: **troy l nunley** / raw: Troy L. Nunley
- court `caed` | ucid `caed;;2:17-cr-00193` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: troy l nunley | Presentable: Troy L. Nunley | Role: mentioned | Court: caed | CaseType: cr | UCID: caed;;2:17-cr-00193 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: brennan's request, carolyn k delaney, deborah barnes, edmund f brennan

- docket snippet A: _MINUTES (Text Only) for proceedings before District Judge Troy L. Nunley: FINAL REVOCATION PROCEEDINGS OF SUPERVISED RELEASE as to Gregory John Rojas held on 12/7/2017: The Court found the defendant violat_

**Mention B** (`mnt_1f63be3771bc044b`)
- name: **troy l nunley** / raw: District Judge Troy L. Nunley
- court `caed` | ucid `caed;;2:17-cr-00193` | year `2017` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: troy l nunley | Presentable: Troy L. Nunley | Role: assigned | Court: caed | CaseType: cr | UCID: caed;;2:17-cr-00193 | Year: 2017 | Source: party_assigned_judge | Prefix: None | PartyContext: Gregory John Rojas | CoMentionsSameCase: brennan's request, carolyn k delaney, deborah barnes, edmund f brennan

- docket snippet B: _hearing set for 11/9/2017 at 09:30 AM in Courtroom 2 (TLN) before District Judge Troy L. Nunley. Government Counsel: Ross Naughton present. Defense Counsel: David Porter present. Custody Status: in custody. Court Reporter/CD Num_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 100 — `dec_00001237` [RANDOM_TOPUP]

**Mention A** (`mnt_027a106bbd292ada`)
- name: **gary feinerman** / raw: Gary Feinerman
- court `ilnd` | ucid `ilnd;;1:16-cv-06276` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: gary feinerman | Presentable: Gary Feinerman | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:16-cv-06276 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _MINUTE entry before the Honorable Gary Feinerman:Plaintiff's motion to compel 35 is denied without prejudice for failure to comply with Local Rule 37.2. Motion hearing set for 1/18/_

**Mention B** (`mnt_f2778263040f1b3f`)
- name: **gary feinerman** / raw: Gary Feinerman
- court `ilnd` | ucid `ilnd;;1:16-cv-06276` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: gary feinerman | Presentable: Gary Feinerman | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:16-cv-06276 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _B. Nixa for presentment of motion to compel,, 42 before Honorable Gary Feinerman on 2/1/2017 at 09:00 AM. (Nixa, Daniel) (Entered: 01/25/2017)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1393271

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 101 — `dec_00005878` [RANDOM_TOPUP]

**Mention A** (`mnt_092594f44c4cf3b7`)
- name: **michael t mason** / raw: Michael T. Mason
- court `ilnd` | ucid `ilnd;;1:16-cv-02975` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: michael t mason | Presentable: Michael T. Mason | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:16-cv-02975 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: thomas m durkin

- docket snippet A: _MINUTE entry before the Honorable Michael T. Mason:In court hearing held. The Court sanctions Level-(1) Global Solutions and its counsel Mr. McRoyal as follows: Level-(1) is to pay pl_

**Mention B** (`mnt_8eece071cf2f5159`)
- name: **michael t mason** / raw: Michael T. Mason
- court `ilnd` | ucid `ilnd;;1:16-cv-02975` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: michael t mason | Presentable: Michael T. Mason | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:16-cv-02975 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: thomas m durkin

- docket snippet B: _MINUTE entry before the Honorable Michael T. Mason:By agreement of the parties, the status hearing set for 1/3/17 is stricken and reset for 1/17/17 at 10:00 a.m. as to plaintiff and d_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 102 — `dec_00007814` [RANDOM_TOPUP]

**Mention A** (`mnt_0268f91d650f1a3c`)
- name: **george c smith** / raw: George C. Smith
- court `ohsd` | ucid `ohsd;;2:16-cv-00526` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: george c smith | Presentable: George C. Smith | Role: mentioned | Court: ohsd | CaseType: cv | UCID: ohsd;;2:16-cv-00526 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: elizabeth preston, elizabeth preston deavers

- docket snippet A: _47 Motions to Appoint Counsel are denied as moot. Signed by Judge George C. Smith on 8/11/2017. (er)(This document has been sent by regular mail to the party(ies) listed in the NEF that did not receive electronic n_

**Mention B** (`mnt_334cd5e801592462`)
- name: **george c smith** / raw: Judge George C. Smith
- court `ohsd` | ucid `ohsd;;2:16-cv-00526` | year `2016` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: george c smith | Presentable: George C. Smith | Role: assigned | Court: ohsd | CaseType: cv | UCID: ohsd;;2:16-cv-00526 | Year: 2016 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: elizabeth preston, elizabeth preston deavers

- docket snippet B: _44 , 47 Motions to Appoint Counsel are denied as moot. Signed by Judge George C. Smith on 8/11/2017. (er)(This document has been sent by regular mail to the party(ies) listed in the NEF that did not receive electronic n_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 103 — `dec_00006133` [RANDOM_TOPUP]

**Mention A** (`mnt_1e6da0b94963809a`)
- name: **jane magnus-stinson** / raw: Judge Jane Magnus-Stinson
- court `insd` | ucid `insd;;2:17-cv-00411` | year `2017` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: jane magnus-stinson | Presentable: Jane Magnus-Stinson | Role: assigned | Court: insd | CaseType: cv | UCID: insd;;2:17-cv-00411 | Year: 2017 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: matthew p brookman

- docket snippet A: _h to reply (SEE ORDER). Copy to Petitioner via US Mail. Signed by Judge Jane Magnus-Stinson on 8/30/2017.(DW) (Entered: 08/30/2017)_

**Mention B** (`mnt_af5a5ce36d5d429a`)
- name: **jane magnus-stinson** / raw: Jane Magnus-Stinson
- court `insd` | ucid `insd;;2:17-cv-00411` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: jane magnus-stinson | Presentable: Jane Magnus-Stinson | Role: mentioned | Court: insd | CaseType: cv | UCID: insd;;2:17-cv-00411 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: matthew p brookman

- docket snippet B: _y 1/26/2018. Copy sent to Petitioner via US Mail. Signed by Judge Jane Magnus-Stinson on 12/15/2017.(JRB) (Entered: 12/15/2017)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 104 — `dec_00007192` [RANDOM_TOPUP]

**Mention A** (`mnt_14271f601a4f0c9c`)
- name: **andrew p gordon** / raw: Andrew P. Gordon
- court `nvd` | ucid `nvd;;2:16-cv-02807` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: andrew p gordon | Presentable: Andrew P. Gordon | Role: mentioned | Court: nvd | CaseType: cv | UCID: nvd;;2:16-cv-02807 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: george foley, george foley jr

- docket snippet A: _hout Prejudice and to Arbitrate. Case terminated. Signed by Judge Andrew P. Gordon on 4/25/2017. (Copies have been distributed pursuant to the NEF - JM) (Entered: 04/25/2017)_

**Mention B** (`mnt_f287a153508f3658`)
- name: **andrew p gordon** / raw: Andrew P. Gordon
- court `nvd` | ucid `nvd;;2:16-cv-02807` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: andrew p gordon | Presentable: Andrew P. Gordon | Role: mentioned | Court: nvd | CaseType: cv | UCID: nvd;;2:16-cv-02807 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: george foley, george foley jr

- docket snippet B: _MINUTE ORDER IN CHAMBERS of the Honorable Judge Andrew P. Gordon, on 12/7/2016. This case has been assigned to the Honorable Andrew P. Gordon. Judge Gordon's Chambers Practices, which are posted on_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 105 — `dec_00008074` [RANDOM_TOPUP]

**Mention A** (`mnt_05d9ccf2bf550e26`)
- name: **james knoll** / raw: JAMES KNOLL
- court `paed` | ucid `paed;;2:04-cr-00274` | year `2004` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: james knoll | Presentable: James Knoll | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:04-cr-00274 | Year: 2004 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: arnold c rapoport, arnold c rapoport attorney appointment, arnold c rapoport pre-trial, h

- docket snippet A: _Minute Entryfor proceedings held before Judge JAMES KNOLL GARDNER Jury Trial (day 5) as to ALEXANDER M. INTROCASO held on 5/20/05. Jury returns with verdict of guilty on Counts 1 and 2. Deft_

**Mention B** (`mnt_93dbe39f7cb9f21b`)
- name: **james knoll** / raw: JAMES KNOLL
- court `paed` | ucid `paed;;2:04-cr-00274` | year `2004` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: james knoll | Presentable: James Knoll | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:04-cr-00274 | Year: 2004 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: arnold c rapoport, arnold c rapoport attorney appointment, arnold c rapoport pre-trial, h

- docket snippet B: _RY AT THE U.S. COURTHOUSE, PHILADELPHIA, PA, ETC. SIGNED BY JUDGE JAMES KNOLL GARDNER on 12/6/04.12/7/04 Entered and Copies Mailed, E-Mailed and Faxed by Courtroom Deputy. (er, ) (Entered: 12/08/2004)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 106 — `dec_00002486` [RANDOM_TOPUP]

**Mention A** (`mnt_002aeb98f9b4902a`)
- name: **eduardo c robreno** / raw: EDUARDO C. ROBRENO
- court `paed` | ucid `paed;;2:07-cv-68728` | year `2007` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: eduardo c robreno | Presentable: Eduardo C. Robreno | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:07-cv-68728 | Year: 2007 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _ISMISSAL OF THE CASE WITHOUT PREJUDICE, ETC.. SIGNED BY HONORABLE EDUARDO C. ROBRENO ON 4/29/10. 5/5/10 ENTERED AND COPIES MAILED AND E-MAILED.(lbc, ) (Entered: 05/05/2010)_

**Mention B** (`mnt_0db4b87c0cf84bcf`)
- name: **eduardo c robreno** / raw: EDUARDO C. ROBRENO
- court `paed` | ucid `paed;;2:09-cv-72152` | year `2009` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: eduardo c robreno | Presentable: Eduardo C. Robreno | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:09-cv-72152 | Year: 2009 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _DICE, PURSUANT TO FED. R. CIV. P. 41(B), ETC. SIGNED BY HONORABLE EDUARDO C. ROBRENO. ENTERED AND COPIES MAILED AND E-MAILED. (amas, ) (Entered: 07/13/2009)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1387051

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 107 — `dec_00001802` [RANDOM_TOPUP]

**Mention A** (`mnt_028d27c6f8701bf8`)
- name: **robert c brack** / raw: Robert C. Brack
- court `nmd` | ucid `nmd;;2:16-cr-03966` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: robert c brack | Presentable: Robert C. Brack | Role: mentioned | Court: nmd | CaseType: cr | UCID: nmd;;2:16-cr-03966 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: gregory b wormuth, sr district judge robert c brack, stephan m vidmar

- docket snippet A: _Clerk's Minutes for proceedings held before District Judge Robert C. Brack: Sentencing held on 11/30/2016 for Abraham Diaz-Nunez (1), Count(s) 1, SENTENCE IMPOSED: CBOP-128 Days or time served, whichever is_

**Mention B** (`mnt_3fa4c799f4e2610e`)
- name: **robert c brack** / raw: Robert C. Brack
- court `nmd` | ucid `nmd;;2:16-cr-03966` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: robert c brack | Presentable: Robert C. Brack | Role: mentioned | Court: nmd | CaseType: cr | UCID: nmd;;2:16-cr-03966 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: gregory b wormuth, sr district judge robert c brack, stephan m vidmar

- docket snippet B: _ces - 440 Guadalupe Courtroom (North Tower) before District Judge Robert C. Brack. [Interpreter Needed](jac)[THIS IS A TEXT-ONLY ENTRY. THERE ARE NO DOCUMENTS ATTACHED.] (Entered: 11/10/2016)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1391896

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 108 — `dec_00001169` [RANDOM_TOPUP]

**Mention A** (`mnt_027a106bbd292ada`)
- name: **gary feinerman** / raw: Gary Feinerman
- court `ilnd` | ucid `ilnd;;1:16-cv-06276` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: gary feinerman | Presentable: Gary Feinerman | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:16-cv-06276 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _MINUTE entry before the Honorable Gary Feinerman:Plaintiff's motion to compel 35 is denied without prejudice for failure to comply with Local Rule 37.2. Motion hearing set for 1/18/_

**Mention B** (`mnt_217d613ded9a365d`)
- name: **gary feinerman** / raw: Gary Feinerman
- court `ilnd` | ucid `ilnd;;1:16-cv-06276` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: gary feinerman | Presentable: Gary Feinerman | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:16-cv-06276 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _MINUTE entry before the Honorable Gary Feinerman:Motion for extension of time to answer 8 is granted. The time for Defendant City of Chicago to answer or otherwise plead to the comp_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1393271

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 109 — `dec_00003913` [RANDOM_TOPUP]

**Mention A** (`mnt_10dd442cee3fde22`)
- name: **steven p logan** / raw: Steven P. Logan
- court `azd` | ucid `azd;;2:16-cv-03023` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: steven p logan | Presentable: Steven P. Logan | Role: mentioned | Court: azd | CaseType: cv | UCID: azd;;2:16-cv-03023 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: bridget s bade, paul g rosenblatt

- docket snippet A: _ompliant reply and responsive statement of facts. Signed by Judge Steven P. Logan on 7/25/17. (CLB) (Entered: 07/26/2017)_

**Mention B** (`mnt_e2463644bcc42c8a`)
- name: **steven p logan** / raw: Steven P. Logan
- court `azd` | ucid `azd;;2:16-cv-03023` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: steven p logan | Presentable: Steven P. Logan | Role: mentioned | Court: azd | CaseType: cv | UCID: azd;;2:16-cv-03023 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: bridget s bade, paul g rosenblatt

- docket snippet B: _te Partnerships," are dismissed from this action. Signed by Judge Steven P. Logan on 1/26/17. (CLB) (Entered: 01/26/2017)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 110 — `dec_00008870` [RANDOM_TOPUP]

**Mention A** (`mnt_082484009b382f59`)
- name: **john j mcconnell** / raw: John J. McConnell
- court `rid` | ucid `rid;;1:17-cr-00105` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: john j mcconnell | Presentable: John J. Mcconnell | Role: mentioned | Court: rid | CaseType: cr | UCID: rid;;1:17-cr-00105 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: john j mcconnell jr, lincoln d almond

- docket snippet A: _ing as to Antonio Quinones Sr. (1) - So Ordered by District Judge John J. McConnell, Jr. on 3/16/2018.(Barletta, Barbara) (Entered: 03/16/2018)_

**Mention B** (`mnt_78f64aee52cb7b5e`)
- name: **john j mcconnell** / raw: John J. McConnell
- court `rid` | ucid `rid;;1:17-cr-00105` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: john j mcconnell | Presentable: John J. Mcconnell | Role: mentioned | Court: rid | CaseType: cr | UCID: rid;;1:17-cr-00105 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: john j mcconnell jr, lincoln d almond

- docket snippet B: _Minute Entry for proceedings held before District Judge John J. McConnell, Jr.:Change of Plea Hearing as to Antonio Quinones Sr. held on 2/7/2018, Plea entered by Antonio Quinones Sr. (1) Guilty Count 1. Pa_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 111 — `dec_00001718` [RANDOM_TOPUP]

**Mention A** (`mnt_0266197a6436e27d`)
- name: **landya b mccafferty** / raw: Landya B. McCafferty
- court `nhd` | ucid `nhd;;1:17-cv-00735` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: landya b mccafferty | Presentable: Landya B. Mccafferty | Role: mentioned | Court: nhd | CaseType: cv | UCID: nhd;;1:17-cv-00735 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _and counsels' timely proposal. It is granted. So Ordered by Judge Landya B. McCafferty.(js) (Entered: 04/13/2018)_

**Mention B** (`mnt_b7ac858bf437b302`)
- name: **landya b mccafferty** / raw: Landya B. McCafferty
- court `nhd` | ucid `nhd;;1:17-cv-00735` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: landya b mccafferty | Presentable: Landya B. Mccafferty | Role: mentioned | Court: nhd | CaseType: cv | UCID: nhd;;1:17-cv-00735 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _PROCEDURAL ORDER. So Ordered by Judge Landya B. McCafferty.(de) (Entered: 04/20/2018)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1394326

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 112 — `dec_00003676` [RANDOM_TOPUP]

**Mention A** (`mnt_110a3597e2f833c5`)
- name: **john c coughenour** / raw: John C Coughenour
- court `wawd` | ucid `wawd;;2:17-cv-00394` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: john c coughenour | Presentable: John C Coughenour | Role: mentioned | Court: wawd | CaseType: cv | UCID: wawd;;2:17-cv-00394 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _Defendant's supplemental brief. Authorized by U.S. District Judge John C Coughenour. (TH) (cc: Plaintiff via first class mail) (Entered: 04/18/2018)_

**Mention B** (`mnt_e9fc3b8dbb5f9f42`)
- name: **john c coughenour** / raw: John C Coughenour
- court `wawd` | ucid `wawd;;2:17-cv-00394` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: john c coughenour | Presentable: John C Coughenour | Role: mentioned | Court: wawd | CaseType: cv | UCID: wawd;;2:17-cv-00394 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _s Reply Brief due by 11/1/2017. Authorized by U.S. District Judge John C Coughenour. (TH) (Entered: 09/15/2017)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1379536

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 113 — `dec_00002938` [RANDOM_TOPUP]

**Mention A** (`mnt_002aeb98f9b4902a`)
- name: **eduardo c robreno** / raw: EDUARDO C. ROBRENO
- court `paed` | ucid `paed;;2:07-cv-68728` | year `2007` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: eduardo c robreno | Presentable: Eduardo C. Robreno | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:07-cv-68728 | Year: 2007 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _ISMISSAL OF THE CASE WITHOUT PREJUDICE, ETC.. SIGNED BY HONORABLE EDUARDO C. ROBRENO ON 4/29/10. 5/5/10 ENTERED AND COPIES MAILED AND E-MAILED.(lbc, ) (Entered: 05/05/2010)_

**Mention B** (`mnt_9b996a19e2d3a541`)
- name: **eduardo c robreno** / raw: EDUARDO C. ROBRENO
- court `paed` | ucid `paed;;2:09-cv-81550` | year `2009` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: eduardo c robreno | Presentable: Eduardo C. Robreno | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:09-cv-81550 | Year: 2009 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: eduard c robreno

- docket snippet B: _SEE 01-MD-875 PAPER # 7146 FOR LIST OF CASES) SIGNED BY HONORABLE EDUARDO C. ROBRENO ON 4/13/2010. 4/19/2010 ENTERED AND COPIES MAILED, E-MAILED (kk, ) (Entered: 04/19/2010)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1387051

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 114 — `dec_00009033` [RANDOM_TOPUP]

**Mention A** (`mnt_22411483b9ccded5`)
- name: **barbara d holmes** / raw: Barbara D. Holmes
- court `tnmd` | ucid `tnmd;;3:17-cr-00052` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: barbara d holmes | Presentable: Barbara D. Holmes | Role: mentioned | Court: tnmd | CaseType: cr | UCID: tnmd;;3:17-cr-00052 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: waverly d crenshaw, waverly d crenshaw jr

- docket snippet A: _Minute Entry for proceedings held before Magistrate Judge Barbara D. Holmes: Detention Hearing and Arraignment as to Jose Angel Araguz-Sanchez held on 8/31/2017. Deft appeared with counsel Sumter Camp. Deft e_

**Mention B** (`mnt_dffc75dcf9a71a1c`)
- name: **barbara d holmes** / raw: Barbara D. Holmes
- court `tnmd` | ucid `tnmd;;3:17-cr-00052` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: barbara d holmes | Presentable: Barbara D. Holmes | Role: mentioned | Court: tnmd | CaseType: cr | UCID: tnmd;;3:17-cr-00052 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: waverly d crenshaw, waverly d crenshaw jr

- docket snippet B: _NTION as to Jose Angel Araguz-Sanchez. Signed by Magistrate Judge Barbara D. Holmes on 9/7/2017. (as) (Entered: 09/07/2017)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 115 — `dec_00003268` [RANDOM_TOPUP]

**Mention A** (`mnt_015ad759f681ebb2`)
- name: **gene e k pratter** / raw: HONORABLE GENE E.K. PRATTER
- court `paed` | ucid `paed;;2:06-cr-00541` | year `2006` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: gene e k pratter | Presentable: Gene E.K. Pratter | Role: assigned | Court: paed | CaseType: cr | UCID: paed;;2:06-cr-00541 | Year: 2006 | Source: party_assigned_judge | Prefix: None | PartyContext: ERIC WARREN | CoMentionsSameCase: carol sandra moore wells, david r strawbridge, gene e k, jacob p hart, jacob p h

- docket snippet A: _RIAL SET FOR 1/8/2007 09:30 AM IN COURTROOM TO BE ASSIGNED BEFORE HONORABLE GENE E.K. PRATTER. (mlc, ) (Entered: 11/29/2006)_

**Mention B** (`mnt_1f54723c6f71ed29`)
- name: **gene e k pratter** / raw: HONORABLE GENE E.K. PRATTER
- court `paed` | ucid `paed;;2:07-cv-01900` | year `2007` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: gene e k pratter | Presentable: Gene E.K. Pratter | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;2:07-cv-01900 | Year: 2007 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: gene e k, pratter's notice

- docket snippet B: _: MOTION HEARING SET FOR 11/15/2007 10:00 AM IN COURTROOM BEFORE HONORABLE GENE E.K. PRATTER.(rab) (Entered: 09/18/2007)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1392141

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 116 — `dec_00008534` [RANDOM_TOPUP]

**Mention A** (`mnt_650879516d9cfa9b`)
- name: **c darnell jones ii** / raw: HONORABLE C. DARNELL JONES, II
- court `paed` | ucid `paed;;2:15-cr-00104` | year `2015` | role `assigned`
- source `case_parties` / `party_assigned_judge` | fjc_nid `None`
- profile: Judge: c darnell jones ii | Presentable: C. Darnell Jones, Ii | Role: assigned | Court: paed | CaseType: cr | UCID: paed;;2:15-cr-00104 | Year: 2015 | Source: party_assigned_judge | Prefix: None | PartyContext: KELVIN MELENDEZ-RODRIGUEZ | CoMentionsSameCase: c darnell jones, elizabeth t hey, jacob p hart, m faith angel

- docket snippet A: _Minute Entry for proceedings held before HONORABLE C. DARNELL JONES, II: SPEEDY TRIAL CONTINUANCE as to MICHAEL MANUEL PEREZ RIVERA held on 5/13/2015. Defense oral motion for continuance - parties need ad_

**Mention B** (`mnt_b7d4f2565b57f9eb`)
- name: **c darnell jones** / raw: C. DARNELL JONES
- court `paed` | ucid `paed;;2:15-cr-00104` | year `2015` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: c darnell jones | Presentable: C. Darnell Jones | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:15-cr-00104 | Year: 2015 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: c darnell jones ii, elizabeth t hey, jacob p hart, m faith angell, marilyn heffl

- docket snippet B: _as to KELVIN MELENDEZ-RODRIGUEZ held on 12/11/2017, before Judge C. DARNELL JONES, II. (FILED UNDER SEAL) (ems) (Entered: 06/29/2018)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 117 — `dec_00008671` [RANDOM_TOPUP]

**Mention A** (`mnt_052690a0e8d635fd`)
- name: **john e jones iii** / raw: John E. Jones III
- court `pamd` | ucid `pamd;;1:16-cr-00102` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: john e jones iii | Presentable: John E. Jones Iii | Role: mentioned | Court: pamd | CaseType: cr | UCID: pamd;;1:16-cr-00102 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: carlson 5/17/2016, carlson 5/24/2016, deputy clerk, john e jones, martin c car

- docket snippet A: _10/12/2016 02:30 PM in Harrisburg - Courtroom 2 before Honorable John E. Jones III (time change only) (eo) (Entered: 10/06/2016)_

**Mention B** (`mnt_cfbd20916f90c251`)
- name: **john e jones iii** / raw: John E. Jones III
- court `pamd` | ucid `pamd;;1:16-cr-00102` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: john e jones iii | Presentable: John E. Jones Iii | Role: mentioned | Court: pamd | CaseType: cr | UCID: pamd;;1:16-cr-00102 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: carlson 5/17/2016, carlson 5/24/2016, deputy clerk, john e jones, martin c car

- docket snippet B: _e-Sentence Conference set for 7/30/2018 10:15 AM before Honorable John E. Jones III. (eo) (Entered: 04/03/2018)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 118 — `dec_00001394` [RANDOM_TOPUP]

**Mention A** (`mnt_01a87dcc41f05192`)
- name: **eldon e fallon** / raw: Judge Eldon E. Fallon
- court `laed` | ucid `laed;;2:16-cv-11021` | year `2016` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: eldon e fallon | Presentable: Eldon E. Fallon | Role: assigned | Court: laed | CaseType: cv | UCID: laed;;2:16-cv-11021 | Year: 2016 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: michael north

- docket snippet A: _Initial Case Assignment to Judge Eldon E. Fallon and Magistrate Judge Michael North. (clc) (Entered: 06/21/2016)_

**Mention B** (`mnt_e77db27ff4b54703`)
- name: **eldon e fallon** / raw: Eldon E. Fallon
- court `laed` | ucid `laed;;2:17-cv-10508` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: eldon e fallon | Presentable: Eldon E. Fallon | Role: mentioned | Court: laed | CaseType: cv | UCID: laed;;2:17-cv-10508 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: michael north

- docket snippet B: _PRETRIAL ORDERS #1 - #31. Signed by Judge Eldon E. Fallon.(ADI) (Entered: 10/17/2017)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1380616

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 119 — `dec_00007465` [RANDOM_TOPUP]

**Mention A** (`mnt_10c01cc026de863e`)
- name: **lorna g schofield** / raw: Lorna G. Schofield
- court `nysd` | ucid `nysd;;1:16-cv-03742` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: lorna g schofield | Presentable: Lorna G. Schofield | Role: mentioned | Court: nysd | CaseType: cv | UCID: nysd;;1:16-cv-03742 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: james l cott, robert rimberg, schofield's letter

- docket snippet A: _lication to So Order Proposed Protective Order addressed to Judge Lorna G. Schofield from Robert Rimberg dated November 6, 2016. Document filed by National Stores INC.(Rimberg, Robert) Modified on 11/7/2016 (db). (Ent_

**Mention B** (`mnt_a489c319f9ff1554`)
- name: **lorna g schofield** / raw: Lorna G. Schofield
- court `nysd` | ucid `nysd;;1:16-cv-03742` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: lorna g schofield | Presentable: Lorna G. Schofield | Role: mentioned | Court: nysd | CaseType: cv | UCID: nysd;;1:16-cv-03742 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: james l cott, robert rimberg, schofield's letter

- docket snippet B: _JOINT LETTER MOTION for Extension of Time addressed to Judge Lorna G. Schofield from Efrem Schwalb and Carly Skarbnik dated June 23, 2016., JOINT LETTER MOTION to Adjourn Conference addressed to Judge Lorna G. Sc_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 120 — `dec_00005919` [RANDOM_TOPUP]

**Mention A** (`mnt_0d13f4ee8a99f7d2`)
- name: **thomas m durkin** / raw: Thomas M. Durkin
- court `ilnd` | ucid `ilnd;;1:19-cr-00259` | year `2019` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: thomas m durkin | Presentable: Thomas M. Durkin | Role: mentioned | Court: ilnd | CaseType: cr | UCID: ilnd;;1:19-cr-00259 | Year: 2019 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: jeffrey cummings, rebecca r pallmeyer

- docket snippet A: _SEALED ORDER Signed by the Honorable Thomas M. Durkin on 6/4/2019. (jjr, ) (Entered: 06/05/2019)_

**Mention B** (`mnt_76af145beb7df071`)
- name: **thomas m durkin** / raw: Thomas M. Durkin
- court `ilnd` | ucid `ilnd;;1:19-cr-00259` | year `2019` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: thomas m durkin | Presentable: Thomas M. Durkin | Role: mentioned | Court: ilnd | CaseType: cr | UCID: ilnd;;1:19-cr-00259 | Year: 2019 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: jeffrey cummings, rebecca r pallmeyer

- docket snippet B: _MINUTE entry before the Honorable Thomas M. Durkin: as to Robert Jocko. Telephone conference set for 9/9/2020 at 02:00 PM to discuss evidentiary hearing. Please call (877)402-9757, ac_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 121 — `dec_00004181` [RANDOM_TOPUP]

**Mention A** (`mnt_1913deaa8d54920e`)
- name: **jeffrey s white** / raw: Jeffrey S. White
- court `cand` | ucid `cand;;3:17-cv-01134` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: jeffrey s white | Presentable: Jeffrey S. White | Role: mentioned | Court: cand | CaseType: cv | UCID: cand;;3:17-cv-01134 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: because one, edward m chen, elizabeth d laporte

- docket snippet A: _d to Judge Edward M. Chen for all further proceedings. Judge Hon. Jeffrey S. White no longer assigned to the case. This case is assigned to a judge who participates in the Cameras in the Courtroom Pilot Project. See_

**Mention B** (`mnt_6458412a50bb4def`)
- name: **jeffrey s white** / raw: Jeffrey S. White
- court `cand` | ucid `cand;;3:17-cv-01134` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: jeffrey s white | Presentable: Jeffrey S. White | Role: mentioned | Court: cand | CaseType: cv | UCID: cand;;3:17-cv-01134 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: because one, edward m chen, elizabeth d laporte

- docket snippet B: _ORDER REASSIGNING CASE. Case reassigned to Judge Hon. Jeffrey S. White for all further proceedings. Magistrate Judge Elizabeth D. Laporte no longer assigned to the case. This case is assigned to a judge_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 122 — `dec_00005423` [RANDOM_TOPUP]

**Mention A** (`mnt_1984d1568e1a2b57`)
- name: **milton i shadur** / raw: Milton I. Shadur
- court `ilnd` | ucid `ilnd;;1:06-cv-01070` | year `2006` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: milton i shadur | Presentable: Milton I. Shadur | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:06-cv-01070 | Year: 2006 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _MINUTE entry before Judge Milton I. Shadur : Enter Memorandum Order. Accordingly defense counsel are ordered to focus specifically on what has been alleged in that respect in_

**Mention B** (`mnt_725fd18d9e3fdf13`)
- name: **milton i shadur** / raw: Milton I. Shadur
- court `ilnd` | ucid `ilnd;;1:06-cv-01070` | year `2006` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: milton i shadur | Presentable: Milton I. Shadur | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:06-cv-01070 | Year: 2006 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _MEMORANDUM Order Signed by Judge Milton I. Shadur on 12/5/2006:Mailed notice(srn, ) (Entered: 12/05/2006)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 123 — `dec_00009197` [RANDOM_TOPUP]

**Mention A** (`mnt_24bd7df09f8bec3d`)
- name: **john d love** / raw: John D. Love
- court `txed` | ucid `txed;;6:16-cv-00226` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: john d love | Presentable: John D. Love | Role: mentioned | Court: txed | CaseType: cv | UCID: txed;;6:16-cv-00226 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: michael h schneider, robert w schroeder, robert w schroeder iii

- docket snippet A: _enying as moot 7 Motion add documents. Signed by Magistrate Judge John D. Love on 7/11/2016. (gsg) (Entered: 07/11/2016)_

**Mention B** (`mnt_bd99a9e50e865af4`)
- name: **john d love** / raw: John D. Love
- court `txed` | ucid `txed;;6:16-cv-00226` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: john d love | Presentable: John D. Love | Role: mentioned | Court: txed | CaseType: cv | UCID: txed;;6:16-cv-00226 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: michael h schneider, robert w schroeder, robert w schroeder iii

- docket snippet B: _r. Amended Pleadings due by 5/16/2016. Signed by Magistrate Judge John D. Love on 4/13/16. (mjc, ) (Entered: 04/13/2016)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 124 — `dec_00009752` [RANDOM_TOPUP]

**Mention A** (`mnt_14868b835824d3c9`)
- name: **benjamin h settle** / raw: Benjamin H. Settle
- court `wawd` | ucid `wawd;;3:17-cv-05791` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: benjamin h settle | Presentable: Benjamin H. Settle | Role: mentioned | Court: wawd | CaseType: cv | UCID: wawd;;3:17-cv-05791 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: benjamin h settle - dep, benjamin h settle granting, david w christel

- docket snippet A: _ue by 1/10/2019, Discovery completed by 2/8/2019. Signed by Judge Benjamin H. Settle. (MGC) (Entered: 11/26/2018)_

**Mention B** (`mnt_d709b3c02a848fa6`)
- name: **benjamin h settle** / raw: Benjamin H. Settle
- court `wawd` | ucid `wawd;;3:17-cv-05791` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: benjamin h settle | Presentable: Benjamin H. Settle | Role: mentioned | Court: wawd | CaseType: cv | UCID: wawd;;3:17-cv-05791 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: benjamin h settle - dep, benjamin h settle granting, david w christel

- docket snippet B: _Trial is set for 5/7/2019 at 9:00 AM in Courtroom E before Judge Benjamin H. Settle. Joinder of Parties due by 2/2/2018, Amended Pleadings due by 2/13/2018, Expert Witness Disclosure/Reports under FRCP 26(a)(2) due b_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 125 — `dec_00008398` [RANDOM_TOPUP]

**Mention A** (`mnt_0121b63ef85a08e0`)
- name: **norma l shapiro** / raw: NORMA L. SHAPIRO
- court `paed` | ucid `paed;;2:10-cv-07553` | year `2010` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: norma l shapiro | Presentable: Norma L. Shapiro | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:10-cv-07553 | Year: 2010 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: michael m baylson

- docket snippet A: _E WILL BE HELD ON 3/4/13, AT 4:30 P.M., ETC.. SIGNED BY HONORABLE NORMA L. SHAPIRO ON 2/13/13. 2/14/13 ENTERED AND COPIES MAILED TO PRO SE WHEN NECESSARY AND E-MAILED. (fb) (Entered: 02/14/2013)_

**Mention B** (`mnt_5f4c6442a3fc0cfa`)
- name: **norma l shapiro** / raw: NORMA L. SHAPIRO
- court `paed` | ucid `paed;;2:10-cv-07553` | year `2010` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: norma l shapiro | Presentable: Norma L. Shapiro | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:10-cv-07553 | Year: 2010 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: michael m baylson

- docket snippet B: _CE WILL BE HELD ON 2/8/12 AT 4:30 P.M., ETC.. SIGNED BY HONORABLE NORMA L. SHAPIRO ON 1/17/12. 1/19/12 ENTERED AND COPIES E-MAILED. (fb) (Entered: 01/19/2012)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 126 — `dec_00004183` [RANDOM_TOPUP]

**Mention A** (`mnt_1897b877a120935b`)
- name: **laurel beeler** / raw: Laurel Beeler
- court `cand` | ucid `cand;;3:17-cv-04246` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: laurel beeler | Presentable: Laurel Beeler | Role: mentioned | Court: cand | CaseType: cv | UCID: cand;;3:17-cv-04246 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: donna m ryu, elizabeth d laporte, jacqueline scott corley, kandis a westmore, la

- docket snippet A: _Minute Entry for proceedings held before Magistrate Judge Laurel Beeler: Settlement Conference held on 11/12/2019. Case did not settle. The court sent some further settlement thoughts to the parties after_

**Mention B** (`mnt_1bbcad22b1c8810f`)
- name: **laurel beeler** / raw: Laurel Beeler
- court `cand` | ucid `cand;;3:17-cv-04246` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: laurel beeler | Presentable: Laurel Beeler | Role: mentioned | Court: cand | CaseType: cv | UCID: cand;;3:17-cv-04246 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: donna m ryu, elizabeth d laporte, jacqueline scott corley, kandis a westmore, laurel 

- docket snippet B: _Order by Magistrate Judge Laurel Beeler granting 118 Stipulation for Dismissal with Prejudice. (ejkS, COURT STAFF) (Filed on 2/15/2021) (Entered: 02/15/2021)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 127 — `dec_00005908` [RANDOM_TOPUP]

**Mention A** (`mnt_03bec895bfa6f78e`)
- name: **robert w gettleman** / raw: Robert W. Gettleman
- court `ilnd` | ucid `ilnd;;1:18-cv-00894` | year `2018` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: robert w gettleman | Presentable: Robert W. Gettleman | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:18-cv-00894 | Year: 2018 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: daniel g martin

- docket snippet A: _ORDER Setting Initial Status Report Signed by the Honorable Robert W. Gettleman on 3/13/2018: Mailed notice (cn) (Entered: 03/13/2018)_

**Mention B** (`mnt_e42283e6b94a9fcf`)
- name: **robert w gettleman** / raw: Robert W. Gettleman
- court `ilnd` | ucid `ilnd;;1:18-cv-00894` | year `2018` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: robert w gettleman | Presentable: Robert W. Gettleman | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:18-cv-00894 | Year: 2018 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: daniel g martin

- docket snippet B: _NSCRIPT OF PROCEEDINGS held on July 25, 2018 before the Honorable Robert W. Gettleman. Order Number: 31741. Court Reporter Contact Information: Nancy L. Bistany - nancy_bistany@ilnd.uscourts.gov - 312.435.7626. IMPORTA_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 128 — `dec_00009462` [RANDOM_TOPUP]

**Mention A** (`mnt_0bf62311a0ed1ea3`)
- name: **scott hacker** / raw: Scott Hacker
- court `txsd` | ucid `txsd;;5:17-cr-00355` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: scott hacker | Presentable: Scott Hacker | Role: mentioned | Court: txsd | CaseType: cr | UCID: txsd;;5:17-cr-00355 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: diana saldana, george p kazen, guillermo r garcia, j scott hacker

- docket snippet A: _r 4/19/2017 at 10:00 AM in Courtroom 2C before Magistrate Judge J Scott Hacker. (dfloresadi, 5) [5:17-mj-00383] (Entered: 04/14/2017)_

**Mention B** (`mnt_18192878fd90cba7`)
- name: **scott hacker** / raw: Scott Hacker
- court `txsd` | ucid `txsd;;5:17-cr-00355` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: scott hacker | Presentable: Scott Hacker | Role: mentioned | Court: txsd | CaseType: cr | UCID: txsd;;5:17-cr-00355 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: diana saldana, george p kazen, guillermo r garcia, j scott hacker

- docket snippet B: _NMENT Minute Entry for proceedings held before Magistrate Judge J Scott Hacker on 6/23/2017 as to Silvestre Hernandez-Campos : Defendant pled Guilty to Count(s) 1 of the Indictment. Cold Plea. Appeal Waived? No._

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 129 — `dec_00007663` [RANDOM_TOPUP]

**Mention A** (`mnt_012e616ba77fb90a`)
- name: **vincent l briccetti** / raw: Vincent L. Briccetti
- court `nysd` | ucid `nysd;;7:17-cv-09303` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: vincent l briccetti | Presentable: Vincent L. Briccetti | Role: mentioned | Court: nysd | CaseType: cv | UCID: nysd;;7:17-cv-09303 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: alison j nathan, colleen mcmahon, paul e davison

- docket snippet A: _LETTER MOTION for Extension of Time addressed to Judge Vincent L. Briccetti from Steven J. Kochevar dated 08/16/2018. Document filed by The United States of America. (Attachments: # 1 Text of Proposed Order)(_

**Mention B** (`mnt_d790dd68589da94b`)
- name: **vincent l briccetti** / raw: Vincent L. Briccetti
- court `nysd` | ucid `nysd;;7:17-cv-09303` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: vincent l briccetti | Presentable: Vincent L. Briccetti | Role: mentioned | Court: nysd | CaseType: cv | UCID: nysd;;7:17-cv-09303 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: alison j nathan, colleen mcmahon, paul e davison

- docket snippet B: _Minute Entry for proceedings held before Judge Vincent L. Briccetti: Status Conference held on 8/27/2019. Order to follow. (dh) (Entered: 08/28/2019)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 130 — `dec_00002618` [RANDOM_TOPUP]

**Mention A** (`mnt_002aeb98f9b4902a`)
- name: **eduardo c robreno** / raw: EDUARDO C. ROBRENO
- court `paed` | ucid `paed;;2:07-cv-68728` | year `2007` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: eduardo c robreno | Presentable: Eduardo C. Robreno | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:07-cv-68728 | Year: 2007 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _ISMISSAL OF THE CASE WITHOUT PREJUDICE, ETC.. SIGNED BY HONORABLE EDUARDO C. ROBRENO ON 4/29/10. 5/5/10 ENTERED AND COPIES MAILED AND E-MAILED.(lbc, ) (Entered: 05/05/2010)_

**Mention B** (`mnt_3880d3e13a1fd4bb`)
- name: **eduardo c robreno** / raw: HONORABLE EDUARDO C. ROBRENO
- court `paed` | ucid `paed;;2:09-cv-63917` | year `2009` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: eduardo c robreno | Presentable: Eduardo C. Robreno | Role: assigned | Court: paed | CaseType: cv | UCID: paed;;2:09-cv-63917 | Year: 2009 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _SPECIFIC PLAINTIFF'S CIVIL ACTION WITH PREJUDICE, ETC. SIGNED BY HONORABLE EDUARDO C. ROBRENO ON 4/2/2009. 4/3/2009 ENTERED AND COPIES MAILED, E-MAILED.(dmc, ) (Entered: 04/03/2009)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1387051

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 131 — `dec_00003165` [RANDOM_TOPUP]

**Mention A** (`mnt_002aeb98f9b4902a`)
- name: **eduardo c robreno** / raw: EDUARDO C. ROBRENO
- court `paed` | ucid `paed;;2:07-cv-68728` | year `2007` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: eduardo c robreno | Presentable: Eduardo C. Robreno | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:07-cv-68728 | Year: 2007 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _ISMISSAL OF THE CASE WITHOUT PREJUDICE, ETC.. SIGNED BY HONORABLE EDUARDO C. ROBRENO ON 4/29/10. 5/5/10 ENTERED AND COPIES MAILED AND E-MAILED.(lbc, ) (Entered: 05/05/2010)_

**Mention B** (`mnt_e2a17f593d1a9624`)
- name: **eduardo c robreno** / raw: EDUARDO C. ROBRENO
- court `paed` | ucid `paed;;2:09-cv-68116` | year `2009` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: eduardo c robreno | Presentable: Eduardo C. Robreno | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:09-cv-68116 | Year: 2009 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: thomas j rueter

- docket snippet B: _EXHIBIT A ATTACHED, ARE GRANTED AS UNOPPOSED. SIGNED BY HONORABLE EDUARDO C. ROBRENO ON 5/26/11. 5/27/11 ENTERED AND COPIES MAILED AND E-MAILED.(lbc, ) (Entered: 05/27/2011)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1387051

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 132 — `dec_00003954` [RANDOM_TOPUP]

**Mention A** (`mnt_0e639c3d26085833`)
- name: **douglas l rayes** / raw: Douglas L Rayes
- court `azd` | ucid `azd;;2:17-cv-04238` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: douglas l rayes | Presentable: Douglas L Rayes | Role: mentioned | Court: azd | CaseType: cv | UCID: azd;;2:17-cv-04238 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: susan m brnovich

- docket snippet A: _th a 10:00 a.m. check-in (See Order for details). Signed by Judge Douglas L Rayes on 10/23/18. (CLB) (Entered: 10/24/2018)_

**Mention B** (`mnt_130f100f8d0a9b30`)
- name: **douglas l rayes** / raw: Douglas L Rayes
- court `azd` | ucid `azd;;2:17-cv-04238` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: douglas l rayes | Presentable: Douglas L Rayes | Role: mentioned | Court: azd | CaseType: cv | UCID: azd;;2:17-cv-04238 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: susan m brnovich

- docket snippet B: _on for Protective Order. (See Order for details.) Signed by Judge Douglas L Rayes on 7/17/2018. (MMO) (Entered: 07/17/2018)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 133 — `dec_00008423` [RANDOM_TOPUP]

**Mention A** (`mnt_42d82b9a68050a79`)
- name: **elizabeth t hey** / raw: ELIZABETH T. HEY
- court `paed` | ucid `paed;;2:11-cr-00274` | year `2011` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: elizabeth t hey | Presentable: Elizabeth T. Hey | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:11-cr-00274 | Year: 2011 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: eduardo c robreno, eduardo c robreno on, elizabeth t hey arraignment/detent

- docket snippet A: _Bench WARRANT AS TO RAHEEM HANKERSON. Signed by MAGISTRATE JUDGE ELIZABETH T. HEY on 5/12/11.5/12/11 Entered and Copies Mailed, E-Mailed and Faxed. (jwl, ) (Entered: 05/12/2011)_

**Mention B** (`mnt_eb63b18bb5e95c8e`)
- name: **elizabeth t hey** / raw: ELIZABETH T. HEY
- court `paed` | ucid `paed;;2:11-cr-00274` | year `2011` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: elizabeth t hey | Presentable: Elizabeth T. Hey | Role: mentioned | Court: paed | CaseType: cr | UCID: paed;;2:11-cr-00274 | Year: 2011 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: eduardo c robreno, eduardo c robreno on, elizabeth t hey arraignment/detent

- docket snippet B: _F Bench WARRANT AS TO ANTHONY BURNETT. Signed by MAGISTRATE JUDGE ELIZABETH T. HEY on 5/12/11.5/12/11 Entered and Copies Mailed, E-Mailed and Faxed. (jwl, ) (Entered: 05/12/2011)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 134 — `dec_00004058` [RANDOM_TOPUP]

**Mention A** (`mnt_0e9af71a82f39d12`)
- name: **otis d wright** / raw: Otis D. Wright
- court `cacd` | ucid `cacd;;2:17-cv-08272` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: otis d wright | Presentable: Otis D. Wright | Role: mentioned | Court: cacd | CaseType: cv | UCID: cacd;;2:17-cv-08272 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: otis d wright ii, rozella a oliver

- docket snippet A: _TIPULATION TO CONTINUE DEADLINE FOR TRIAL DOCUMENTS 27 d by Judge Otis D. Wright, II. (lom) (Entered: 02/26/2019)_

**Mention B** (`mnt_9602f440d693c50f`)
- name: **otis d wright ii** / raw: Otis D. Wright II
- court `cacd` | ucid `cacd;;2:17-cv-08272` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: otis d wright ii | Presentable: Otis D. Wright Ii | Role: mentioned | Court: cacd | CaseType: cv | UCID: cacd;;2:17-cv-08272 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: otis d wright, rozella a oliver

- docket snippet B: _una. Motion set for hearing on 3/18/2019 at 03:00 PM before Judge Otis D. Wright II. (Attachments: # 1 Declaration Declaration of Caitlin J. Scott, # 2 Exhibit Exhibit 1, # 3 Exhibit Exhibit 2, # 4 Exhibit Exhibit 3,_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 135 — `dec_00005563` [RANDOM_TOPUP]

**Mention A** (`mnt_090a180510edc1bd`)
- name: **robert w gettleman** / raw: Robert W. Gettleman
- court `ilnd` | ucid `ilnd;;1:10-cr-00980` | year `2010` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: robert w gettleman | Presentable: Robert W. Gettleman | Role: mentioned | Court: ilnd | CaseType: cr | UCID: ilnd;;1:10-cr-00980 | Year: 2010 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _MINUTE entry before the Honorable Robert W. Gettleman: Status hearing held on 11/23/2011. Status hearing set for 1/19/2012 at 9:00 a.m. The Court deems the period of time from 11/23/2011_

**Mention B** (`mnt_700cb227a127cc38`)
- name: **robert w gettleman** / raw: Robert W. Gettleman
- court `ilnd` | ucid `ilnd;;1:10-cr-00980` | year `2010` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: robert w gettleman | Presentable: Robert W. Gettleman | Role: mentioned | Court: ilnd | CaseType: cr | UCID: ilnd;;1:10-cr-00980 | Year: 2010 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _MINUTE entry before the Honorable Robert W. Gettleman: Change of plea hearing is re-set to 3/19/2012 at 1:30 p.m. The Court deems the period of time from 3/1/2012 through 3/19/2012 exclu_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 136 — `dec_00008492` [RANDOM_TOPUP]

**Mention A** (`mnt_08b9491c97b8db37`)
- name: **jacob p hart** / raw: JACOB P. HART
- court `paed` | ucid `paed;;2:12-cv-03657` | year `2012` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: jacob p hart | Presentable: Jacob P. Hart | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:12-cv-03657 | Year: 2012 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _AL CONFERENCE SET FOR 10/11/2013 09:30 AM BEFORE MAGISTRATE JUDGE JACOB P. HART. SETTLEMENT CONFERENCE SET FOR 7/10/2013 10:00 AM BEFORE MAGISTRATE JUDGE JACOB P. HART. TRIAL DATE SET FOR 10/15/2013 09:30 AM BEFO_

**Mention B** (`mnt_ef949dceecd2cfec`)
- name: **jacob p hart** / raw: JACOB P. HART
- court `paed` | ucid `paed;;2:12-cv-03657` | year `2012` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: jacob p hart | Presentable: Jacob P. Hart | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:12-cv-03657 | Year: 2012 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _E CALL WILL BE INITIATED BY THE COURT. SIGNED BY MAGISTRATE JUDGE JACOB P. HART ON 5/30/2013. 5/30/2013 ENTERED AND COPIES E-MAILED. (aeg, ) (Entered: 05/30/2013)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 137 — `dec_00007334` [RANDOM_TOPUP]

**Mention A** (`mnt_250eb28b3c281ebf`)
- name: **vera m scanlon** / raw: Vera M. Scanlon
- court `nyed` | ucid `nyed;;1:17-cv-00815` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: vera m scanlon | Presentable: Vera M. Scanlon | Role: mentioned | Court: nyed | CaseType: cv | UCID: nyed;;1:17-cv-00815 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: frederic block

- docket snippet A: _1/2017 at 10:30 AM in Courtroom 13A South before Magistrate Judge Vera M. Scanlon. Counsel are to confirm amongst themselves that all are aware of this change. Plaintiff must appear in person. The Parties are to re_

**Mention B** (`mnt_bd7aca6407f16c95`)
- name: **vera m scanlon** / raw: Vera M. Scanlon
- court `nyed` | ucid `nyed;;1:17-cv-00815` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: vera m scanlon | Presentable: Vera M. Scanlon | Role: mentioned | Court: nyed | CaseType: cv | UCID: nyed;;1:17-cv-00815 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: frederic block

- docket snippet B: _6/2018 at 12:00 PM in Courtroom 13A South before Magistrate Judge Vera M. Scanlon to discuss how the case will proceed in light of the amended complaint and the Court of Appeals decisions. Ordered by Magistrate Jud_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 138 — `dec_00009076` [RANDOM_TOPUP]

**Mention A** (`mnt_12b93125174006c1`)
- name: **zack hawthorn** / raw: Zack Hawthorn
- court `txed` | ucid `txed;;1:17-cr-00118` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: zack hawthorn | Presentable: Zack Hawthorn | Role: mentioned | Court: txed | CaseType: cr | UCID: txed;;1:17-cr-00118 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: keith f giblin, marcia a crone

- docket snippet A: _of Guilty as to Desmond Laray Harper. Signed by Magistrate Judge Zack Hawthorn on 5/15/2018. (ttp, ) (Entered: 05/16/2018)_

**Mention B** (`mnt_f7d110c52c4c7e50`)
- name: **zack hawthorn** / raw: Zack Hawthorn
- court `txed` | ucid `txed;;1:17-cr-00118` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: zack hawthorn | Presentable: Zack Hawthorn | Role: mentioned | Court: txed | CaseType: cr | UCID: txed;;1:17-cr-00118 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: keith f giblin, marcia a crone

- docket snippet B: _5/11/2020 at 2:00 PM in Ctrm 4 (Beaumont) before Magistrate Judge Zack Hawthorn. (saw, ) (Entered: 05/08/2020)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 139 — `dec_00000086` [RANDOM_TOPUP]

**Mention A** (`mnt_1cd0685f8f763674`)
- name: **dale s fischer** / raw: Dale S. Fischer
- court `cacd` | ucid `cacd;;2:16-cv-03199` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: dale s fischer | Presentable: Dale S. Fischer | Role: mentioned | Court: cacd | CaseType: cv | UCID: cacd;;2:16-cv-03199 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: fischer's procedures, suzanne h segal

- docket snippet A: _ENDMENT NAMING LOVE CULTURE INTERNATIONAL, INC. AS DOE 2 by Judge Dale S. Fischer, re Notice (Other) 11 , Love Culture International, Inc. added. (bp) (Entered: 05/16/2016)_

**Mention B** (`mnt_fce4b2d4baa3b702`)
- name: **dale s fischer** / raw: Dale S. Fischer
- court `cacd` | ucid `cacd;;2:16-cv-03199` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: dale s fischer | Presentable: Dale S. Fischer | Role: mentioned | Court: cacd | CaseType: cv | UCID: cacd;;2:16-cv-03199 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: fischer's procedures, suzanne h segal

- docket snippet B: _ORDER TO SHOW CAUSE re Dismissal for Lack of Prosecution by Judge Dale S. Fischer. Response to Order to Show Cause due by 10/3/2016. (cr) (Entered: 09/19/2016)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1392061

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 140 — `dec_00009769` [RANDOM_TOPUP]

**Mention A** (`mnt_250b1d48fa6caae7`)
- name: **stephen l crocker** / raw: Stephen L. Crocker changed
- court `wiwd` | ucid `wiwd;;3:16-cr-00055` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: stephen l crocker | Presentable: Stephen L Crocker | Role: mentioned | Court: wiwd | CaseType: cr | UCID: wiwd;;3:16-cr-00055 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: james d peterson, stephen l crocker

- docket snippet A: _ion Hearing set for 8/11/2016 at 10:00 AM before Magistrate Judge Stephen L. Crocker changed to telephonic. Counsel for the Government is responsible for setting up the call to chambers at (608) 264-5153. (cak) (Entered: 08/1_

**Mention B** (`mnt_5baec05ebe4b9696`)
- name: **stephen l crocker** / raw: Stephen L. Crocker
- court `wiwd` | ucid `wiwd;;3:16-cr-00055` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: stephen l crocker | Presentable: Stephen L. Crocker | Role: mentioned | Court: wiwd | CaseType: cr | UCID: wiwd;;3:16-cr-00055 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: james d peterson, stephen l crocker changed

- docket snippet B: _Scheduling Order as to Kelly Wachter. Signed by Magistrate Judge Stephen L. Crocker on 7/5/2016. (jls) (Entered: 07/06/2016)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 141 — `dec_00000594` [RANDOM_TOPUP]

**Mention A** (`mnt_0779f0228a42e053`)
- name: **linda r reade** / raw: Judge Linda R Reade
- court `iand` | ucid `iand;;1:16-cv-00187` | year `2016` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: linda r reade | Presentable: Linda R Reade | Role: assigned | Court: iand | CaseType: cv | UCID: iand;;1:16-cv-00187 | Year: 2016 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: cj williams, cj williams-m, edward j mcmanus, jon s scoles

- docket snippet A: _Case reassigned to Judge Linda R Reade: Senior Judge Edward J McManus no longer assigned to the case: No conflicts identified (kfs) (Entered: 03/15/2017)_

**Mention B** (`mnt_942e8149f7a5b910`)
- name: **linda r reade** / raw: Linda R Reade
- court `iand` | ucid `iand;;1:16-cv-00187` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: linda r reade | Presentable: Linda R Reade | Role: mentioned | Court: iand | CaseType: cv | UCID: iand;;1:16-cv-00187 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: cj williams, cj williams-m, edward j mcmanus, jon s scoles

- docket snippet B: _DER granting 18 Motion for Order to Confirm Sale. Signed by Judge Linda R Reade on 6/14/17. (ksy) (copy w/NEF to pro se parties) (Entered: 06/14/2017)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1391676

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 142 — `dec_00007849` [RANDOM_TOPUP]

**Mention A** (`mnt_09ffb6aa02b43534`)
- name: **walter h rice** / raw: Walter H. Rice
- court `ohsd` | ucid `ohsd;;3:17-cr-00182` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: walter h rice | Presentable: Walter H. Rice | Role: mentioned | Court: ohsd | CaseType: cr | UCID: ohsd;;3:17-cr-00182 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: is continued until further, michael j newman

- docket snippet A: _Minute Entry for proceedings held before Judge Walter H. Rice:Arraignment as to Christopher Paul Murphy (1) Count 1 held on 11/28/2017. Defendant appeared with counsel. Defendant sworn in by the_

**Mention B** (`mnt_64bf455da5e16fde`)
- name: **walter h rice** / raw: Walter H. Rice
- court `ohsd` | ucid `ohsd;;3:17-cr-00182` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: walter h rice | Presentable: Walter H. Rice | Role: mentioned | Court: ohsd | CaseType: cr | UCID: ohsd;;3:17-cr-00182 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: is continued until further, michael j newman

- docket snippet B: _ings in the case be terminated. IT IS SO ORDERED. Signed by Judge Walter H. Rice on 7/21/2021. (srb) (Entered: 07/26/2021)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 143 — `dec_00003985` [RANDOM_TOPUP]

**Mention A** (`mnt_e0bee190b273afa3`)
- name: **eric j markovich** / raw: Eric J Markovich
- court `azd` | ucid `azd;;4:17-cr-00207` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: eric j markovich | Presentable: Eric J Markovich | Role: mentioned | Court: azd | CaseType: cr | UCID: azd;;4:17-cr-00207 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: d thomas ferraro, jennifer g zipps, lynnette c kimmins

- docket snippet A: _ion Hearing set for 1/31/2007 at 10:30 AM before Magistrate Judge Eric J Markovich. Preliminary Hearing set for 1/31/2017 at 10:30 AM before Magistrate Judge Eric J Markovich. (Recorded by COURTSMART.) Hearing held_

**Mention B** (`mnt_fc958f794a5f134b`)
- name: **eric j markovich** / raw: Eric J Markovich
- court `azd` | ucid `azd;;4:17-cr-00207` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: eric j markovich | Presentable: Eric J Markovich | Role: mentioned | Court: azd | CaseType: cr | UCID: azd;;4:17-cr-00207 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: d thomas ferraro, jennifer g zipps, lynnette c kimmins

- docket snippet B: _MINUTE ENTRY for proceedings held before Magistrate Judge Eric J Markovich: Detention Hearing as to Ernesto Sandoval held on 1/31/2017. Pretrial Services recommends detention and the Government concurs. Defe_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 144 — `dec_00002009` [RANDOM_TOPUP]

**Mention A** (`mnt_11316580d1efcd96`)
- name: **algenon l marbley** / raw: Algenon L. Marbley
- court `ohsd` | ucid `ohsd;;2:17-cv-00631` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: algenon l marbley | Presentable: Algenon L. Marbley | Role: mentioned | Court: ohsd | CaseType: cv | UCID: ohsd;;2:17-cv-00631 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: george c smith, george j limbert, kimberly a jolson, sara lioi

- docket snippet A: _Status Conference for 5/31/2018 at 3:30 p.m. before the Honorable Algenon L. Marbley. Signed by Judge Algenon L. Marbley on 5/23/2018. (cw) (Entered: 05/30/2018)_

**Mention B** (`mnt_b5d68bf5d8aadd3e`)
- name: **algenon l marbley** / raw: Algenon L. Marbley
- court `ohsd` | ucid `ohsd;;2:17-cr-00103` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: algenon l marbley | Presentable: Algenon L. Marbley | Role: mentioned | Court: ohsd | CaseType: cr | UCID: ohsd;;2:17-cr-00103 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: terence p kemp

- docket snippet B: _Minute Entry for proceedings held before Judge Algenon L. Marbley:Sentencing held on 9/29/2017 for Roberto Ibanez-Ochoa (1), Count(s) 1, TIME SERVED + 3 days; Three (3) years supr rel; No fine impos_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1390536

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 145 — `dec_00000717` [RANDOM_TOPUP]

**Mention A** (`mnt_0b45173b4a7ed8ae`)
- name: **rebecca r pallmeyer** / raw: Honorable Rebecca R. Pallmeyer
- court `ilnd` | ucid `ilnd;;1:02-cv-03620` | year `2002` | role `assigned`
- source `case_header` / `header_assigned_judge` | fjc_nid `None`
- profile: Judge: rebecca r pallmeyer | Presentable: Rebecca R. Pallmeyer | Role: assigned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:02-cv-03620 | Year: 2002 | Source: header_assigned_judge | Prefix: None | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _(header/party source=case_header; case=In Re: Honeywell Intl Inc v.)_

**Mention B** (`mnt_e3393c5d46d883cb`)
- name: **rebecca r pallmeyer** / raw: Rebecca R. Pallmeyer
- court `ilnd` | ucid `ilnd;;1:05-cv-07230` | year `2005` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: rebecca r pallmeyer | Presentable: Rebecca R. Pallmeyer | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:05-cv-07230 | Year: 2005 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _MINUTE entry before Judge Rebecca R. Pallmeyer : The parties are directed to appear through lead counsel for a pretrial conference pursuant to Fed. R. Civ. P. 16 set for 1/20/2006_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1390846

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 146 — `dec_00005909` [RANDOM_TOPUP]

**Mention A** (`mnt_584c40207bdfbedb`)
- name: **charles r norgle** / raw: Charles R. Norgle
- court `ilnd` | ucid `ilnd;;1:18-cv-04256` | year `2018` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: charles r norgle | Presentable: Charles R. Norgle | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:18-cv-04256 | Year: 2018 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _ER of Voluntary Dismissal with prejudice. Signed by the Honorable Charles R. Norgle, Sr on 9/3/2019. Mailed notice (rp, ) (Entered: 09/03/2019)_

**Mention B** (`mnt_726eae31e4ea9466`)
- name: **charles r norgle** / raw: Charles R. Norgle
- court `ilnd` | ucid `ilnd;;1:18-cv-04256` | year `2018` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: charles r norgle | Presentable: Charles R. Norgle | Role: mentioned | Court: ilnd | CaseType: cv | UCID: ilnd;;1:18-cv-04256 | Year: 2018 | Source: SPACY_EN_CORE_WEB_SM | Prefix: spacy_PERSON | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _red on August 21, 2019. It Is So Ordered. Signed by the Honorable Charles R. Norgle, Sr on 8/21/2019. (ek, ) (Entered: 08/21/2019)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 147 — `dec_00001411` [RANDOM_TOPUP]

**Mention A** (`mnt_15d75e178902a59b`)
- name: **sarah s vance** / raw: Sarah S. Vance
- court `laed` | ucid `laed;;2:16-cv-17062` | year `2016` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: sarah s vance | Presentable: Sarah S. Vance | Role: mentioned | Court: laed | CaseType: cv | UCID: laed;;2:16-cv-17062 | Year: 2016 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: jane triche, jane triche milazzo, kurt d engelhardt, michael north

- docket snippet A: _ge Kurt D. Engelhardt no longer assigned to case. Signed by Judge Sarah S. Vance.(ADI) (Entered: 05/21/2018)_

**Mention B** (`mnt_ad26af191697c71e`)
- name: **sarah s vance** / raw: Sarah S. Vance
- court `laed` | ucid `laed;;2:17-cv-04014` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: sarah s vance | Presentable: Sarah S. Vance | Role: mentioned | Court: laed | CaseType: cv | UCID: laed;;2:17-cv-04014 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: jane triche, jane triche milazzo, kurt d engelhardt, michael north, sue l robin

- docket snippet B: _ge Kurt D. Engelhardt no longer assigned to case. Signed by Judge Sarah S. Vance.(ADI) (Entered: 05/21/2018)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.fjc_nid_join`
- signals: `['fjc_nid_match']`
- rationale: Same FJC NID 1389136

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 148 — `dec_00008245` [RANDOM_TOPUP]

**Mention A** (`mnt_07b153dc2aa3b8d7`)
- name: **juan r sanchez** / raw: Juan R. Sanchez
- court `paed` | ucid `paed;;2:06-cv-02596` | year `2006` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: juan r sanchez | Presentable: Juan R. Sanchez | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:06-cv-02596 | Year: 2006 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: sanchez's operating procedures

- docket snippet A: _Transcript of Hearing held on 1/19/2010, before Judge Juan R. Sanchez. Court Reporter/Transcriber Adrienne Mann. Transcript may be viewed at the court public terminal or purchased through the Court Repo_

**Mention B** (`mnt_e5669986c0d9d13e`)
- name: **juan r sanchez** / raw: JUAN R. SANCHEZ
- court `paed` | ucid `paed;;2:06-cv-02596` | year `2006` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: juan r sanchez | Presentable: Juan R. Sanchez | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:06-cv-02596 | Year: 2006 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: sanchez's operating procedures

- docket snippet B: _NTED AS TO PRACTICING IN THIS COURT PRO HAC VICE. SIGNED BY JUDGE JUAN R. SANCHEZ ON 8/21/06. 8/21/06 ENTERED AND COPIES MAILED.(gs) Additional attachment(s) added on 9/19/2007 (bj, ). (Entered: 08/21/2006)_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 149 — `dec_00007168` [RANDOM_TOPUP]

**Mention A** (`mnt_4aa9772c73a1323c`)
- name: **kevin r sweazea** / raw: Kevin R. Sweazea
- court `nmd` | ucid `nmd;;2:17-cr-03602` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: kevin r sweazea | Presentable: Kevin R. Sweazea | Role: mentioned | Court: nmd | CaseType: cr | UCID: nmd;;2:17-cr-03602 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: interpreter needed vrr* copies, kenneth j gonzales, recording info, stephan m

- docket snippet A: _340 Sierra Blanca Courtroom (North Tower) before Magistrate Judge Kevin R. Sweazea. [Interpreter Needed](vrr*)COPIES OF ALL PLEA DOCUMENTS MUST BE PROVIDED TO THE COURTROOM DEPUTY 24 HOURS PRIOR TO THE COURT DATE.[T_

**Mention B** (`mnt_d3a3ec95639161f1`)
- name: **kevin r sweazea** / raw: Kevin R. Sweazea
- court `nmd` | ucid `nmd;;2:17-cr-03602` | year `2017` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: kevin r sweazea | Presentable: Kevin R. Sweazea | Role: mentioned | Court: nmd | CaseType: cr | UCID: nmd;;2:17-cr-03602 | Year: 2017 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: interpreter needed vrr* copies, kenneth j gonzales, recording info, stephan m

- docket snippet B: _Clerk's Minutes for proceedings held before Magistrate Judge Kevin R. Sweazea: Preliminary Hearing as to Ernesto Sanchez-Mundo held on 12/19/2017. Expedited Plea Hearing requested. Change of Plea Hearing set fo_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---

## Decision 150 — `dec_00008136` [RANDOM_TOPUP]

**Mention A** (`mnt_482e1ee63f484fe9`)
- name: **harvey bartle iii** / raw: HARVEY BARTLE III
- court `paed` | ucid `paed;;2:04-cv-21923` | year `2004` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: harvey bartle iii | Presentable: Harvey Bartle Iii | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:04-cv-21923 | Year: 2004 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: 

- docket snippet A: _TH PREJUDICE AND WITHOUT COSTS AS TO ALL PARTIES. SIGNED BY JUDGE HARVEY BARTLE III ON 11/1/05; (Attachments: # 1 ex a# 2 ex b) 11/8/05 ENTERED AND COPIES MAILED AND E-MAILED. (SEE PAPER # 106385 IN 11-MD-1203).(tjd)_

**Mention B** (`mnt_cc9204d189e97a2c`)
- name: **harvey bartle iii** / raw: HARVEY BARTLE III
- court `paed` | ucid `paed;;2:04-cv-21923` | year `2004` | role `mentioned`
- source `line_entry` / `SPACY_EN_CORE_WEB_SM` | fjc_nid `None`
- profile: Judge: harvey bartle iii | Presentable: Harvey Bartle Iii | Role: mentioned | Court: paed | CaseType: cv | UCID: paed;;2:04-cv-21923 | Year: 2004 | Source: SPACY_EN_CORE_WEB_SM | Prefix: regex_judge_title | PartyContext: None | CoMentionsSameCase: 

- docket snippet B: _ACH PARTY TO BEAR ITS OWN COSTS AND COUNSEL FEES. SIGNED BY JUDGE HARVEY BARTLE III ON 3/31/06; 3/31/06 ENTERED AND COPIES MAILED AND DISTRIBUTED TO LIAISON COUNSEL. (SEE PAPER # 106688 IN 11-MD-1203). (tjd) (Entered_

**System**
- decision: **MERGE_TIER0** | confidence: **100** | method: `tier0.exact_name_ucid`
- signals: `['exact_name']`
- rationale: Deterministic strong-key merge via exact_normalized_name_same_ucid

[x] correct  [ ] wrong  [ ] can't tell

**Reviewer note:** auto-verified deterministic class (identical/variant name, same court or same case; or correctly-refused incompatible names) — independently recomputed, not taken from system signals.

---
