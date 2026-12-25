# VisiLedger — pitch

**One line:** an on-device agent that reads receipts and charts with
VisionPsy2-850M and refuses to book numbers that don't add up.

**Problem.** Indonesian micro-businesses run on paper receipts. Cloud OCR
exposes financial photos; manual entry is slow; a raw VLM can misread a
digit (8→3) and nobody notices until the books don't balance.

**Insight.** VisionPsy2-850M is strong exactly here (DocVQA 95.6, ChartQA
81.2 per Tether) and small enough for a phone/laptop — but extraction is
only half an agent. The other half is knowing when *not* to trust it.
VisiLedger pairs the model with a deterministic verifier: line-item math,
subtotal+tax−discount vs total, date/expiry sanity, and the model's own
uncertainty list. ACCEPT books to CSV; REVIEW waits for a human; REJECT
asks for a new photo. Fail-closed, every time.

**Why VisionPsy2 is load-bearing (25-pt criterion).** Remove the model and
there is no product: it does all reading — merchant, items, prices, chart
series, expiry dates — from pixels, locally, in one greedy pass. The
verifier never sees the image; it only audits the model's JSON.

**Demo (≤2 min).** Clear receipt → ACCEPT + CSV row. Tricky receipt
(faded, rotated, printed total arithmetically wrong) → flagged, CSV
withheld. Chart → series values. Edit a total in the web demo → verdict
flips live.

**Reproducibility.** One download script (public GGUF, ~578 MB), one npm
install (QVAC SDK 0.24.0), stdlib-only Python, unit tests, synthetic
examples anyone can regenerate (`scripts/make_examples.py`), MCP server
for agent integration.

**Honest limits.** Handwriting, crumpled thermal paper and multi-page
invoices are untested; ctx is lowered to 8192 on laptops; the model can
still misread in ways arithmetic can't catch (wrong merchant name) — which
is why REVIEW exists. Feedback for QVAC Research is in RESULTS.md.
