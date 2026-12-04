# Bài thực hành A10 — Bài làm

Ngôn ngữ: **Python 3** (đã chạy thử với Python 3.12.4 trên Windows 11). Lệnh `python run_all.py` chỉ cần thư viện chuẩn. Có thể dùng Jupyter để chạy notebook Bài 1 theo từng ô.

## Chạy nhanh

Từ thư mục chứa file README này:

```
python run_all.py
```

Lệnh này chạy cả ba bài, lưu kết quả vào `output/` của từng bài, chạy 54 kiểm thử và trả mã thoát khác 0 nếu có lỗi.

## Cấu trúc

```
data/                     Dữ liệu gốc của đề
task1/                    Làm sạch đơn hàng
  input/                  orders.csv, report.txt
  output/                 clean.csv, excluded.csv, summary.json, REPORT.md, task1_run.txt
  source/                 clean_orders.ipynb
task2/                    Tính thanh toán v1
  input/                  sample_v1.json, my_sample_v1.json
  output/                 sample_v1_output.json, my_sample_v1_output.json
  source/                 checkout_v1.py
task3/                    Tính thanh toán v2 với eligible
  input/                  sample_v2.json, my_sample_v2.json
  output/                 sample_v2_output.json, my_sample_v2_output.json, v1_to_v2.diff
  source/                 checkout_v2.py
tests/                    Kiểm thử tự động và test_run.txt
run_all.py                Chạy cả ba bài và kiểm thử
```

Các thư mục `input/` chứa bản sao dữ liệu gốc dùng cho từng bài. [Ví dụ v1](task2/input/my_sample_v1.json) và [ví dụ v2](task3/input/my_sample_v2.json) bao gồm đầu vào thông thường, các giá trị ở hai phía của ngưỡng và dữ liệu sai kiểu. Trong JSON, `"NaN"` là một chuỗi và được kiểm tra như đầu vào sai kiểu. Bộ kiểm thử Python cũng kiểm tra giá trị `float("nan")`.

33 ca đầu của `my_sample_v2.json` tương ứng với các ca của v1. Các đơn có `subtotal` hợp lệ dùng `eligible = subtotal`. Các ca `subtotal` sai dùng `eligible = 0` để kiểm tra riêng lỗi số tiền. 27 ca tiếp theo kiểm tra các quy tắc và đầu vào dành riêng cho `eligible`.

## Bài 1 — Làm sạch đơn hàng

```
python run_all.py --task1
```

Kết quả: **20 đơn hợp lệ, doanh thu 11,010,000 VND** (báo cáo nháp ghi 23,420,160). Khách doanh thu cao nhất: **C07 – 2,140,000 VND**, chỉ hơn C01 10,000 VND.
Giải thích đầy đủ (sai sót, cầu nối số liệu, lợi nhuận, ngân sách, dữ liệu cần thêm, cách đối chiếu) trong [báo cáo Bài 1](task1/output/REPORT.md).

Bạn cũng có thể mở [notebook Bài 1](task1/source/clean_orders.ipynb) trong Jupyter, chọn kernel Python 3 và chạy **Run All** để tạo ba file nộp.

## Bài 2 — Thanh toán v1

```
python task2/source/checkout_v1.py task2/input/sample_v1.json
python task2/source/checkout_v1.py < task2/input/sample_v1.json
```

Đọc mảng JSON `[{id, subtotal, shipping}, ...]` từ file (tham số đầu tiên) hoặc stdin; in mảng JSON ra stdout.

| Quy tắc | Cài đặt |
|---|---|
| Giảm tự động | `subtotal > 600,000` → `min(subtotal * 8 // 100, 115,000)` (số học nguyên, làm tròn xuống) |
| Miễn phí giao hàng | `subtotal >= 1,200,000` (trước giảm) → `shipping = 0` |
| Voucher | luôn `0` |
| Tổng | `subtotal - automatic_discount - voucher_discount + shipping_sau_miễn` |
| Kiểm tra đầu vào | `subtotal`, `shipping` phải là `int` thật (không bool/float/chuỗi/null), `0..1,000,000,000` |

Kết quả `sample_v1.json`: S1 → 30,000; S2 → 30,001; S3 → 629,999 (599,999 chưa vượt 600,000 nên không giảm). Xem [kết quả trên dữ liệu mẫu](task2/output/sample_v1_output.json) và [kết quả kiểm tra trường hợp biên](task2/output/my_sample_v1_output.json).

## Bài 3 — Thanh toán v2 (thêm `eligible`)

```
python task3/source/checkout_v2.py task3/input/sample_v2.json
python task3/source/checkout_v2.py < task3/input/sample_v2.json
```

Xem [kết quả trên dữ liệu mẫu](task3/output/sample_v2_output.json), [kết quả kiểm tra trường hợp biên](task3/output/my_sample_v2_output.json) và [diff từ v1 sang v2](task3/output/v1_to_v2.diff).

| | v1 | v2 |
|---|---|---|
| Đầu vào | `id, subtotal, shipping` | thêm `eligible` **bắt buộc**, `int`, `0 ≤ eligible ≤ subtotal` |
| Điều kiện giảm | `subtotal > 600,000` | `eligible > 600,000` |
| Mức giảm và trần | 8% `subtotal`, tối đa 115,000 | 8% `eligible`, tối đa 115,000 |
| Miễn phí giao hàng | `subtotal ≥ 1,200,000` | **không đổi** (vẫn theo `subtotal`) |
| Tổng | theo `subtotal` | **không đổi** (vẫn theo `subtotal` đầy đủ) |
| Định dạng đầu ra | | **không đổi** |

Ví dụ khác biệt: `subtotal = 1,300,000, eligible = 500,000` → không giảm (eligible chưa qua ngưỡng) nhưng vẫn miễn phí giao hàng → total 1,300,000.

**Không làm hỏng hành vi cũ:** `tests/test_checkout_v2.py::TestRegressionAgainstV1` chạy v1 và v2 (với `eligible = subtotal`) trên 39 tổ hợp giá trị biên, 20,000 đầu vào ngẫu nhiên, các đầu vào lỗi, file mẫu của đề và 33 ca bổ sung của v1, rồi so sánh từng kết quả — tất cả giống hệt.

## Kiểm thử

```
python -m unittest discover -s tests -v
```

| File | Số test | Nội dung |
|---|---:|---|
| `tests/test_task1.py` | 22 | Thứ tự ưu tiên lý do (CSV nhỏ tự tạo), số 0, quy đổi USD, số dòng; trên dữ liệu thật: bảo toàn số dòng và số tiền, so với danh sách đơn hợp lệ liệt kê tay, tái tạo con số báo cáo nháp, file nộp khớp chương trình |
| `tests/test_checkout_v1.py` | 16 | Bảng giá trị biên tính tay, làm tròn so với phân số chính xác, mọi kiểu dữ liệu sai, id thiếu/trùng, một đơn lỗi không làm dừng mảng, 20,000 đầu vào ngẫu nhiên kiểm tra bất biến, CLI (file, stdin, mảng rỗng, JSON hỏng) |
| `tests/test_checkout_v2.py` | 16 | Quy tắc eligible, kiểm tra eligible, hồi quy so với v1, CLI |

Cả 54 kiểm thử đều đạt. [Log kiểm thử](tests/test_run.txt)

## Tôi đã kiểm tra kết quả như thế nào

1. **Tính tay trước, so với chương trình sau:** giá trị mong đợi trong các bảng test được tính bằng tay từ quy tắc (vd 612,345 × 8% = 48,987.6 → 48,987), không lấy từ output của chương trình.
2. **Bài 1 đối chiếu bằng cầu nối số liệu:** 23,420,160 − 930,030 (trùng) − 12,230,000 (không COMPLETED) + 100 (số âm) − 200 (EUR) + 749,970 (quy đổi USD) = 11,010,000. Mọi chênh lệch đều được giải thích.
3. **Bất biến:** tổng các phần luôn bằng tổng chung; giảm giá ≤ 8% và ≤ 115,000; total ≥ 0; v2 = v1 khi eligible = subtotal.
4. **Mutation test (thủ công):** cố ý cài 7 lỗi vào bản sao của code (đổi `<=` thành `<` ở ngưỡng 600k, `>=` thành `>` ở ngưỡng miễn ship, dùng `round` thay cho làm tròn xuống, cho phép bool, v2 dùng subtotal thay eligible, bỏ kiểm tra `eligible ≤ subtotal`, v2 xét miễn ship theo eligible). **Cả 7 lỗi đều làm test thất bại**, nghĩa là bộ test thực sự bắt được các lỗi này.

## Giả định và giới hạn

**Bài 1**
- Một `order_id` sau lần đầu xuất hiện thì mọi lần sau là `DUPLICATE`, kể cả khi dòng đầu bị loại vì lý do khác.
- Trạng thái phải đúng chuỗi `COMPLETED` (phân biệt hoa thường).
- Số tiền không phải số nguyên (vd `12.5`) không có mã lý do trong đề → chương trình dừng và báo số dòng thay vì tự đoán. Dữ liệu đề không có trường hợp này.
- Tỷ giá cố định 25,000 VND/USD cho mọi đơn. Giả định không có ô CSV nào chứa xuống dòng (để số dòng logic = số dòng file).

**Bài 2 và 3**
- **Số `1.0` trong JSON bị coi là số thập phân → INVALID_INPUT**, dù giá trị bằng số nguyên. Tương tự `1e3`.
- **`id`** phải là chuỗi khác rỗng. Thiếu/sai kiểu → INVALID_INPUT, trả lại giá trị `id` nhận được. `id` dùng `null` nếu thiếu hoặc là số nguyên vượt giới hạn chuyển đổi của Python.
- Số tiền nguyên vượt giới hạn chuyển đổi của Python được nhận diện khi đọc JSON. Đơn chứa trường số tiền đó trả INVALID_INPUT và các đơn còn lại tiếp tục được xử lý.
- **`id` trùng:** đơn đầu tiên được tính bình thường, các đơn sau cùng id trả INVALID_INPUT (nhất quán với quy tắc "giữ dòng đầu" của Bài 1, và để mỗi id trong đầu ra ứng với đúng một kết quả).
- Phần tử không phải object → `{"id": null, "error": "INVALID_INPUT"}`, vẫn xử lý tiếp các phần tử khác.
- Toàn bộ đầu vào không phải JSON hợp lệ hoặc không phải mảng → không có phần tử nào để trả về, nên ghi lỗi ra stderr và exit code 2.
- `shipping` đầu ra là phí sau miễn giảm. `voucher_discount` luôn là 0.
- "Trần kết hợp nếu có" (Bài 3): vì voucher = 0, trần kết hợp trùng với trần 115,000 của giảm tự động, áp trên eligible.
- v2 **không** tương thích ngược với đầu vào v1: đơn thiếu `eligible` trả INVALID_INPUT vì đề ghi eligible là bắt buộc.
- Đầu ra được in dạng JSON có thụt dòng (vẫn là JSON hợp lệ). Không giới hạn kích thước mảng (đọc toàn bộ vào bộ nhớ).

## Cách sử dụng AI

Bài làm được thực hiện với sự hỗ trợ của Claude Code (trợ lý lập trình AI của Anthropic):
- AI hỗ trợ phân tích đề, liệt kê các điểm dễ sai (bool là lớp con của `int` trong Python, `1.0` là float, ngưỡng `>` và `>=`, quy đổi USD làm đổi thứ hạng khách hàng) và các chỗ đề chưa nói rõ (id trùng/thiếu, đầu vào không phải mảng).
- AI viết bản đầu của mã nguồn, kiểm thử, báo cáo và README.
- ChatGPT hỗ trợ tạo notebook Bài 1 và sắp xếp dữ liệu đầu vào, kết quả theo từng bài.
- Tính đúng đắn không dựa vào việc "AI nói đúng": mọi con số được kiểm chứng bằng cách chạy chương trình, đối chiếu với giá trị tính tay, cầu nối số liệu và mutation test ở trên. Các tệp đầu ra trong thư mục `output/` của từng bài được tạo khi chạy chương trình.
