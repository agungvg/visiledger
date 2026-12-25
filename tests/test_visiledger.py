import sys, unittest
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from visiledger.verify import parse_model_json, verify_receipt, verify_chart, verify_label
from visiledger.agent import analyse, ledger_csv
from visiledger.mcp_server import handle

GOOD = {"merchant": "Kopi Senja", "date": "2026-12-20", "currency": "IDR",
        "items": [{"name": "Kopi Susu", "qty": 2, "unit_price": 19000, "amount": 38000},
                  {"name": "Roti Bakar", "qty": 1, "unit_price": 25000, "amount": 25000},
                  {"name": "Air Mineral", "qty": 1, "unit_price": 12000, "amount": 12000}],
        "subtotal": 75000, "tax": 8250, "discount": None, "total": 83250,
        "payment_method": "QRIS", "uncertain_fields": []}

class TestVerify(unittest.TestCase):
    def test_good_receipt_accepts(self):
        r = verify_receipt(GOOD, today=date(2026, 12, 25))
        self.assertEqual(r["verdict"], "ACCEPT", r)

    def test_wrong_printed_total_flagged(self):
        bad = dict(GOOD, subtotal=75000, tax=7500, total=85200,
                   items=[{"name": "Nasi Ayam", "qty": 1, "unit_price": 45000, "amount": 45000},
                          {"name": "Es Teh", "qty": 1, "unit_price": 30000, "amount": 30000}])
        r = verify_receipt(bad, today=date(2026, 12, 25))
        self.assertIn(r["verdict"], ("REVIEW", "REJECT"))
        self.assertTrue(any("total" in f for f in r["flags"]), r)

    def test_missing_total_rejects(self):
        r = verify_receipt(dict(GOOD, total=None), today=date(2026, 12, 25))
        self.assertEqual(r["verdict"], "REJECT")

    def test_uncertain_field_reviews(self):
        r = verify_receipt(dict(GOOD, uncertain_fields=["date"]), today=date(2026, 12, 25))
        self.assertEqual(r["verdict"], "REVIEW")

    def test_future_date_flagged(self):
        r = verify_receipt(dict(GOOD, date="2027-12-20"), today=date(2026, 12, 25))
        self.assertTrue(any("future" in f for f in r["flags"]))

    def test_parse_fenced_json(self):
        self.assertEqual(parse_model_json('```json\n{"a": 1}\n```'), {"a": 1})
        self.assertEqual(parse_model_json('here: {"a": {"b": 2}} done'), {"a": {"b": 2}})
        with self.assertRaises(ValueError):
            parse_model_json("no json here")

    def test_chart_and_label(self):
        self.assertEqual(verify_chart({"series": [{"label": "Jan", "value": 320}],
                                       "uncertain_fields": []})["verdict"], "ACCEPT")
        self.assertEqual(verify_chart({"series": [], "uncertain_fields": []})["verdict"], "REJECT")
        expired = verify_label({"expiry_date": "2026-01-01", "uncertain_fields": []},
                               today=date(2026, 12, 25))
        self.assertTrue(any("EXPIRED" in f for f in expired["flags"]))
        missing = verify_label({"expiry_date": None, "uncertain_fields": []},
                               today=date(2026, 12, 25))
        self.assertEqual(missing["verdict"], "REVIEW")  # never assume safe

    def test_replay_adapter_is_labeled(self):
        import tempfile, json
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write(json.dumps(GOOD)); p = f.name
        r = analyse("examples/receipt-clear.png", "receipt", "replay", p)
        self.assertIn("replay", r["source"])
        self.assertIn("not a live run", r["source"])
        self.assertIn("83250", ledger_csv(r))

    def test_mcp_tools_list(self):
        r = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        names = [t["name"] for t in r["result"]["tools"]]
        self.assertEqual(names, ["analyse_receipt", "analyse_chart", "analyse_label", "ask_screen"])

if __name__ == "__main__":
    unittest.main()
