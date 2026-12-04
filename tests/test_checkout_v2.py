"""Kiểm thử Bài 3 (checkout v2) và kiểm thử hồi quy so với v1."""
import json
import os
import random
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from task2.source import checkout_v1 as v1  # noqa: E402
from task3.source import checkout_v2 as v2  # noqa: E402

SCRIPT = os.path.join(ROOT, "task3", "source", "checkout_v2.py")
SAMPLE = os.path.join(ROOT, "task3", "input", "sample_v2.json")

INVALID = {"id": "X", "error": "INVALID_INPUT"}


def one(subtotal, eligible, shipping=30_000, **extra):
    return v2.process([{"id": "X", "subtotal": subtotal, "shipping": shipping, "eligible": eligible, **extra}])[0]


def ok(discount, shipping, total):
    return {"id": "X", "automatic_discount": discount, "voucher_discount": 0, "shipping": shipping, "total": total}


class TestEligibleRules(unittest.TestCase):
    # (subtotal, eligible, discount, shipping, total) - tính tay, shipping đầu vào = 30,000.
    CASES = [
        (1_300_000, 500_000, 0, 0, 1_300_000),          # eligible chưa qua ngưỡng, nhưng subtotal được miễn ship
        (1_300_000, 700_000, 56_000, 0, 1_244_000),     # 8% tính trên eligible
        (800_000, 600_000, 0, 30_000, 830_000),         # eligible đúng 600,000: chưa giảm
        (800_000, 600_001, 48_000, 30_000, 782_000),    # eligible vừa qua ngưỡng
        (2_000_000, 1_437_499, 114_999, 0, 1_885_001),  # ngay dưới trần
        (2_000_000, 1_437_500, 115_000, 0, 1_885_000),  # trần tính trên eligible
        (1_200_000, 0, 0, 0, 1_200_000),                # eligible = 0 hợp lệ; miễn ship theo subtotal
        (1_000_000, 0, 0, 30_000, 1_030_000),           # v1 sẽ giảm 80,000; v2 không giảm
        (0, 0, 0, 30_000, 30_000),
    ]

    def test_table(self):
        for subtotal, eligible, d, s, t in self.CASES:
            with self.subTest(subtotal=subtotal, eligible=eligible):
                self.assertEqual(one(subtotal, eligible), ok(d, s, t))

    def test_free_shipping_ignores_eligible(self):
        # Miễn phí giao hàng chỉ phụ thuộc subtotal, với mọi eligible.
        for eligible in (0, 1, 600_000, 1_199_999, 1_200_000):
            self.assertEqual(one(1_200_000, eligible)["shipping"], 0)
            self.assertEqual(one(1_199_999, min(eligible, 1_199_999))["shipping"], 30_000)


class TestEligibleValidation(unittest.TestCase):
    def test_missing_eligible(self):
        self.assertEqual(v2.process([{"id": "X", "subtotal": 1, "shipping": 1}]), [INVALID])

    def test_bad_eligible_values(self):
        for bad in [True, False, None, "5", 5.0, -1, [], {}, float("nan")]:
            with self.subTest(eligible=bad):
                self.assertEqual(one(100, bad), INVALID)

    def test_eligible_greater_than_subtotal(self):
        self.assertEqual(one(100, 101), INVALID)
        self.assertNotIn("error", one(100, 100))

    def test_eligible_valid_but_subtotal_invalid(self):
        self.assertEqual(one("100", 50), INVALID)
        self.assertEqual(one(-1, 0), INVALID)

    def test_v1_rules_still_validated(self):
        self.assertEqual(one(100, 50, shipping=True), INVALID)
        self.assertEqual(one(100, 50, shipping=float("nan")), INVALID)
        self.assertEqual(one(float("nan"), 0), INVALID)
        self.assertEqual(one(1_000_000_001, 0), INVALID)

    def test_mixed_batch_keeps_order_and_ids(self):
        out = v2.process([
            {"id": "A", "subtotal": 700_000, "shipping": 0, "eligible": 700_000},
            {"id": "B", "subtotal": 700_000, "shipping": 0},
            {"id": "C", "subtotal": 700_000, "shipping": 0, "eligible": 800_000},
            {"id": "A", "subtotal": 1, "shipping": 0, "eligible": 1},
            {"id": "D", "subtotal": 700_000, "shipping": 0, "eligible": 0, "extra": "ignored"},
        ])
        self.assertEqual([o["id"] for o in out], ["A", "B", "C", "A", "D"])
        self.assertEqual([o.get("error") for o in out], [None, "INVALID_INPUT", "INVALID_INPUT", "INVALID_INPUT", None])
        self.assertEqual(out[0]["automatic_discount"], 56_000)
        self.assertEqual(out[4]["automatic_discount"], 0)


class TestRegressionAgainstV1(unittest.TestCase):
    """Khi eligible = subtotal, v2 phải cho kết quả giống hệt v1."""

    BOUNDARIES = [0, 1, 599_999, 600_000, 600_001, 612_345, 1_199_999, 1_200_000,
                  1_437_499, 1_437_500, 1_437_501, 999_999_999, 1_000_000_000]

    def assert_same(self, items_v1):
        items_v2 = [{**x, "eligible": x["subtotal"]} for x in items_v1]
        self.assertEqual(v2.process(items_v2), v1.process(items_v1))

    def test_boundaries(self):
        self.assert_same([{"id": f"B{i}", "subtotal": s, "shipping": sh}
                          for i, (s, sh) in enumerate((s, sh) for s in self.BOUNDARIES for sh in (0, 30_000, 10**9))])

    def test_random(self):
        rng = random.Random(7)
        items = [{"id": f"R{i}", "subtotal": rng.choice([rng.randint(0, 2_000_000), rng.randint(0, 10**9)]),
                  "shipping": rng.randint(0, 200_000)} for i in range(20_000)]
        self.assert_same(items)

    def test_invalid_inputs_same(self):
        # Đầu vào lỗi ở subtotal/shipping/id vẫn lỗi như cũ.
        self.assert_same([
            {"id": "A", "subtotal": True, "shipping": 1},
            {"id": "B", "subtotal": 1, "shipping": 1.5},
            {"id": 3, "subtotal": 1, "shipping": 1},
            {"id": "D", "subtotal": 1, "shipping": 1},
            {"id": "D", "subtotal": 1, "shipping": 1},
        ])

    def test_sample_files_agree(self):
        with open(os.path.join(ROOT, "task2", "input", "sample_v1.json"), encoding="utf-8") as f:
            s1 = json.load(f)
        with open(SAMPLE, encoding="utf-8") as f:
            s2 = json.load(f)
        self.assertTrue(all(x["eligible"] == x["subtotal"] for x in s2))
        self.assertEqual(v2.process(s2), v1.process(s1))


    def test_custom_samples_match_v1(self):
        with open(os.path.join(ROOT, "task2", "input", "my_sample_v1.json"), encoding="utf-8") as f:
            items_v1 = json.load(f)
        with open(os.path.join(ROOT, "task3", "input", "my_sample_v2.json"), encoding="utf-8") as f:
            common_items_v2 = json.load(f)[:len(items_v1)]

        expected = []
        for row in items_v1:
            subtotal = row.get("subtotal")
            eligible = subtotal if type(subtotal) is int and 0 <= subtotal <= 1_000_000_000 else 0
            expected.append({**row, "eligible": eligible})

        self.assertEqual(common_items_v2, expected)
        self.assertEqual(v2.process(common_items_v2), v1.process(items_v1))


class TestCli(unittest.TestCase):
    def run_cli(self, args, stdin=None):
        return subprocess.run([sys.executable, SCRIPT, *args], input=stdin, capture_output=True,
                              text=True, encoding="utf-8")

    def test_sample_file(self):
        p = self.run_cli([SAMPLE])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout), [
            {"id": "S1", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30000},
            {"id": "S2", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30001},
            {"id": "S3", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 629999},
        ])

    def test_stdin(self):
        p = self.run_cli([], stdin='[{"id":"A","subtotal":1300000,"shipping":30000,"eligible":700000}]')
        self.assertEqual(json.loads(p.stdout),
                         [{"id": "A", "automatic_discount": 56000, "voucher_discount": 0, "shipping": 0, "total": 1244000}])

    def test_not_array(self):
        p = self.run_cli([], stdin='{"id":"A"}')
        self.assertEqual((p.returncode, p.stdout), (2, ""))
        self.assertTrue(p.stderr.strip())


if __name__ == "__main__":
    unittest.main()
