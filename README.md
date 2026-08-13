# Tier_V3 — Judges (PACER entity disambiguation)

Config-driven **4-tier early-exit cascade** (Tier0 strong keys → Tier1 blocks → Tier2 FAISS/rapidfuzz → Tier3 LLM). First closed entity type: **judges**.

Professor write-up: [`PROJECT.md`](PROJECT.md). Firms / parties / counsel are out of scope; see [`docs/FUTURE_WORK_FIRMS_NOTES.md`](docs/FUTURE_WORK_FIRMS_NOTES.md).

## Status (2026-08-13)

**Judges vertical CLOSED (FINAL).** Run of record: **`data/runs/judges_pilot_recall_fix/`** (896 entities; 907→896 recall-fix vs the audit-labeled archive).

| Stage | Status |
|-------|--------|
| Extraction + name validity + LLM micro-pass | Done (11,544 mentions) |
| Cascade (Tier0–3) | Done → **896 entities** |
| Phase E vs gold | **P/R/F1 1.000 / 0.9999 / 1.000**, B³ **0.9996**, align **99.06%**, FN **1** |
| Human audit (on `judges_final` archive) | **149/150** (`human_audit_packet_COMPLETED.md`) |
| Txsd generalization (GATE1) | Pass — Hanks/Smith/Hanovice closed; see `GATE1_BEFORE_AFTER.md` |
| Extraction-layer no-hardcoding | Pass — generic path walker; see `docs/NO_HARDCODING_PROOF.md` |
| Phase F Tentris SPARQL | **137,024** triples / **896** judges (reload TTL; datastore not in this repo) |
| Firms generality (incl. blocking) | **Not demonstrated** — paused; first post-sign-off milestone |

## Quick start

Requires **Python 3.10+**, Ollama with **`qwen2.5:7b`** (local) or **`qwen2.5:14b`** (Colab) plus **`nomic-embed-text`**, and spaCy `en_core_web_sm`.

```bash
cd Tier_V3_Judges_Main   # repo root after clone

python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
ollama list   # expect qwen2.5:7b (local) or qwen2.5:14b (Colab) + nomic-embed-text
```

Pilot PACER JSON (**1000 files**) ships in-repo at `data/json/pilot_1000/`. Override only if you point at a larger local dump:

| Variable | Purpose |
|----------|---------|
| `TIER_V3_JSON_DIR` | PACER JSON directory (default: `data/json/pilot_1000`) |
| `TIER_V3_DATA_DIR` | Root replacing `data/` for inputs + outputs |
| `TIER_V3_OUTPUT_DIR` | Redirect decisions / cache / reports / clusters / rdf / mentions |
| `OLLAMA_HOST` | Ollama base URL (default `http://127.0.0.1:11434`) |
| `TIER_V3_LLM_MODEL` | Tier3 model (default `qwen2.5:7b`) |
| `TIER_V3_FAISS_THREADS` | FAISS OpenMP threads (default `1`) |

```bash
# Extract + Tier0–2 + cluster + RDF (no LLM)
python3 scripts/run_pilot.py --skip-tier3

# Full cascade including Ollama Tier3
python3 scripts/run_pilot.py

# Phase E vs gold (SEL/JEL pilot1000)
python3 scripts/phase_e_eval.py --run-dir data/runs/judges_pilot_recall_fix

# Phase D harness against the run of record
python3 scripts/phase_d_harness.py data/runs/judges_pilot_recall_fix

# Unit tests (walker + FJC + name gates)
python3 -m pytest tests/ -q
```

Colab (GPU / 14b): [`colab/README_COLAB.md`](colab/README_COLAB.md).

Gold files: `data/gold/SEL_pilot1000.jsonl` + `data/gold/JEL_pilot1000.jsonl` (provenance in `data/gold/README.md`). FJC table: `data/judges_fjc.csv`.

## Reload Tentris from the shipped TTL

This repo does **not** include Tentris datastore binaries (`data/tentris_judges_*_data/` were local-only). Reload the live KG from the recall-fix turtle:

```bash
# Tentris 0.22.5+beta; license typically ~/.config/tentris-license.toml
# Binary often at $HOME/.local/bin/tentris

DS=./data/tentris_local
TTL=data/runs/judges_pilot_recall_fix/rdf/judges.ttl
LICENSE="${HOME}/.config/tentris-license.toml"

tentris --license "$LICENSE" --datastore-path "$DS" init
tentris --license "$LICENSE" --datastore-path "$DS" load --format turtle "$TTL"
tentris --license "$LICENSE" --datastore-path "$DS" serve   # binds [::]:9080
```

Keep `serve` running, then hit `http://127.0.0.1:9080/sparql`. Acceptance queries and raw results: `data/runs/judges_pilot_recall_fix/reports/phase_f/`. Local Oxigraph check (no Tentris binary): `python3 scripts/phase_f_sparql.py` (`pyoxigraph` is in `requirements.txt`).

## Layout

```text
Tier_V3_Judges_Main/
├── PROJECT.md                   # judges write-up (headline, audit, txsd, KG)
├── PROJECT_LOG.md
├── configs/judges.yaml          # primary schema
├── configs/firms.yaml           # not-yet-validated (firms paused)
├── prompts/                     # Tier3 + name-validity
├── engine/                      # extract, tiers, cluster, provenance, rdf_emit
├── scripts/run_pilot.py
├── tests/
├── colab/                       # GPU notebook + README
├── docs/
│   ├── GENERIC_WALKER_REGRESSION_PROOF.md
│   ├── NO_HARDCODING_PROOF.md   # extraction-layer only
│   ├── FUTURE_WORK_FIRMS_NOTES.md
│   └── FINAL_AIMS_MAP.md
└── data/
    ├── json/pilot_1000/         # 1000 PACER case JSONs (in-repo)
    ├── json/pilot_1000_ucids.txt
    ├── gold/                    # SEL/JEL + audits + README
    ├── judges_fjc.csv
    ├── external/                # FJC crosswalk, service CSV, surnames, ontology.ttl
    └── runs/
        ├── judges_pilot_recall_fix/          # **run of record** (mentions → TTL + phase E/F)
        ├── judges_final/reports/             # audit packet only (149/150)
        └── judges_generalization_test_txsd*/reports/  # GATE1 + PART1 forensics
```

## Architecture

```text
mention → Tier0 exact / FJC / ucid_anchor? EXIT
       → Tier1 blocks (court+surname / initials / compound surname)
       → Tier2 high-sim + info-OK? EXIT
       → Tier3 LLM JSON (ambiguous band only)
       → Tier4 RAG (disabled)
```

## Known limitations (not defects to “fix silently”)

1. Cross-court FN: `robert g james` (1 gold pair).
2. Guillermo / Dorina single-token fragmentation (txsd §5) — deferred to firms.
3. Full cross-entity-type generality **including blocking** is **not demonstrated** and is **not part of judges closure**.
