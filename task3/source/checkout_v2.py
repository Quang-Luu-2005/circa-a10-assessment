import json
import sys

# Hằng số
MIN_AMOUNT = 0
MAX_AMOUNT = 1_000_000_000

DISCOUNT_THRESHOLD = 600_000
DISCOUNT_PERCENT = 8
DISCOUNT_CAP = 115_000
FREE_SHIPPING_THRESHOLD = 1_200_000

VOUCHER_DISCOUNT = 0
INVALID_INPUT = "INVALID_INPUT"


# Hàm hỗ trợ
def parse_input_integer(token):
    try:
        return int(token)
    except ValueError:
        return None


def is_valid_amount(value):
    return type(value) is int and MIN_AMOUNT <= value <= MAX_AMOUNT


def automatic_discount(eligible):
    if eligible <= DISCOUNT_THRESHOLD:
        return 0
    return min(eligible * DISCOUNT_PERCENT // 100, DISCOUNT_CAP)


def compute(subtotal, shipping, eligible):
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
        eligible = item.get("eligible")
        if not (
            id_ok
            and is_valid_amount(subtotal)
            and is_valid_amount(shipping)
            and is_valid_amount(eligible)
            and eligible <= subtotal
        ):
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
