"""Minimal MCP server (stdio, JSON-RPC 2.0, no dependencies).

Tools: analyse_receipt, analyse_chart, analyse_label, ask_screen.
Every tool returns extraction + deterministic verification verdict; the
calling agent must not book a REVIEW/REJECT row without a human.
"""
import json, sys
from .agent import analyse

TOOLS = [
    {"name": "analyse_receipt", "description": "Extract a receipt/invoice photo with VisionPsy2-850M and verify its arithmetic. Returns data + verdict ACCEPT/REVIEW/REJECT.",
     "inputSchema": {"type": "object", "properties": {"image": {"type": "string"}}, "required": ["image"]}},
    {"name": "analyse_chart", "description": "Read a chart image into series values with VisionPsy2-850M and verify numeric sanity.",
     "inputSchema": {"type": "object", "properties": {"image": {"type": "string"}}, "required": ["image"]}},
    {"name": "analyse_label", "description": "Read a product label (expiry, weight, warnings) with VisionPsy2-850M; flags expired/near-expiry.",
     "inputSchema": {"type": "object", "properties": {"image": {"type": "string"}}, "required": ["image"]}},
    {"name": "ask_screen", "description": "Ask a question about a screenshot/document image; model must quote visible text or say NOT_VISIBLE.",
     "inputSchema": {"type": "object", "properties": {"image": {"type": "string"}, "question": {"type": "string"}}, "required": ["image", "question"]}},
]
KIND = {"analyse_receipt": "receipt", "analyse_chart": "chart",
        "analyse_label": "label", "ask_screen": "screen"}

def handle(req: dict) -> dict | None:
    method, rid = req.get("method"), req.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
            "serverInfo": {"name": "visiledger", "version": "0.1.0"}}}
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        p = req.get("params") or {}
        name, args = p.get("name"), p.get("arguments") or {}
        try:
            r = analyse(args["image"], KIND[name], question=args.get("question"))
            text = json.dumps(r, ensure_ascii=False)
            return {"jsonrpc": "2.0", "id": rid,
                    "result": {"content": [{"type": "text", "text": text}], "isError": False}}
        except Exception as e:
            return {"jsonrpc": "2.0", "id": rid,
                    "result": {"content": [{"type": "text", "text": f"error: {e}"}], "isError": True}}
    return {"jsonrpc": "2.0", "id": rid,
            "error": {"code": -32601, "message": f"method not found: {method}"}}

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        resp = handle(json.loads(line))
        if resp is not None:
            print(json.dumps(resp), flush=True)

if __name__ == "__main__":
    main()
