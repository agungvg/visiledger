"""Deterministic verification layer.

The vision model reads; this layer checks. A model answer is never written
to the ledger until arithmetic, dates and uncertainty pass here — and a
human confirms anything flagged. Fail-closed by design.
"""
from __future__ import annotations
import json, re
from datetime import date

TOL = 0.02  # currency rounding tolerance (relative handled below)

def _num(v):
    """Coerce model numeric strings ('38,000', 'Rp 83250') to float, else None."""
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        s = re.sub(r"[^0-9.\-]", "", v.replace(",", ""))
        try:
            return float(s) if s not in ("", "-", ".") else None
        except ValueError:
            return None
    return None

def _close(a: float, b: float) -> bool:
    return abs(a - b) <= max(TOL, 0.005 * max(abs(a), abs(b)))

def parse_model_json(raw: str) -> dict:
    """Extract the first JSON object from a model reply. Raises ValueError."""
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.M)
    start = raw.find("{")
    if start < 0:
        raise ValueError("no JSON object in model reply")
    depth = 0
    for i in range(start, len(raw)):
        if raw[i] == "{":
            depth += 1
        elif raw[i] == "}":
            depth -= 1
            if depth == 0:
                return json.loads(raw[start:i + 1])
    raise ValueError("unterminated JSON object in model reply")

def verify_receipt(d: dict, today: date | None = None) -> dict:
    """Return {verdict: ACCEPT|REVIEW|REJECT, checks:[...], flags:[...]}."""
    today = today or date.today()
    checks, flags = [], []

    items = d.get("items") or []
    line_sum = 0.0
    for it in items:
        qty, unit, amt = _num(it.get("qty")), _num(it.get("unit_price")), _num(it.get("amount"))
        if None not in (qty, unit, amt):
            ok = _close(qty * unit, amt)
            checks.append({"check": f"line:{it.get('name','?')}", "ok": ok,
                           "detail": f"{qty} x {unit} = {qty*unit:.2f} vs amount {amt}"})
            if not ok:
                flags.append(f"line math mismatch: {it.get('name')}")
        if amt is not None:
            line_sum += amt

    subtotal, tax, discount, total = (_num(d.get(k)) for k in ("subtotal", "tax", "discount", "total"))
    if items and subtotal is not None:
        ok = _close(line_sum, subtotal)
        checks.append({"check": "items_sum_vs_subtotal", "ok": ok,
                       "detail": f"sum(items)={line_sum:.2f} vs subtotal={subtotal}"})
        if not ok:
            flags.append("items do not add up to subtotal")
    if subtotal is not None and total is not None:
        expected = subtotal + (tax or 0) - (discount or 0)
        ok = _close(expected, total)
        checks.append({"check": "subtotal_tax_discount_vs_total", "ok": ok,
                       "detail": f"{subtotal} + {tax or 0} - {discount or 0} = {expected:.2f} vs total={total}"})
        if not ok:
            flags.append("subtotal+tax-discount != total (possible misread digit)")

    if total is None:
        flags.append("total missing/unreadable")
    if not d.get("merchant"):
        flags.append("merchant missing/unreadable")
    if d.get("date"):
        try:
            y, m, dd = map(int, str(d["date"]).split("-"))
            dt = date(y, m, dd)
            if dt > today:
                flags.append(f"date {dt} is in the future")
            checks.append({"check": "date_parse", "ok": True, "detail": str(dt)})
        except Exception:
            flags.append(f"unparseable date: {d['date']!r}")
    else:
        flags.append("date missing/unreadable")

    for f in d.get("uncertain_fields") or []:
        flags.append(f"model uncertain: {f}")

    hard = [c for c in checks if not c["ok"]]
    if total is None or (hard and len(hard) >= 2):
        verdict = "REJECT"      # do not book; re-photograph
    elif flags:
        verdict = "REVIEW"      # human confirms before booking
    else:
        verdict = "ACCEPT"
    return {"verdict": verdict, "checks": checks, "flags": flags}

def verify_chart(d: dict) -> dict:
    flags = [f"model uncertain: {f}" for f in (d.get("uncertain_fields") or [])]
    series = d.get("series") or []
    if not series:
        flags.append("no data series read")
    for s in series:
        if _num(s.get("value")) is None:
            flags.append(f"non-numeric value for {s.get('label')!r}")
    verdict = "REJECT" if not series else ("REVIEW" if flags else "ACCEPT")
    return {"verdict": verdict, "checks": [{"check": "series_count", "ok": bool(series),
            "detail": str(len(series))}], "flags": flags}

def verify_label(d: dict, today: date | None = None) -> dict:
    today = today or date.today()
    flags = [f"model uncertain: {f}" for f in (d.get("uncertain_fields") or [])]
    checks = []
    exp = d.get("expiry_date")
    if exp:
        try:
            y, m, dd = map(int, str(exp).split("-"))
            dt = date(y, m, dd)
            days = (dt - today).days
            checks.append({"check": "expiry", "ok": days >= 0,
                           "detail": f"expires {dt} ({days} days)"})
            if days < 0:
                flags.append("EXPIRED")
            elif days <= 30:
                flags.append(f"expires within {days} days")
        except Exception:
            flags.append(f"unparseable expiry_date: {exp!r}")
    else:
        flags.append("expiry date missing/unreadable — do not assume safe")
    verdict = "REVIEW" if flags else "ACCEPT"
    return {"verdict": verdict, "checks": checks, "flags": flags}

VERIFIERS = {"receipt": verify_receipt, "chart": verify_chart, "label": verify_label}
