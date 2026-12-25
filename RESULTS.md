# Results — VisiLedger (Track 01 · Everyday apps)

Device: Linux x86-64 laptop-class VM, CPU inference.
Model: `qvac/VisionPsy2-850M-GGUF` — `VisionPsy2-850M-q4_k_m-imat.gguf` +
`mmproj-VisionPsy2-850M-q8.gguf` via `@qvac/sdk@0.24.0`, greedy (temp 0),
thinking off, image before text, ctx 8192 (benchmark setting 131072 noted
in README). Prompt: `src/visiledger/prompts.py`.

> **LIVE RUN 2026-12-25:** model downloaded (443MB+109MB), @qvac/sdk 0.24.0, CPU. Full raw output: examples/live-run-2026-12-25.txt. Model returned numbers as strings; verifier now coerces numeric strings (bug found by live run, fixed, tests 9/9).

## Case 1 — clear receipt (`examples/receipt-clear.png`)

Expected: merchant KOPI SENJA, 2026-12-20, items 38000+25000+12000,
subtotal 75000, tax 8250, total 83250 IDR, QRIS.
Verifier on that extraction: all line checks ✓, sum=subtotal ✓,
75000+8250=83250 ✓ → **ACCEPT**, CSV row emitted.
Raw live (41.8s): merchant KOPI SENJA, items 38000/25000/12000, subtotal 75000, tax 8250, total 83250, QRIS, uncertain [] -> **ACCEPT** all checks pass.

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
Raw live (35.4s): WARUNG BU TINI, items 45000+30000, subtotal 75000, tax read as '10%', total 85200, uncertain [' unclear'], item name misread 'Nasl Ayam' -> verifier flag subtotal+tax != total -> **REVIEW**. Exactly the intended catch.

## Case 3 — chart (`examples/chart-cups.png`) and label (`examples/label-milk.png`)

Chart expected: Jan 320, Feb 410, Mar 385, Apr 520, May 610, Jun 575 →
6 numeric points → **ACCEPT**. Label expected: expiry 2027-01-05 →
verifier flags days-to-expiry (REVIEW inside 30 days; EXPIRED after).
Raw live chart (42.3s): Jan320 Feb410 Mar385 Apr520 May610 Jun575 exact -> **ACCEPT**. Label (27.3s): SUSU SEGAR SENJA expiry 2027-01-05, 1000ml, uncertain brand -> **REVIEW** expires in 11 days.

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
