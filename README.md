# Bài test phỏng vấn A10

Bài nộp gồm ba phần. Bài 1 làm sạch dữ liệu đơn hàng và đối chiếu báo cáo doanh thu. Bài 2 tính thanh toán v1. Bài 3 thêm trường `eligible` cho v2 và kiểm tra kết quả với v1.

Công thức, mã giả, kết quả mẫu của đề và cách các ca bổ sung chạy được trình bày trong [báo cáo bài test phỏng vấn A10](document/bao-cao-test-phong-van-a10.pdf).

## Môi trường

| Công việc | Môi trường |
| --- | --- |
| Chạy chương trình và kiểm thử | Python 3. Đã xác minh với Python 3.12.4 trên Windows 11. Mã chạy bằng thư viện chuẩn. |
| Chạy notebook theo từng ô | Jupyter Notebook hoặc JupyterLab với kernel Python 3. Có thể chạy Bài 1 bằng dòng lệnh từ thư mục gốc. |
| Biên dịch lại báo cáo | XeLaTeX. Đã biên dịch bằng MiKTeX trên Windows. Có sẵn bản PDF để đọc trực tiếp. |

## Chạy toàn bộ bài nộp

Mở terminal tại thư mục chứa `README.md` và chạy:

```sh
python --version
python run_all.py
```

Lệnh chạy Bài 1, chạy hai bộ đầu vào của từng phiên bản thanh toán, rồi chạy **54 kiểm thử tự động**. Các file dữ liệu đầu ra được ghi vào `output/` của từng bài. Nhật ký tổng được lưu trong [tests/test_run.txt](tests/test_run.txt). Nếu có bước chạy lỗi, lệnh trả mã thoát khác 0.

## Bài 1. Làm sạch đơn hàng và đối chiếu doanh thu

```sh
python run_all.py --task1
```

Để chạy từng bước, mở [clean_orders.ipynb](task1/source/clean_orders.ipynb), chọn kernel Python 3 và chọn **Run All**. Cả hai cách ghi `clean.csv`, `excluded.csv` và `summary.json` trong `task1/output/`.

Đơn hợp lệ là lần xuất hiện đầu tiên của mã đơn, có trạng thái `COMPLETED`, số tiền nguyên không âm và dùng VND hoặc USD. Giữ số tiền 0 và quy đổi USD theo tỷ giá 25.000 VND/USD. Nếu một dòng vi phạm nhiều điều kiện, gán lý do đầu tiên theo thứ tự `DUPLICATE`, `STATUS`, `MISSING_AMOUNT`, `NEGATIVE_AMOUNT`, `CURRENCY`.

Kết quả có **20 đơn hợp lệ, 30 dòng bị loại và 11.010.000 VND doanh thu**. C07 đứng đầu với 2.140.000 VND, hơn C01 10.000 VND. Báo cáo chi tiết giải thích chênh lệch so với 23.420.160 VND trong bản nháp và nêu dữ liệu cần thêm để xác định lợi nhuận hoặc phân bổ ngân sách. [Báo cáo Bài 1](task1/output/REPORT.md)

| File | Nội dung |
| --- | --- |
| [input/orders.csv](task1/input/orders.csv) | 50 dòng đơn hàng của đề. |
| [input/report.txt](task1/input/report.txt) | Báo cáo nháp cần đối chiếu. |
| [source/clean_orders.ipynb](task1/source/clean_orders.ipynb) | Quy tắc lọc và ba bước tạo các file nộp. |
| [output/clean.csv](task1/output/clean.csv) | Đơn hợp lệ với các cột `order_id`, `customer_id` và `revenue_vnd`. |
| [output/excluded.csv](task1/output/excluded.csv) | Dòng bị loại với các cột `row`, `order_id` và `reason`. Hàng tiêu đề của CSV gốc được tính là dòng 1. |
| [output/summary.json](task1/output/summary.json) | `valid_orders`, `revenue_vnd` và `revenue_by_customer`. |
| [output/REPORT.md](task1/output/REPORT.md) | Số liệu đã sửa, các bước điều chỉnh doanh thu và phân tích lợi nhuận, ngân sách. |
| [output/task1_run.txt](task1/output/task1_run.txt) | Kết quả chạy notebook qua `run_all.py`. |

## Bài 2. Tính thanh toán v1

```sh
python task2/source/checkout_v1.py task2/input/sample_v1.json
python task2/source/checkout_v1.py task2/input/my_sample_v1.json
```

Nếu `subtotal > 600.000`, khoản giảm bằng 8% của `subtotal`, làm tròn xuống và giới hạn ở 115.000 VND. Phí giao hàng bằng 0 khi `subtotal >= 1.200.000`, xét trước giảm. Voucher luôn bằng 0. Tổng thanh toán bằng `subtotal - automatic_discount - voucher_discount + shipping`, với `shipping` là phí sau ưu đãi.

Mẫu của đề cho tổng **30.000 VND** ở S1, **30.001 VND** ở S2 và **629.999 VND** ở S3. Mẫu bổ sung có 33 ca, trong đó 17 ca trả `INVALID_INPUT`. Các ca bổ sung kiểm tra sát ngưỡng giảm, sát ngưỡng miễn phí giao hàng, làm tròn, chạm trần, số âm, sai kiểu và mã đơn trùng.

| File | Nội dung |
| --- | --- |
| [input/sample_v1.json](task2/input/sample_v1.json) | Ba đơn mẫu của đề. |
| [input/my_sample_v1.json](task2/input/my_sample_v1.json) | 33 ca bổ sung, gồm ca thông thường, ca biên và ca lỗi. |
| [source/checkout_v1.py](task2/source/checkout_v1.py) | Chương trình thanh toán v1. |
| [output/sample_v1_output.json](task2/output/sample_v1_output.json) | Kết quả thực tế trên mẫu của đề. |
| [output/my_sample_v1_output.json](task2/output/my_sample_v1_output.json) | Kết quả thực tế trên 33 ca bổ sung, theo thứ tự đầu vào. |

## Bài 3. Tính thanh toán v2

```sh
python task3/source/checkout_v2.py task3/input/sample_v2.json
python task3/source/checkout_v2.py task3/input/my_sample_v2.json
```

V2 yêu cầu `eligible` là số nguyên trong khoảng từ 0 đến `subtotal`. Ngưỡng giảm, mức giảm 8% và trần 115.000 VND đều áp dụng trên `eligible`. Phí giao hàng và tổng thanh toán vẫn dùng toàn bộ `subtotal`. Ví dụ, với `subtotal = 1.300.000` và `eligible = 500.000`, khoản giảm bằng 0, phí giao hàng bằng 0 và tổng là 1.300.000 VND.

Ba đơn mẫu của đề có `eligible = subtotal` và cho cùng kết quả với mẫu v1. Trong 60 ca bổ sung, **33 ca đầu khớp từng kết quả với v1**. 27 ca còn lại kiểm tra riêng `eligible`, như đúng ngưỡng, vượt `subtotal`, thiếu trường hoặc sai kiểu. Toàn bộ file có 29 ca trả `INVALID_INPUT`.

| File | Nội dung |
| --- | --- |
| [input/sample_v2.json](task3/input/sample_v2.json) | Ba đơn mẫu của đề có thêm `eligible`. |
| [input/my_sample_v2.json](task3/input/my_sample_v2.json) | 33 ca để đối chiếu với v1 và 27 ca riêng của v2. |
| [source/checkout_v2.py](task3/source/checkout_v2.py) | Chương trình thanh toán v2. |
| [output/sample_v2_output.json](task3/output/sample_v2_output.json) | Kết quả thực tế trên mẫu của đề. |
| [output/my_sample_v2_output.json](task3/output/my_sample_v2_output.json) | Kết quả thực tế trên 60 ca bổ sung, theo thứ tự đầu vào. |
| [output/v1_to_v2.diff](task3/output/v1_to_v2.diff) | So sánh mã nguồn v1 và v2, gồm thay đổi về kiểm tra `eligible` và cơ sở tính giảm. |

### Dùng stdin cho Bài 2 và Bài 3

Trong PowerShell:

```powershell
Get-Content -Raw -Encoding utf8 task2/input/sample_v1.json | python task2/source/checkout_v1.py
Get-Content -Raw -Encoding utf8 task3/input/sample_v2.json | python task3/source/checkout_v2.py
```

Trong Bash hoặc Command Prompt:

```sh
python task2/source/checkout_v1.py < task2/input/sample_v1.json
python task3/source/checkout_v2.py < task3/input/sample_v2.json
```

Hai chương trình đọc một mảng JSON. Chúng in mảng kết quả ra stdout theo thứ tự đầu vào. Đơn hợp lệ có `id`, `automatic_discount`, `voucher_discount`, `shipping` và `total`. Đơn lỗi trả `id` và `error` với giá trị `INVALID_INPUT`. Các đơn còn lại tiếp tục được xử lý.

## Kiểm thử và cách đối chiếu

Chạy riêng bộ kiểm thử từ thư mục gốc:

```sh
python -m unittest discover -s tests -v
```

| File | Số kiểm thử | Nội dung |
| --- | ---: | --- |
| [tests/test_task1.py](tests/test_task1.py) | 22 | Ưu tiên lý do, số 0, quy đổi USD, số dòng gốc và đối chiếu ba file đầu ra. |
| [tests/test_checkout_v1.py](tests/test_checkout_v1.py) | 16 | Giá trị biên, làm tròn, dữ liệu lỗi, kết quả mẫu và CLI qua file hoặc stdin. |
| [tests/test_checkout_v2.py](tests/test_checkout_v2.py) | 16 | Quy tắc `eligible`, dữ liệu lỗi, CLI và hồi quy với v1. |
| [tests/test_run.txt](tests/test_run.txt) | **54** | Nhật ký lần chạy gửi kèm. Tất cả kiểm thử đều đạt. |

- **Bài 1** đối chiếu `20 + 30 = 50` dòng. Tổng `revenue_vnd` trong `clean.csv`, tổng theo khách hàng và `summary.revenue_vnd` đều bằng 11.010.000 VND. Bảng trong báo cáo Bài 1 giải thích từng điều chỉnh từ số nháp sang số đã sửa.
- **Bài 2** tính tay các giá trị biên rồi so với chương trình. Ví dụ, 612.345 × 8% = 48.987,6, nên khoản giảm phải là 48.987 VND. Bộ kiểm thử còn so sánh phép làm tròn bằng phân số chính xác và kiểm tra các tính chất trên 20.000 đơn sinh với seed cố định.
- **Bài 3** so sánh từng kết quả v2 với v1 khi `eligible = subtotal` qua mẫu của đề, 39 tổ hợp biên và 20.000 đầu vào sinh với seed cố định. 33 ca chung của hai bộ `my_sample` cũng được đối chiếu, gồm cả đầu vào lỗi.
- Trong quá trình làm bài, bảy thay đổi sai có chủ đích được thử trên bản sao mã nguồn, gồm sai dấu so sánh ở hai ngưỡng, sai cách làm tròn, chấp nhận boolean và ba lỗi liên quan đến `eligible`. Bộ kiểm thử phát hiện cả bảy thay đổi.

## Giả định và giới hạn

- **Bài 1.** Dòng đầu của một mã đơn được giữ để xét. Dòng sau vẫn là `DUPLICATE` nếu dòng đầu bị loại vì lý do khác. Trạng thái `COMPLETED` phân biệt hoa thường sau khi bỏ khoảng trắng ở hai đầu. Giả định CSV của đề có một bản ghi trên mỗi dòng. Nếu gặp số tiền sai định dạng như `12.5`, notebook báo dòng lỗi vì đề chưa quy định nhãn loại cho trường hợp đó.
- **Bài 2 và 3.** Tiền phải là số nguyên trong khoảng quy định. JSON `1.0`, `1e3`, boolean, chuỗi và `null` đều bị từ chối ở trường số tiền. `"NaN"` trong bộ mẫu là chuỗi. Bộ kiểm thử Python cũng kiểm tra `float("nan")`. Nếu số nguyên ở trường tiền vượt giới hạn chuyển đổi của Python, đơn đó trả `INVALID_INPUT`.
- **Mã đơn.** Mã chuỗi khác rỗng chỉ được dùng một lần. Lần xuất hiện đầu tiên được ghi nhận ngay cả khi đơn đó có dữ liệu lỗi. Với mã sai kiểu, kết quả giữ giá trị `id` đã đọc. Nếu thiếu `id`, phần tử không phải object hoặc `id` là số nguyên quá dài để chuyển đổi, kết quả dùng `id = null`.
- **Giao diện CLI.** JSON sai cú pháp hoặc đầu vào cấp cao nhất khác mảng được báo qua stderr với mã thoát 2. Chương trình đọc toàn bộ mảng vào bộ nhớ.

## Báo cáo và file dùng chung

| File | Vai trò |
| --- | --- |
| [Báo cáo LaTeX](document/bao-cao-test-phong-van-a10.tex) | Mã nguồn báo cáo. Bài 1 mô tả cách lọc và ghi kết quả. Bài 2 và Bài 3 có công thức, mã giả, bảng kết quả mẫu của đề và giải thích các ca bổ sung. |
| [Báo cáo PDF](document/bao-cao-test-phong-van-a10.pdf) | Bản báo cáo đã biên dịch để xem trực tiếp. |
| [run_all.py](run_all.py) | Chạy ba bài, lưu kết quả và ghi nhật ký kiểm thử. |
| [.gitignore](.gitignore) | Bỏ qua cache Python và thư mục môi trường ảo. |

Thư mục `data/` lưu dữ liệu gốc giả lập của đề. Mỗi bài có bản sao dữ liệu cần dùng trong thư mục `input/` tương ứng. [orders.csv](data/orders.csv), [report.txt](data/report.txt), [sample_v1.json](data/sample_v1.json), [sample_v2.json](data/sample_v2.json)

Biên dịch lại báo cáo từ thư mục gốc:

```sh
cd document
xelatex -interaction=nonstopmode -halt-on-error bao-cao-test-phong-van-a10.tex
```

## Cách sử dụng AI

Tôi dùng AI để hỗ trợ hiện thực hóa ý tưởng giải bài toán của mình thành mã nguồn và notebook. AI cũng hỗ trợ tạo các ca kiểm thử, chạy kiểm thử và kiểm tra chéo kết quả với yêu cầu của đề, phép tính tay và các file đầu ra.
