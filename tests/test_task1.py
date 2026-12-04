"""Kiểm thử Bài 1. Chạy: python -m unittest discover -s tests -v (từ thư mục submission/)."""
import csv
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from run_all import run_task1_notebook  # noqa: E402

process = run_task1_notebook(definitions_only=True)["process"]

ORDERS = os.path.join(ROOT, "task1", "input", "orders.csv")
OUTPUT = os.path.join(ROOT, "task1", "output")


def run_on_text(text):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "orders.csv")
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        return process(path)


HEADER = "order_id,customer_id,status,amount,currency\n"


class TestRules(unittest.TestCase):
    """Quy tắc và thứ tự ưu tiên lý do, kiểm tra trên CSV nhỏ tự tạo."""

    def test_zero_amount_is_valid(self):
        clean, excluded, summary = run_on_text(HEADER + "A,C1,COMPLETED,0,VND\n")
        self.assertEqual(clean, [{"order_id": "A", "customer_id": "C1", "revenue_vnd": 0}])
        self.assertEqual(excluded, [])
        self.assertEqual(summary["revenue_by_customer"], {"C1": 0})

    def test_usd_conversion(self):
        clean, _, _ = run_on_text(HEADER + "A,C1,COMPLETED,3,USD\n")
        self.assertEqual(clean[0]["revenue_vnd"], 75_000)

    def test_row_numbers_start_at_2(self):
        _, excluded, _ = run_on_text(HEADER + "A,C1,PENDING,1,VND\nB,C1,COMPLETED,1,VND\nA,C1,PENDING,1,VND\n")
        self.assertEqual([(e["row"], e["reason"]) for e in excluded], [(2, "STATUS"), (4, "DUPLICATE")])

    def test_duplicate_beats_everything(self):
        # Dòng trùng có đủ mọi lỗi khác vẫn phải là DUPLICATE.
        _, excluded, _ = run_on_text(HEADER + "A,C1,COMPLETED,1,VND\nA,C1,PENDING,,EUR\n")
        self.assertEqual(excluded[0]["reason"], "DUPLICATE")

    def test_duplicate_of_excluded_first_row(self):
        # Dòng đầu bị loại vì lý do khác thì dòng sau vẫn là DUPLICATE, không được "thế chỗ".
        clean, excluded, _ = run_on_text(HEADER + "A,C1,COMPLETED,,VND\nA,C1,COMPLETED,5,VND\n")
        self.assertEqual(clean, [])
        self.assertEqual([e["reason"] for e in excluded], ["MISSING_AMOUNT", "DUPLICATE"])

    def test_status_beats_amount_and_currency(self):
        _, excluded, _ = run_on_text(HEADER + "A,C1,CANCELLED,-5,EUR\nB,C1,REFUNDED,,VND\n")
        self.assertEqual([e["reason"] for e in excluded], ["STATUS", "STATUS"])

    def test_missing_beats_currency(self):
        _, excluded, _ = run_on_text(HEADER + "A,C1,COMPLETED,,EUR\n")
        self.assertEqual(excluded[0]["reason"], "MISSING_AMOUNT")

    def test_negative_beats_currency(self):
        _, excluded, _ = run_on_text(HEADER + "A,C1,COMPLETED,-1,EUR\n")
        self.assertEqual(excluded[0]["reason"], "NEGATIVE_AMOUNT")

    def test_unsupported_currency(self):
        _, excluded, _ = run_on_text(HEADER + "A,C1,COMPLETED,10,EUR\nB,C1,COMPLETED,10,\n")
        self.assertEqual([e["reason"] for e in excluded], ["CURRENCY", "CURRENCY"])

    def test_status_is_exact(self):
        _, excluded, _ = run_on_text(HEADER + "A,C1,completed,10,VND\n")
        self.assertEqual(excluded[0]["reason"], "STATUS")

    def test_non_integer_amount_fails_loudly(self):
        with self.assertRaisesRegex(ValueError, "Dòng 2"):
            run_on_text(HEADER + "A,C1,COMPLETED,12.5,VND\n")

    def test_customer_without_valid_order_not_in_summary(self):
        _, _, summary = run_on_text(HEADER + "A,C1,PENDING,10,VND\nB,C2,COMPLETED,10,VND\n")
        self.assertEqual(summary["revenue_by_customer"], {"C2": 10})


class TestRealData(unittest.TestCase):
    """Đối chiếu trên orders.csv của đề."""

    @classmethod
    def setUpClass(cls):
        cls.clean, cls.excluded, cls.summary = process(ORDERS)
        with open(ORDERS, encoding="utf-8") as f:
            cls.raw = list(csv.DictReader(f))

    def test_every_row_accounted_once(self):
        self.assertEqual(len(self.clean) + len(self.excluded), len(self.raw))
        excluded_rows = [e["row"] for e in self.excluded]
        self.assertEqual(len(excluded_rows), len(set(excluded_rows)))  # không dòng nào bị loại hai lần
        # Các dòng không bị loại, theo đúng thứ tự, chính là các đơn trong clean.csv.
        kept = [r["order_id"] for i, r in enumerate(self.raw, start=2) if i not in set(excluded_rows)]
        self.assertEqual(kept, [c["order_id"] for c in self.clean])

    def test_excluded_rows_point_at_right_order(self):
        for e in self.excluded:
            self.assertEqual(self.raw[e["row"] - 2]["order_id"], e["order_id"])

    def test_duplicates_have_earlier_occurrence(self):
        for e in self.excluded:
            if e["reason"] == "DUPLICATE":
                earlier = [r["order_id"] for r in self.raw[: e["row"] - 2]]
                self.assertIn(e["order_id"], earlier)

    def test_clean_ids_unique(self):
        ids = [c["order_id"] for c in self.clean]
        self.assertEqual(len(ids), len(set(ids)))

    def test_totals_consistent(self):
        total = sum(c["revenue_vnd"] for c in self.clean)
        self.assertEqual(total, self.summary["revenue_vnd"])
        self.assertEqual(total, sum(self.summary["revenue_by_customer"].values()))
        self.assertEqual(self.summary["valid_orders"], len(self.clean))

    def test_against_hand_listed_valid_orders(self):
        # Liệt kê thủ công từ orders.csv: các đơn COMPLETED, lần xuất hiện đầu, có tiền >= 0, VND/USD.
        expected = {
            "O025": 370000, "O038": 190000, "O013": 860000, "O002": 740000, "O042": 920000,
            "O036": 430000, "O043": 870000, "O006": 30 * 25000, "O044": 680000, "O020": 530000,
            "O001": 190000, "O037": 510000, "O014": 570000, "O007": 640000, "O026": 910000,
            "O032": 960000, "O031": 270000, "O030": 0, "O008": 180000, "O019": 440000,
        }
        self.assertEqual({c["order_id"]: c["revenue_vnd"] for c in self.clean}, expected)
        self.assertEqual(self.summary["revenue_vnd"], 11_010_000)

    def test_expected_exclusions(self):
        special = {(e["row"], e["order_id"], e["reason"]) for e in self.excluded if e["reason"] != "STATUS"}
        self.assertEqual(special, {
            (24, "O002", "DUPLICATE"), (34, "O001", "DUPLICATE"), (35, "O012", "MISSING_AMOUNT"),
            (36, "O024", "CURRENCY"), (40, "O012", "DUPLICATE"), (41, "O006", "DUPLICATE"),
            (45, "O018", "NEGATIVE_AMOUNT"), (50, "O030", "DUPLICATE"),
        })
        self.assertEqual(sum(e["reason"] == "STATUS" for e in self.excluded), 22)

    def test_top_customer(self):
        by = self.summary["revenue_by_customer"]
        self.assertEqual(max(by, key=by.get), "C07")
        self.assertEqual(by["C07"] - by["C01"], 10_000)

    def test_bridge_reproduces_draft_number(self):
        # Báo cáo nháp = cộng thẳng mọi amount có giá trị. Cầu nối trong REPORT.md phải khớp.
        draft = sum(int(r["amount"]) for r in self.raw if r["amount"].strip())
        self.assertEqual(draft, 23_420_160)
        self.assertEqual(draft - 930_030 - 12_230_000 + 100 - 200 + 749_970, self.summary["revenue_vnd"])

    def test_submitted_files_match_program(self):
        # Các file nộp trong task1/output phải đúng là kết quả hiện tại của chương trình.
        with open(os.path.join(OUTPUT, "summary.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f), self.summary)
        with open(os.path.join(OUTPUT, "clean.csv"), encoding="utf-8") as f:
            rows = [{**r, "revenue_vnd": int(r["revenue_vnd"])} for r in csv.DictReader(f)]
        self.assertEqual(rows, self.clean)
        with open(os.path.join(OUTPUT, "excluded.csv"), encoding="utf-8") as f:
            rows = [{**r, "row": int(r["row"])} for r in csv.DictReader(f)]
        self.assertEqual(rows, self.excluded)


if __name__ == "__main__":
    unittest.main()
