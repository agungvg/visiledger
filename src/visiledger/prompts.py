"""Prompt builders. Image always goes before text (VisionPsy2 requirement),
thinking disabled, greedy decoding — matching Tether's evaluation settings."""

RECEIPT_SCHEMA = {
    "merchant": "string or null",
    "date": "YYYY-MM-DD or null",
    "currency": "ISO code or null",
    "items": [{"name": "string", "qty": "number", "unit_price": "number", "amount": "number"}],
    "subtotal": "number or null",
    "tax": "number or null",
    "discount": "number or null",
    "total": "number or null",
    "payment_method": "string or null",
    "uncertain_fields": ["field names you could not read clearly"],
}

CHART_SCHEMA = {
    "title": "string or null",
    "x_axis": "string or null",
    "y_axis": "string or null",
    "series": [{"label": "string", "value": "number"}],
    "trend": "one sentence",
    "uncertain_fields": ["labels/values you could not read clearly"],
}

LABEL_SCHEMA = {
    "product": "string or null",
    "brand": "string or null",
    "expiry_date": "YYYY-MM-DD or null",
    "net_weight": "string or null",
    "warnings": ["string"],
    "uncertain_fields": ["field names you could not read clearly"],
}

GUARDRAIL = (
    "Read ONLY what is visible in the image. Never invent a value. "
    "If a field is blurry, cut off, or ambiguous, set it to null and list it in uncertain_fields. "
    "Numbers must be plain numbers without thousand separators or currency symbols. "
    "Reply with a single JSON object and nothing else — no markdown fences, no explanation."
)

def receipt_prompt() -> str:
    import json
    return ("Extract this receipt/invoice into JSON with exactly this shape:\n"
            + json.dumps(RECEIPT_SCHEMA, indent=1) + "\n" + GUARDRAIL)

def chart_prompt() -> str:
    import json
    return ("Read this chart into JSON with exactly this shape:\n"
            + json.dumps(CHART_SCHEMA, indent=1) + "\n" + GUARDRAIL)

def label_prompt() -> str:
    import json
    return ("Read this product label into JSON with exactly this shape:\n"
            + json.dumps(LABEL_SCHEMA, indent=1) + "\n" + GUARDRAIL)

def screen_prompt(question: str) -> str:
    return (f"Look at this screenshot/document and answer: {question}\n"
            "Quote the exact visible text that supports your answer. "
            "If it is not visible, say NOT_VISIBLE instead of guessing.")

PROMPTS = {"receipt": receipt_prompt, "chart": chart_prompt, "label": label_prompt}
