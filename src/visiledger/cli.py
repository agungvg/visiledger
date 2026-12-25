import argparse, json, sys
from .agent import analyse, ledger_csv

def main(argv=None):
    ap = argparse.ArgumentParser(prog="visiledger",
        description="Photo receipt/chart/label -> VisionPsy2 extraction -> deterministic verification -> ledger row")
    ap.add_argument("image")
    ap.add_argument("--kind", default="receipt", choices=["receipt", "chart", "label", "screen"])
    ap.add_argument("--question", help="for --kind screen")
    ap.add_argument("--adapter", default="qvac", choices=["qvac", "replay"])
    ap.add_argument("--replay-file")
    ap.add_argument("--csv", action="store_true", help="also print ledger CSV (receipt only)")
    ap.add_argument("--confirm", action="store_true",
                    help="human confirms a REVIEW verdict so the CSV row may be booked")
    a = ap.parse_args(argv)
    r = analyse(a.image, a.kind, a.adapter, a.replay_file, a.question)
    print(json.dumps(r, indent=2, ensure_ascii=False))
    v = r["verification"]["verdict"]
    if a.csv and a.kind == "receipt":
        if v == "ACCEPT" or (v == "REVIEW" and a.confirm):
            print("\n--- ledger.csv ---"); print(ledger_csv(r))
        else:
            print(f"\n[guardrail] verdict={v}: CSV withheld. "
                  + ("Re-run with --confirm after human review." if v == "REVIEW"
                     else "Re-photograph; do not book."), file=sys.stderr)
    return 0 if v != "REJECT" else 3

if __name__ == "__main__":
    raise SystemExit(main())
