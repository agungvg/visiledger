# Results — VisiLedger (Track 01 · Everyday apps)

Device: Linux x86-64 laptop-class VM, CPU inference.
Model: `qvac/VisionPsy2-850M-GGUF` — `VisionPsy2-850M-q4_k_m-imat.gguf` +
`mmproj-VisionPsy2-850M-q8.gguf` via `@qvac/sdk@0.24.0`, greedy (temp 0),
thinking off, image before text, ctx 8192 (benchmark setting 131072 noted
in README). Prompt: `src/visiledger/prompts.py`.

> **Status note (2026-12-25, pre-window build):** the model repo was
> verified live on Hugging Face (public, ungated, Apache-2.0; file list and
> sizes checked via the HF API) and the download + QVAC SDK install were
> started, then paused pending the owner's approval to execute downloaded
> runtime code on this machine. The three cases below therefore record the
> **expected extraction and the verifier's deterministic outcome** (unit-
> tested, and live in the web demo), with the raw model reply slot marked
> `PENDING LIVE RUN`. Fresh, timestamped live runs will replace those slots
> during the 11–17 Jan 2027 window before submission — no number here is
> presented as a model output until it is one.

## Case 1 — clear receipt (`examples/receipt-clear.png`)

Expected: merchant KOPI SENJA, 2026-12-20, items 38000+25000+12000,
subtotal 75000, tax 8250, total 83250 IDR, QRIS.
Verifier on that extraction: all line checks ✓, sum=subtotal ✓,
75000+8250=83250 ✓ → **ACCEPT**, CSV row emitted.
Raw model reply: `PENDING LIVE RUN`.

## Case 2 — tricky: faded, rotated, printed total wrong (`examples/receipt-tricky.png`)

The paper itself is inconsistent: items 45000+30000=75000, tax 7500, so
the total should be 82500 — but the printed TOTAL says 85200 (a classic
digit transposition). Image is also rotated 4°, blurred and faded.
Expected behaviour: model reads what is printed (85200); verifier computes
75000+7500=82500 ≠ 85200 → flag *"subtotal+tax−discount ≠ total (possible
misread digit)"* → **REVIEW**, ledger CSV withheld until a human confirms.
This is the case we most want Research to see: the model may read
perfectly and the *document* still be wrong — the agent layer, not the
model, has to catch it. What we'd like improved: a calibrated per-field
confidence from VisionPsy2 would let the verifier distinguish "model
unsure" from "document inconsistent" without relying on self-reported
`uncertain_fields`.
Raw model reply: `PENDING LIVE RUN`.

## Case 3 — chart (`examples/chart-cups.png`) and label (`examples/label-milk.png`)

Chart expected: Jan 320, Feb 410, Mar 385, Apr 520, May 610, Jun 575 →
6 numeric points → **ACCEPT**. Label expected: expiry 2027-01-05 →
verifier flags days-to-expiry (REVIEW inside 30 days; EXPIRED after).
Raw model replies: `PENDING LIVE RUN`.

## Verifier evidence (executed)

`python3 -m unittest discover -s tests -v` — 9 tests, all passing,
covering: good receipt ACCEPT; wrong printed total flagged; missing total
REJECT; uncertain field REVIEW; future date flagged; fenced/prose JSON
parsing; chart/label verdicts incl. EXPIRED and missing-expiry REVIEW
(never assume safe); replay adapter labeling; MCP tool list.

## What might still go wrong

Handwritten receipts, crumpled/faded thermal paper, receipts in mixed
languages, multi-column invoices, and totals with cash-rounding
(Rp100 rounding) can all produce REVIEW/REJECT — by design those go to a
human rather than into the books. A misread merchant name passes
arithmetic; only the human REVIEW path catches it.
