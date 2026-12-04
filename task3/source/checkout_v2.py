"""Bài 3 - Tính thanh toán, phiên bản v2 (thêm trường eligible).

Cách chạy:
    python task3/source/checkout_v2.py task3/input/sample_v2.json
    python task3/source/checkout_v2.py < task3/input/sample_v2.json

Khác v1:
  - Đầu vào bắt buộc có eligible: số nguyên, 0 <= eligible <= subtotal.
  - Điều kiện giảm (> 600,000), mức 8% và trần 115,000 tính trên eligible.
  - Miễn phí giao hàng (>= 1,200,000) và total vẫn tính trên subtotal đầy đủ.

Đầu vào: mảng JSON, mỗi phần tử {id, subtotal, shipping, eligible}.
Đầu ra (stdout): mảng JSON cùng thứ tự, mỗi phần tử
    {id, automatic_discount, voucher_discount, shipping, total}
hoặc {id, error: "INVALID_INPUT"} nếu phần tử đó không hợp lệ.
Nếu toàn bộ đầu vào không phải JSON hoặc không phải mảng: ghi lỗi ra stderr, exit code 2.
"""
import json
import sys

# Hằng số
MIN_AMOUNT = 0
MAX_AMOUNT = 1_000_000_000

DISCOUNT_THRESHOLD = 600_000      # giảm khi eligible > ngưỡng (lớn hơn hẳn)
DISCOUNT_PERCENT = 8              # 8% của eligible, làm tròn xuống
DISCOUNT_CAP = 115_000            # trần tổng giảm (voucher = 0 nên đây cũng là trần kết hợp)
FREE_SHIPPING_THRESHOLD = 1_200_000  # miễn phí giao hàng khi subtotal >= ngưỡng (trước giảm)

VOUCHER_DISCOUNT = 0
INVALID_INPUT = "INVALID_INPUT"


# Hàm hỗ trợ
def parse_input_integer(token):
    try:
        return int(token)
    except ValueError:
        # Bộ đọc JSON chỉ chuyển các token số nguyên hợp lệ vào đây.
        # Dùng None khi token vượt giới hạn chuyển đổi của Python.
        return None


def is_valid_amount(value):
    # type(...) is int: loại bool (bool là lớp con của int trong Python), float (kể cả 1.0), str, None.
    return type(value) is int and MIN_AMOUNT <= value <= MAX_AMOUNT


def automatic_discount(eligible):
    if eligible <= DISCOUNT_THRESHOLD:
        return 0
    # Số học nguyên để làm tròn xuống chính xác, tránh sai số của float (vd int(x * 0.08)).
    return min(eligible * DISCOUNT_PERCENT // 100, DISCOUNT_CAP)


def compute(subtotal, shipping, eligible):
    """Tính cho một đơn đã hợp lệ."""
    discount = automatic_discount(eligible)
    final_shipping = 0 if subtotal >= FREE_SHIPPING_THRESHOLD else shipping
    return {
        "automatic_discount": discount,
        "voucher_discount": VOUCHER_DISCOUNT,
        "shipping": final_shipping,
        "total": subtotal - discount - VOUCHER_DISCOUNT + final_shipping,
    }


# Hàm chính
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
        subtotal, shipping, eligible = item.get("subtotal"), item.get("shipping"), item.get("eligible")
        if not (id_ok and is_valid_amount(subtotal) and is_valid_amount(shipping)
                and is_valid_amount(eligible) and eligible <= subtotal):
            results.append({"id": order_id, "error": INVALID_INPUT})
            continue
        results.append({"id": order_id, **compute(subtotal, shipping, eligible)})
    return results


# Chạy từ dòng lệnh
def main(argv):
    try:
        if len(argv) > 1:
            with open(argv[1], encoding="utf-8") as f:
                items = json.load(f, parse_int=parse_input_integer)
        else:
            items = json.load(sys.stdin, parse_int=parse_input_integer)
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
