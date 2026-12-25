"""Agent loop: image -> VisionPsy2 (QVAC SDK) -> parse -> verify -> ledger.

Adapters, honestly labeled:
- qvac   : real VisionPsy2-850M GGUF via @qvac/sdk (scripts/visionpsy.mjs)
- replay : a recorded raw model reply from examples/ (offline demo/tests);
           never presented as a live run.
"""
from __future__ import annotations
import csv, io, json, os, subprocess, tempfile, time
from pathlib import Path

from .prompts import PROMPTS, screen_prompt
from .verify import VERIFIERS, parse_model_json

ROOT = Path(__file__).resolve().parents[2]

class VisionError(RuntimeError):
    pass

def run_qvac(image: str, prompt: str, predict: int = 1024, timeout: int = 900) -> tuple[str, float]:
    if not (ROOT / "models/VisionPsy2-850M-q4_k_m-imat.gguf").exists():
        raise VisionError("model not downloaded — run scripts/download-model.sh first")
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write(prompt); pf = f.name
    t0 = time.time()
    try:
        p = subprocess.run(["node", "scripts/visionpsy.mjs", image, pf, str(predict)],
                           cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    finally:
        os.unlink(pf)
    if p.returncode != 0:
        raise VisionError(f"QVAC runner failed rc={p.returncode}: {p.stderr[-800:]}")
    return p.stdout.strip(), time.time() - t0

def analyse(image: str, kind: str = "receipt", adapter: str = "qvac",
            replay_file: str | None = None, question: str | None = None) -> dict:
    if kind == "screen":
        prompt = screen_prompt(question or "What does this screen show?")
    elif kind in PROMPTS:
        prompt = PROMPTS[kind]()
    else:
        raise ValueError(f"unknown kind {kind!r} (receipt|chart|label|screen)")

    if adapter == "qvac":
        raw, secs = run_qvac(image, prompt)
        source = "live:qvac/VisionPsy2-850M-GGUF q4_k_m-imat via @qvac/sdk"
    elif adapter == "replay":
        if not replay_file:
            raise ValueError("replay adapter needs --replay-file")
        raw, secs = Path(replay_file).read_text().strip(), 0.0
        source = f"replay:{replay_file} (recorded model reply, not a live run)"
    else:
        raise ValueError(f"unknown adapter {adapter!r} (qvac|replay)")

    result = {"kind": kind, "image": image, "source": source,
              "seconds": round(secs, 1), "prompt": prompt, "raw_model_reply": raw}
    if kind == "screen":
        result["answer"] = raw
        result["verification"] = {"verdict": "REVIEW" if "NOT_VISIBLE" in raw else "ACCEPT",
                                  "checks": [], "flags": []}
        return result
    try:
        data = parse_model_json(raw)
    except Exception as e:
        result["verification"] = {"verdict": "REJECT", "checks": [],
                                  "flags": [f"model reply not parseable JSON: {e}"]}
        return result
    result["data"] = data
    result["verification"] = VERIFIERS[kind](data)
    return result

def ledger_csv(result: dict) -> str:
    """One ledger row. Only call for ACCEPT, or REVIEW after human confirm."""
    d = result.get("data") or {}
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["date", "merchant", "currency", "subtotal", "tax", "discount",
                "total", "payment_method", "verdict", "source"])
    w.writerow([d.get("date"), d.get("merchant"), d.get("currency"), d.get("subtotal"),
                d.get("tax"), d.get("discount"), d.get("total"), d.get("payment_method"),
                result["verification"]["verdict"], result["source"]])
    return buf.getvalue()
