#!/usr/bin/env python3
"""Resume firms Tier3 until OK or cache stops growing.

Restarts Ollama between attempts when the cascade aborts on connection loss.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def cache_len(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(1 for _ in path.open(encoding="utf-8") if _.strip())


def ollama_up(endpoint: str = "http://127.0.0.1:11434", timeout: float = 3.0) -> bool:
    try:
        with urllib.request.urlopen(f"{endpoint.rstrip('/')}/api/tags", timeout=timeout) as resp:
            return resp.status == 200
    except Exception:
        return False


def ensure_ollama(endpoint: str = "http://127.0.0.1:11434", wait_sec: int = 90) -> None:
    if ollama_up(endpoint):
        return
    # Prefer the app; fall back to CLI serve.
    subprocess.run(["open", "-a", "Ollama"], check=False)
    bin_path = "/Applications/Ollama.app/Contents/Resources/ollama"
    if Path(bin_path).exists() and not ollama_up(endpoint):
        env = os.environ.copy()
        env["OLLAMA_KEEP_ALIVE"] = "-1"
        subprocess.Popen(
            [bin_path, "serve"],
            stdout=open("/tmp/ollama_serve_resume.log", "a"),
            stderr=subprocess.STDOUT,
            env=env,
            start_new_session=True,
        )
    deadline = time.time() + wait_sec
    while time.time() < deadline:
        if ollama_up(endpoint):
            # Warm 7b so the first Tier3 call is less likely to thrash.
            try:
                payload = json.dumps(
                    {
                        "model": os.environ.get("TIER_V3_LLM_MODEL", "qwen2.5:7b"),
                        "prompt": "{}",
                        "stream": False,
                        "format": "json",
                        "options": {"temperature": 0},
                    }
                ).encode()
                req = urllib.request.Request(
                    f"{endpoint.rstrip('/')}/api/generate",
                    data=payload,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=180) as resp:
                    resp.read()
            except Exception as e:
                print(f"warm failed (continuing): {e}", flush=True)
            return
        time.sleep(2)
    raise SystemExit(f"Ollama not reachable at {endpoint} after {wait_sec}s")


def main() -> int:
    out = Path(os.environ.get("TIER_V3_OUTPUT_DIR") or ROOT / "data/runs/firms_pilot_v1")
    cache_path = out / "decisions" / "firms_tier3_cache.jsonl"
    log_path = out / "firms_pilot_t3_loop.log"
    max_rounds = int(os.environ.get("TIER3_RESUME_ROUNDS", "40"))
    stagnant_limit = 2
    stagnant = 0
    prev = cache_len(cache_path)

    os.environ.setdefault("TIER_V3_OUTPUT_DIR", str(out))
    os.environ.setdefault("TIER_V3_FAISS_THREADS", "1")
    os.environ.setdefault("TIER_V3_LLM_MODEL", "qwen2.5:7b")
    os.environ.setdefault("PYTHONUNBUFFERED", "1")
    os.environ.setdefault("OLLAMA_KEEP_ALIVE", "-1")

    with log_path.open("a", encoding="utf-8") as log:
        for round_i in range(1, max_rounds + 1):
            ensure_ollama()
            msg = f"\n=== resume round {round_i}/{max_rounds} cache={cache_len(cache_path)} ===\n"
            print(msg, end="", flush=True)
            log.write(msg)
            log.flush()
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/run_pilot.py"),
                    "--config",
                    "configs/firms.yaml",
                    "--from-mentions",
                ],
                cwd=str(ROOT),
                env=os.environ.copy(),
                stdout=log,
                stderr=subprocess.STDOUT,
            )
            summary_path = out / "reports" / "pilot_summary.json"
            status = "?"
            if summary_path.exists():
                try:
                    status = (json.loads(summary_path.read_text()).get("summary") or {}).get("status")
                except Exception:
                    status = "?"
            cur = cache_len(cache_path)
            print(f"round {round_i} exit={proc.returncode} status={status} cache={prev}->{cur}", flush=True)
            if status == "OK":
                print("CASCADE OK", flush=True)
                return 0
            if cur <= prev:
                stagnant += 1
                if stagnant >= stagnant_limit:
                    print(f"cache stagnant for {stagnant} rounds — stopping", flush=True)
                    return 2
            else:
                stagnant = 0
            prev = cur
            # Give Ollama a clean restart between rounds after a crash.
            subprocess.run(["pkill", "-f", "ollama serve"], check=False)
            time.sleep(3)
        print("max rounds reached", flush=True)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
