# VisiLedger

![VisiLedger](assets/banner.png)

**Photo a receipt or chart. QVAC VisionPsy2-850M reads it on your device.
Deterministic code verifies the arithmetic before anything is booked.**

Built for the **VisionPsy Hackathon: Build Agents That See** (Tether / QVAC,
DoraHacks, 11–17 Jan 2027) — **Track 01 · Everyday apps**.

## Who it helps

Small shops (warung, cafés) and freelancers who book dozens of paper receipts
a week. Cloud OCR means uploading financial photos to someone else's server;
typing by hand is slow and error-prone; and a vision model alone can misread
one digit and quietly corrupt the books. VisiLedger runs the 850M model
locally (QVAC SDK / GGUF), then refuses to book numbers that don't add up.

## How it works

```
photo ─▶ VisionPsy2-850M (QVAC SDK, on-device, greedy, thinking off)
      ─▶ strict JSON extraction (null + uncertain_fields, never invent)
      ─▶ deterministic verifier (line math, subtotal+tax−discount=total,
         date sanity, expiry window, uncertainty flags)
      ─▶ ACCEPT → ledger CSV · REVIEW → human confirm · REJECT → re-photograph
```

Kinds: `receipt`, `chart`, `label` (expiry), `screen` (quote-or-NOT_VISIBLE).
Interfaces: CLI and an MCP server (`analyse_receipt`, `analyse_chart`,
`analyse_label`, `ask_screen`) so any agent can call it — with the verdict
attached, so the calling agent cannot silently book a flagged row.

## Run it

```bash
bash scripts/download-model.sh          # VisionPsy2-850M GGUF q4 + mmproj, ~578 MB
npm i @qvac/sdk@0.24.0 bare-runtime-linux-x64
PYTHONPATH=src python3 -m visiledger.cli examples/receipt-clear.png --csv
PYTHONPATH=src python3 -m visiledger.cli examples/receipt-tricky.png --csv   # must flag
PYTHONPATH=src python3 -m visiledger.cli examples/chart-cups.png --kind chart
PYTHONPATH=src python3 -m visiledger.mcp_server   # MCP over stdio
python3 -m unittest discover -s tests -v
```

Device: any laptop/desktop that can run llama.cpp-class GGUF; CPU works
(`VISILEDGER_DEVICE=gpu` if you have a supported GPU). `ctx_size` defaults
to 8192 for laptop RAM (Tether's benchmark setting is 131072;
`VISILEDGER_CTX=131072` to match it). Model version:
`qvac/VisionPsy2-850M-GGUF` `VisionPsy2-850M-q4_k_m-imat.gguf` +
`mmproj-VisionPsy2-850M-q8.gguf`, Apache-2.0, public/ungated on Hugging Face.
Prompt: see `src/visiledger/prompts.py` (image before text, JSON-only,
null-on-uncertain). What each tool did: QVAC SDK = inference runtime;
Python stdlib = parsing, verification, CLI, MCP; no cloud calls anywhere.

Offline demo: `--adapter replay --replay-file <recorded-reply.txt>` replays a
recorded model reply through the same verifier. It is always labeled
`replay … not a live run` in the output. The web demo likewise labels its
sample extractions and runs only the verifier in-browser.

## Results

See [RESULTS.md](RESULTS.md) — three cases including the tricky one
(faded/rotated receipt whose printed total is arithmetically wrong).

## Reused

QVAC VisionPsy2-850M weights + QVAC SDK (Tether, Apache-2.0); inference
settings from `tether-ai-research/qvac-visionpsy2`. Everything else
(prompts, verifier, agent loop, CLI, MCP, web demo, synthetic examples)
was written for this project. Example documents are synthetic/fictional.

MIT licensed (this code). Model weights remain Apache-2.0 (Tether).
