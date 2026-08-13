# Tier_V3 on Google Colab

Portable run of the judges cascade with Ollama (`qwen2.5:14b` + `nomic-embed-text`). Journal + Tier3 cache write to **Drive** so a disconnect does not wipe LLM progress.

## What to zip on the Mac

From the machine that has the repo:

```bash
cd /path/to/parent   # directory that contains Tier_V3/

# 1) Repo zip (pilot JSON now lives in-repo at data/json/pilot_1000)
zip -r Tier_V3.zip Tier_V3 \
  -x 'Tier_V3/.git/*' \
  -x 'Tier_V3/**/__pycache__/*'

# 2) Optional: separate JSON zip if Drive upload size is an issue (~24 MB)
zip -r pilot_1000_json.zip Tier_V3/data/json/pilot_1000

# 3) Optional: seed Tier3 cache for resume/fast-forward
cp Tier_V3/data/decisions/tier3_cache.jsonl ./tier3_cache.jsonl
```

Include `data/judges_fjc.csv` and `data/external/` inside `Tier_V3.zip` (do **not** exclude those).

## Where to put it in Drive

Upload to:

```text
MyDrive/Tier_V3_bundle/
  Tier_V3.zip
  pilot_1000_json.zip
  tier3_cache.jsonl          # optional but recommended
```

Runtime outputs will appear at:

```text
MyDrive/tier_v3_runs/
  decisions/decisions.jsonl
  decisions/tier3_cache.jsonl
  reports/
  clusters/
  rdf/
  logs/
```

## Runtime

1. Open Colab → **Runtime → Change runtime type → T4 GPU** (or better).
2. Upload / open `colab/Tier_V3_colab.ipynb` (from the unzipped repo, or copy the notebook into Drive and open from there).
3. Run cells **(a) → (h)** in order.

Cell **(e)** sets:

| Env | Value |
|-----|--------|
| `TIER_V3_OUTPUT_DIR` | `/content/drive/MyDrive/tier_v3_runs` |
| `TIER_V3_JSON_DIR` | `/content/pilot_1000` |
| `OLLAMA_HOST` | `http://127.0.0.1:11434` |
| `TIER_V3_LLM_MODEL` | `qwen2.5:14b` |

Local Mac default remains `qwen2.5:7b` via `configs/judges.yaml` when env is unset.

## Resume after a disconnect

1. Remount Drive (cell **a**).
2. Re-unzip repo + JSONs if `/content` was wiped (cell **b**) — local disk is ephemeral.
3. Reinstall Ollama + deps if needed (cells **c–d**).
4. Re-set env vars (cell **e**).
5. Cell **(f)** copies / keeps `tier_v3_runs/decisions/tier3_cache.jsonl` — Tier3 **cache-hits** skip repeat LLM calls.
6. Re-run cell **(g)**. A new cascade starts a fresh `decisions.jsonl` under `TIER_V3_OUTPUT_DIR`, but the **cache** fast-forwards adjudication. Progress logs print every 25 pairs.

Tip: after a long run, also download `tier_v3_runs/decisions/tier3_cache.jsonl` back to the Mac bundle for the next session.

## If the run finishes in seconds / empty folders

`MyDrive/tier_v3_runs/{decisions,logs,reports}` are created by the **env setup cell**, not by a successful cascade.
A real failure looks like an 8-line log with `ModuleNotFoundError` (e.g. `rapidfuzz`).

Fix in Colab (re-run **(d)** then **(g)**):

```bash
cd /content/Tier_V3
pip install -q -r requirements.txt
pip install -q rapidfuzz faiss-cpu
python -c "import rapidfuzz; from engine.tiers import run_cascade; print('ok')"
python -u scripts/run_pilot.py
```

Also re-zip / re-upload `Tier_V3.zip` after pulling the fixed `requirements.txt` (remove invalid `python>=3.10` pip line) and updated notebook.

## Smoke test (optional)

Before a full Tier3 run:

```bash
cd /content/Tier_V3
TIER_V3_OUTPUT_DIR=/content/drive/MyDrive/tier_v3_runs \
TIER_V3_JSON_DIR=/content/pilot_1000 \
TIER_V3_LLM_MODEL=qwen2.5:14b \
python -u scripts/run_pilot.py --skip-tier3
```

## Provenance

Each Tier3 journal row includes `method: tier3.ollama.<model>` and a top-level `model` field so you can tell `7b` vs `14b` decisions apart.

## Phase C — official 14b baseline run

1. Upload a **fresh** `Tier_V3.zip` built after the FAISS OpenMP fix. Do **not** upload or seed any old `tier3_cache*.jsonl`.
2. Outputs go to `MyDrive/tier_v3_runs_final_v3_14b/`.
3. `decisions/tier3_cache_v3_final.jsonl` must be empty — the notebook refuses to start otherwise.
4. The notebook warms `qwen2.5:14b` and **does not fall back to 7b**. If 14b will not warm, stop and report.
5. Run cells **(a) → (i)**. Cell **(h)** enforces the acceptance gates and prints the metrics table.
6. Download `tier_v3_results_14b_*.zip` to the Mac and unpack to `data/runs/final_v3_14b_colab/`.
7. Produce the comparison: `python scripts/compare_runs.py data/runs/final_v3_7b_20260805 data/runs/final_v3_14b_colab`.

### FAISS / OpenMP — do not remove the thread pin

`spacy`/`thinc` and `faiss-cpu` each link their own OpenMP runtime. With FAISS multi-threaded in that process, one of two things happens, both silent-ish:

| spaCy loaded | FAISS threads | Result |
|---|---|---|
| no | 1 | correct — 944 Tier2 candidates |
| no | 10 | **silently drops 2 true pairs** — 942 candidates |
| yes | 10 | **SIGSEGV** (exit 139) |
| yes | 1 | correct — 944 candidates |

`KMP_DUPLICATE_LIB_OK=TRUE` only suppresses the OpenMP abort, converting a loud failure into a crash or wrong results. `engine/embeddings.py` pins FAISS to one thread (`TIER_V3_FAISS_THREADS`, default `1`) and logs `FAISS index: n=… dim=… omp_threads=1`. If that line shows anything other than `omp_threads=1`, discard the run.
