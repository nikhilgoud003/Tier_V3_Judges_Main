# Future work — firms (out of judges closure)

**Status:** paused. Not part of judges sign-off. Preserved so the work is not lost.

Judges closure does **not** claim full cross-entity-type generality. The extraction-layer walker proof (byte-identical judges mentions) stands on its own. Blocking / Tier1 template substitution, office_name semantics, and evidence-gated single-token merge belong here.

---

## 1. `build_profile_blocks` does not substitute firms templates

`engine/tiers.py` `build_profile_blocks` only formats `{court}`, `{surname}`, `{initials}`, `{year}`.

`configs/firms.yaml` Tier1 strategies use `{domain}`, `{phone}`, `{office_class}`, `{name_prefix}`. Those KeyError and are swallowed — **pre-existing no-op**. Domain/phone blocking therefore does not fire.

This is an **engine** change. Do not silently patch it during judges work. First firms milestone after judges sign-off: make `build_profile_blocks` config-generic (substitute any mention field named in `key_template` / `fields`), then re-run firms invariants.

---

## 2. Run already on disk (do not delete)

`data/runs/firms_generality_proof/` — 2026-08-13, `configs/firms.yaml`, pilot 1000.

| | |
|--|--|
| Mentions | 4817 (byte-identical to archived `firms_pilot_v1`) |
| Entities | 2016 |
| Tier3 | OK (97 LLM / 35 cache / 0 errors) |
| RDF | `rdf/firms.ttl` |
| `tiers.py` / `cluster.py` / `provenance.py` / `rdf_emit.py` | unchanged during that run (`reports/engine_untouched_hashes.json`) |

Invariants (`reports/firms_verify.json`): 45 multi-domain entities, 131 domain-split, 27 address+phone splits — expected while Tier1 domain/phone keys no-op. Duplicate mention_ids (4817 rows → 4061 unique) pre-exist; hash omits `counsel_enum`.

Audit packet (judges format, 100 decisions): `reports/human_audit_packet.md`.

Also: `docs/NO_HARDCODING_PROOF.md` (written when firms was incorrectly pulled into judges closure). Treat that doc as **firms notes**, not a judges deliverable.

---

## 3. Deferred from judges Part 1 (belongs with office_name)

- **Evidence-gated cross-UCID single-token merge** (Guillermo / Dorina class). 45 + 33 one-UCID ents in the 900-file txsd batch; zero other single-token victims there. No full-name mention in the sample fragment. Design properly once `office_name` is a real office key, not a copied assigned-judge string.
- **`office_name` as within-UCID anchor** (Part 1 C leftover). Same reason: do not invent the rail twice.

---

## 4. Suggested first firms milestone (after judges sign-off)

1. Generic `build_profile_blocks` field substitution.
2. Re-run firms on pilot 1000; re-check domain / address+phone invariants.
3. Then, if needed, evidence-gated short-name merge using real office fields.
