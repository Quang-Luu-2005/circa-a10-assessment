"""Bài 2 - Tính thanh toán, phiên bản v1.

Cách chạy:
    python task2/source/checkout_v1.py task2/input/sample_v1.json
    python task2/source/checkout_v1.py < task2/input/sample_v1.json

Đầu vào: mảng JSON, mỗi phần tử {id, subtotal, shipping}.
Đầu ra (stdout): mảng JSON cùng thứ tự, mỗi phần tử
    {id, automatic_discount, voucher_discount, shipping, total}
hoặc {id, error: "INVALID_INPUT"} nếu phần tử đó không hợp lệ.
Nếu toàn bộ đầu vào không phải JSON hoặc không phải mảng: ghi lỗi ra stderr, exit code 2.
"""
import json
import sys

MIN_AMOUNT = 0
MAX_AMOUNT = 1_000_000_000

DISCOUNT_THRESHOLD = 600_000      # giảm khi subtotal > ngưỡng (lớn hơn hẳn)
DISCOUNT_PERCENT = 8              # 8%, làm tròn xuống
DISCOUNT_CAP = 115_000
FREE_SHIPPING_THRESHOLD = 1_200_000  # miễn phí giao hàng khi subtotal >= ngưỡng (trước giảm)

INVALID_INPUT = "INVALID_INPUT"


def is_valid_amount(value):
    # type(...) is int: loại bool (bool là lớp con của int trong Python), float (kể cả 1.0), str, None.
    return type(value) is int and MIN_AMOUNT <= value <= MAX_AMOUNT


def automatic_discount(subtotal):
    if subtotal <= DISCOUNT_THRESHOLD:
        return 0
    # Số học nguyên để làm tròn xuống chính xác, tránh sai số của float (vd int(x * 0.08)).
    return min(subtotal * DISCOUNT_PERCENT // 100, DISCOUNT_CAP)


def compute(subtotal, shipping):
    """Tính cho một đơn đã hợp lệ."""
    discount = automatic_discount(subtotal)
    voucher = 0  # không áp dụng voucher
    final_shipping = 0 if subtotal >= FREE_SHIPPING_THRESHOLD else shipping
    return {
        "automatic_discount": discount,
        "voucher_discount": voucher,
        "shipping": final_shipping,
        "total": subtotal - discount - voucher + final_shipping,
    }


def process(items):
    """Xử lý mọi phần tử; một phần tử lỗi không làm dừng các phần tử khác."""
    results = []
    seen_ids = set()
    for item in items:
        if not isinstance(item, dict):
            results.append({"id": None, "error": INVALID_INPUT})
            continue
        order_id = item.get("id")
        id_ok = isinstance(order_id, str) and order_id != "" and order_id not in seen_ids
        if isinstance(order_id, str):
            seen_ids.add(order_id)
        subtotal, shipping = item.get("subtotal"), item.get("shipping")
        if not (id_ok and is_valid_amount(subtotal) and is_valid_amount(shipping)):
            results.append({"id": order_id, "error": INVALID_INPUT})
            continue
        results.append({"id": order_id, **compute(subtotal, shipping)})
    return results


def main(argv):
    try:
        if len(argv) > 1:
            with open(argv[1], encoding="utf-8") as f:
                items = json.load(f)
        else:
            items = json.load(sys.stdin)
    except (OSError, ValueError) as e:
        print(f"Không đọc được đầu vào JSON: {e}", file=sys.stderr)
        return 2
    if not isinstance(items, list):
        print("Đầu vào phải là một mảng JSON.", file=sys.stderr)
        return 2
    print(json.dumps(process(items), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
