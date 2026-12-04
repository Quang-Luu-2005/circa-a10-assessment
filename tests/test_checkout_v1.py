"""Kiểm thử Bài 2 (checkout v1)."""
import json
import os
import random
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from task2.source import checkout_v1 as v1  # noqa: E402

SCRIPT = os.path.join(ROOT, "task2", "source", "checkout_v1.py")
SAMPLE = os.path.join(ROOT, "task2", "input", "sample_v1.json")


def one(subtotal, shipping=30_000, **extra):
    return v1.process([{"id": "X", "subtotal": subtotal, "shipping": shipping, **extra}])[0]


def ok(discount, shipping, total):
    return {"id": "X", "automatic_discount": discount, "voucher_discount": 0, "shipping": shipping, "total": total}


INVALID = {"id": "X", "error": "INVALID_INPUT"}


class TestRules(unittest.TestCase):
    # (subtotal, shipping, discount mong đợi, shipping mong đợi, total mong đợi) - tính tay.
    CASES = [
        (0, 30_000, 0, 30_000, 30_000),
        (1, 30_000, 0, 30_000, 30_001),
        (599_999, 30_000, 0, 30_000, 629_999),
        (600_000, 30_000, 0, 30_000, 630_000),               # đúng ngưỡng: chưa giảm (cần > 600,000)
        (600_001, 30_000, 48_000, 30_000, 582_001),          # 48,000.08 -> 48,000
        (612_345, 30_000, 48_987, 30_000, 593_358),          # 48,987.6 -> làm tròn xuống 48,987
        (1_199_999, 30_000, 95_999, 30_000, 1_134_000),      # chưa miễn phí giao hàng
        (1_200_000, 30_000, 96_000, 0, 1_104_000),           # đúng ngưỡng: miễn phí giao hàng
        (1_437_499, 30_000, 114_999, 0, 1_322_500),          # ngay dưới trần
        (1_437_500, 30_000, 115_000, 0, 1_322_500),          # chạm trần
        (1_437_501, 30_000, 115_000, 0, 1_322_501),          # vượt trần -> giữ 115,000
        (1_000_000_000, 1_000_000_000, 115_000, 0, 999_885_000),
        (700_000, 0, 56_000, 0, 644_000),                    # shipping = 0 hợp lệ
        (500_000, 1_000_000_000, 0, 1_000_000_000, 1_000_500_000),  # giảm không áp lên phí giao hàng
    ]

    def test_table(self):
        for subtotal, shipping, d, s, t in self.CASES:
            with self.subTest(subtotal=subtotal, shipping=shipping):
                self.assertEqual(one(subtotal, shipping), ok(d, s, t))

    def test_free_shipping_uses_subtotal_before_discount(self):
        # 1,250,000 - 100,000 = 1,150,000 < 1,200,000 nhưng vẫn miễn phí vì xét trước giảm.
        self.assertEqual(one(1_250_000), ok(100_000, 0, 1_150_000))

    def test_integer_floor_matches_exact_math(self):
        from fractions import Fraction
        for subtotal in list(range(600_001, 600_200)) + [10**9, 999_999_999, 1_437_499]:
            exact = Fraction(subtotal * 8, 100)
            self.assertEqual(v1.automatic_discount(subtotal), min(int(exact), 115_000))


class TestValidation(unittest.TestCase):
    BAD_VALUES = [
        True, False, None, "100", "", 1.0, 100.5, -1, 1_000_000_001, [], {}, 1e3, float("nan"),
    ]

    def test_bad_subtotal(self):
        for bad in self.BAD_VALUES:
            with self.subTest(subtotal=bad):
                self.assertEqual(one(bad), INVALID)

    def test_bad_shipping(self):
        for bad in self.BAD_VALUES:
            with self.subTest(shipping=bad):
                self.assertEqual(one(1000, bad), INVALID)

    def test_missing_fields(self):
        self.assertEqual(v1.process([{"id": "X", "shipping": 1}]), [INVALID])
        self.assertEqual(v1.process([{"id": "X", "subtotal": 1}]), [INVALID])

    def test_bounds_are_inclusive(self):
        self.assertNotIn("error", one(0, 0))
        self.assertNotIn("error", one(1_000_000_000, 1_000_000_000))

    def test_extra_fields_ignored(self):
        self.assertEqual(one(0, 1, voucher="ABC", note=None), ok(0, 1, 1))

    def test_bad_ids(self):
        out = v1.process([
            {"subtotal": 1, "shipping": 1},               # thiếu id
            {"id": 7, "subtotal": 1, "shipping": 1},      # id không phải chuỗi
            {"id": "", "subtotal": 1, "shipping": 1},     # chuỗi rỗng
            "not an object",
        ])
        self.assertEqual(out, [
            {"id": None, "error": "INVALID_INPUT"},
            {"id": 7, "error": "INVALID_INPUT"},
            {"id": "", "error": "INVALID_INPUT"},
            {"id": None, "error": "INVALID_INPUT"},
        ])

    def test_duplicate_id_keeps_first(self):
        out = v1.process([
            {"id": "A", "subtotal": 1, "shipping": 1},
            {"id": "A", "subtotal": 2, "shipping": 2},
        ])
        self.assertEqual(out[0]["total"], 2)
        self.assertEqual(out[1], {"id": "A", "error": "INVALID_INPUT"})

    def test_one_bad_item_does_not_stop_others(self):
        out = v1.process([
            {"id": "A", "subtotal": 1, "shipping": 1},
            {"id": "B", "subtotal": "x", "shipping": 1},
            {"id": "C", "subtotal": 2, "shipping": 2},
        ])
        self.assertEqual([o["id"] for o in out], ["A", "B", "C"])
        self.assertEqual([("error" in o) for o in out], [False, True, False])


class TestProperties(unittest.TestCase):
    def test_random_invariants(self):
        rng = random.Random(42)
        for _ in range(20_000):
            subtotal = rng.choice([rng.randint(0, 2_000_000), rng.randint(0, 10**9)])
            shipping = rng.randint(0, 100_000)
            r = one(subtotal, shipping)
            self.assertTrue(0 <= r["automatic_discount"] <= 115_000)
            self.assertLessEqual(r["automatic_discount"] * 100, subtotal * 8)
            self.assertEqual(r["automatic_discount"] > 0, subtotal > 600_000)
            self.assertEqual(r["shipping"], 0 if subtotal >= 1_200_000 else shipping)
            self.assertEqual(r["total"], subtotal - r["automatic_discount"] + r["shipping"])
            self.assertGreaterEqual(r["total"], 0)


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

    def test_stdin_same_as_file(self):
        with open(SAMPLE, encoding="utf-8") as f:
            p = self.run_cli([], stdin=f.read())
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout), json.loads(self.run_cli([SAMPLE]).stdout))

    def test_empty_array(self):
        p = self.run_cli([], stdin="[]")
        self.assertEqual((p.returncode, json.loads(p.stdout)), (0, []))

    def test_not_array_or_bad_json(self):
        for text in ['{"id": "A"}', "not json", ""]:
            with self.subTest(text=text):
                p = self.run_cli([], stdin=text)
                self.assertEqual(p.returncode, 2)
                self.assertEqual(p.stdout, "")
                self.assertTrue(p.stderr.strip())


if __name__ == "__main__":
    unittest.main()
