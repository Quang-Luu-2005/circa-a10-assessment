"""Bài 1 - Làm sạch orders.csv và tính lại doanh thu.

Cách chạy (từ thư mục submission/):
    python task1/clean_orders.py [orders.csv] [thư_mục_kết_quả]

Mặc định: đọc task1/input/orders.csv, ghi clean.csv, excluded.csv, summary.json vào task1/output/.
"""
import csv
import json
import os
import sys

USD_TO_VND = 25_000
SUPPORTED_CURRENCIES = {"VND", "USD"}

# Lý do loại, theo đúng thứ tự ưu tiên trong đề.
DUPLICATE = "DUPLICATE"
STATUS = "STATUS"
MISSING_AMOUNT = "MISSING_AMOUNT"
NEGATIVE_AMOUNT = "NEGATIVE_AMOUNT"
CURRENCY = "CURRENCY"

REQUIRED_COLUMNS = ("order_id", "customer_id", "status", "amount", "currency")


def parse_amount(raw):
    """Trả về int, hoặc None nếu ô trống. Giá trị không phải số nguyên -> ValueError.

    Đề không có mã lý do cho số tiền sai định dạng (vd "12.5", "abc"), nên chương
    trình dừng và báo rõ dòng lỗi thay vì tự đoán (dữ liệu đề không có trường hợp này).
    """
    text = (raw or "").strip()
    if text == "":
        return None
    sign = text[1:] if text[0] in "+-" else text
    if not sign.isdigit():
        raise ValueError(f"amount không phải số nguyên: {raw!r}")
    return int(text)


def classify(row, seen_ids):
    """Trả về (reason, None) nếu dòng bị loại, hoặc (None, revenue_vnd) nếu hợp lệ.

    Các kiểm tra chạy theo đúng thứ tự ưu tiên nên mỗi dòng chỉ nhận một lý do.
    """
    order_id = row["order_id"].strip()
    if order_id in seen_ids:
        return DUPLICATE, None
    seen_ids.add(order_id)  # dòng đầu tiên của một order_id luôn "giữ chỗ", kể cả khi bị loại vì lý do khác

    if row["status"].strip() != "COMPLETED":
        return STATUS, None

    amount = parse_amount(row["amount"])
    if amount is None:
        return MISSING_AMOUNT, None
    if amount < 0:
        return NEGATIVE_AMOUNT, None

    currency = row["currency"].strip()
    if currency not in SUPPORTED_CURRENCIES:
        return CURRENCY, None

    return None, amount * USD_TO_VND if currency == "USD" else amount


def process(csv_path):
    clean, excluded = [], []
    seen_ids = set()
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"Thiếu cột: {missing}")
        # Header là dòng 1, nên dòng dữ liệu đầu tiên là dòng 2.
        # (Giả định không có ô nào chứa xuống dòng, đúng với dữ liệu đề.)
        for row_no, row in enumerate(reader, start=2):
            try:
                reason, revenue = classify(row, seen_ids)
            except ValueError as e:
                raise ValueError(f"Dòng {row_no}: {e}") from None
            if reason:
                excluded.append({"row": row_no, "order_id": row["order_id"].strip(), "reason": reason})
            else:
                clean.append({
                    "order_id": row["order_id"].strip(),
                    "customer_id": row["customer_id"].strip(),
                    "revenue_vnd": revenue,
                })

    by_customer = {}
    for r in clean:
        by_customer[r["customer_id"]] = by_customer.get(r["customer_id"], 0) + r["revenue_vnd"]
    summary = {
        "valid_orders": len(clean),
        "revenue_vnd": sum(r["revenue_vnd"] for r in clean),
        "revenue_by_customer": dict(sorted(by_customer.items())),
    }
    return clean, excluded, summary


def write_outputs(out_dir, clean, excluded, summary):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "clean.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["order_id", "customer_id", "revenue_vnd"])
        w.writeheader()
        w.writerows(clean)
    with open(os.path.join(out_dir, "excluded.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["row", "order_id", "reason"])
        w.writeheader()
        w.writerows(excluded)
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    csv_path = argv[1] if len(argv) > 1 else os.path.join(here, "input", "orders.csv")
    out_dir = argv[2] if len(argv) > 2 else os.path.join(here, "output")
    clean, excluded, summary = process(csv_path)
    write_outputs(out_dir, clean, excluded, summary)

    reasons = {}
    for e in excluded:
        reasons[e["reason"]] = reasons.get(e["reason"], 0) + 1
    print(f"Tổng dòng dữ liệu: {len(clean) + len(excluded)}")
    print(f"Hợp lệ: {summary['valid_orders']} | Bị loại: {len(excluded)} {reasons}")
    print(f"Doanh thu: {summary['revenue_vnd']:,} VND")
    top = max(summary["revenue_by_customer"].items(), key=lambda kv: kv[1], default=None)
    if top:
        print(f"Khách doanh thu cao nhất: {top[0]} ({top[1]:,} VND)")
    print(f"Đã ghi kết quả vào: {os.path.normpath(out_dir)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv)
