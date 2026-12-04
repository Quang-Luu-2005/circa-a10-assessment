# Bài 1 — Báo cáo đã sửa

Ba tệp `clean.csv`, `excluded.csv` và `summary.json` do [notebook Bài 1](../source/clean_orders.ipynb) tạo trong `task1/output/`.

## 1. Kết quả đúng

| Chỉ số | Báo cáo nháp | Sau khi sửa |
|---|---|---|
| Số dòng dữ liệu | 50 | 50 (chỉ có 45 `order_id` khác nhau) |
| Số đơn hợp lệ | (không nêu, ngầm hiểu 50) | **20** |
| Doanh thu | 23,420,160 VND | **11,010,000 VND** |
| Khách doanh thu cao nhất | (không nêu tên) | **C07 – 2,140,000 VND** |

Doanh thu theo khách hàng (chỉ đơn hợp lệ):

| Khách | Doanh thu (VND) | Số đơn |
|---|---:|---:|
| C07 | 2,140,000 | 3 |
| C01 | 2,130,000 | 3 |
| C03 | 1,930,000 | 4 |
| C02 | 1,670,000 | 4 |
| C06 | 1,350,000 | 2 |
| C05 | 1,330,000 | 2 |
| C04 | 460,000 | 2 |
| **Tổng** | **11,010,000** | **20** |

30 dòng bị loại: 22 `STATUS`, 5 `DUPLICATE`, 1 `MISSING_AMOUNT`, 1 `NEGATIVE_AMOUNT`, 1 `CURRENCY` (chi tiết trong `excluded.csv`).

## 2. Sai sót trong báo cáo nháp

1. **"Số dòng = 50" bị dùng như số đơn.** 50 là số dòng, trong đó có 5 dòng trùng `order_id` và 22 đơn chưa hoàn tất (PENDING/CANCELLED/REFUNDED). Số đơn hợp lệ là 20.
2. **Cộng trực tiếp cột `amount`** gây ra cùng lúc nhiều lỗi:
   - Cộng cả **đơn trùng** (O002, O001, O006 bị tính hai lần).
   - Cộng cả đơn **PENDING, CANCELLED, REFUNDED** — chưa hoặc không còn là doanh thu.
   - **Trộn tiền tệ**: 30 USD bị tính như 30 VND (đúng ra là 750,000 VND), 200 EUR (không hỗ trợ) bị tính như 200 VND.
   - Cộng cả **số âm** (O018 = −100), là dữ liệu sai.
   - Ô **trống** (O012) bị bỏ qua lặng lẽ thay vì được báo là thiếu dữ liệu.
3. **Kết luận "doanh thu cao nhất = lợi nhuận cao nhất" không có căn cứ.** Dữ liệu chỉ có doanh thu; không có giá vốn, chi phí giao hàng, chiết khấu, hoàn trả... nên không thể suy ra lợi nhuận.
4. **"Cấp toàn bộ ngân sách ưu đãi cho một khách" là khuyến nghị không có căn cứ** (xem mục 4).

### Cầu nối từ số nháp về số đúng

| Bước | Số tiền (VND) | Lũy kế |
|---|---:|---:|
| Báo cáo nháp (cộng thẳng cột amount) | | 23,420,160 |
| − Dòng trùng (5 dòng: O002, O001, O012 trống, O006 30 USD, O030 = 0) | −930,030 | 22,490,130 |
| − Đơn không phải COMPLETED (22 dòng) | −12,230,000 | 10,260,130 |
| − Bỏ số âm O018 (−100) | +100 | 10,260,230 |
| − Bỏ đơn EUR O024 (200) | −200 | 10,260,030 |
| + Quy đổi O006: 30 USD → 750,000 VND | +749,970 | **11,010,000** |

Cầu nối khớp đúng con số chương trình tính ra, nên mọi chênh lệch đều đã được giải thích.

## 3. Khách hàng có doanh thu cao nhất

**C07 với 2,140,000 VND** (O013 860,000 + O006 30 USD = 750,000 + O020 530,000).

Lưu ý: C01 chỉ kém **10,000 VND** (2,130,000). Thứ hạng này **phụ thuộc vào tỷ giá**: nếu không quy đổi USD hoặc tỷ giá dưới khoảng 24,667 VND/USD (C07 = 1,390,000 + 30 × tỷ giá), C01 sẽ dẫn đầu. Vì vậy không nên coi C07 là "khách tốt nhất" một cách tuyệt đối.

## 4. Có xác định được lợi nhuận và phân bổ ngân sách không?

**Lợi nhuận: không.** File chỉ có số tiền bán. Muốn tính lợi nhuận cần ít nhất giá vốn hàng bán, chi phí giao hàng/thanh toán, chiết khấu đã áp dụng, và chi phí hoàn trả.

**Phân bổ ngân sách: không đủ căn cứ.** Lý do:
- Doanh thu cao không đồng nghĩa với lợi nhuận cao hay hiệu quả ưu đãi cao. Ưu đãi nên dành cho nơi tạo thêm doanh thu/lợi nhuận *nhờ có ưu đãi*, không phải nơi doanh thu vốn đã cao.
- Mẫu rất nhỏ (20 đơn, mỗi khách 2–4 đơn), không có ngày tháng nên không biết xu hướng hay tần suất mua.
- Hai khách đầu chỉ chênh 10,000 VND và thứ hạng phụ thuộc tỷ giá.
- Dồn toàn bộ ngân sách vào một khách là rủi ro tập trung, bỏ qua các khách còn lại.

## 5. Dữ liệu cần bổ sung

- Giá vốn / biên lợi nhuận theo sản phẩm hoặc theo đơn.
- Chi phí giao hàng, phí thanh toán, chiết khấu và voucher đã dùng.
- Ngày đặt hàng và ngày hoàn tất; tỷ giá USD theo ngày giao dịch.
- Lịch sử hoàn tiền/trả hàng (vì sao REFUNDED, có hoàn một phần không).
- Dữ liệu chiến dịch ưu đãi trước đây: ai nhận, chi phí, doanh thu tăng thêm (lý tưởng là có nhóm đối chứng/A-B test).
- Giá trị gốc của các dòng lỗi: số tiền của O012, xác nhận O018 (−100) có phải hoàn tiền hay nhập sai, cách xử lý đơn EUR.

## 6. Cách đối chiếu kết quả

Tất cả các bước dưới đây được kiểm tra tự động trong `tests/test_task1.py`:

1. **Bảo toàn số dòng:** số dòng hợp lệ + số dòng bị loại = 50; mỗi dòng xuất hiện đúng một lần ở một trong hai file.
2. **Bảo toàn số tiền:** tổng `revenue_vnd` trong `clean.csv` = `summary.revenue_vnd` = tổng `revenue_by_customer`.
3. **Không còn trùng:** `order_id` trong `clean.csv` là duy nhất, và mỗi dòng `DUPLICATE` đều có một dòng cùng `order_id` xuất hiện sớm hơn.
4. **Tính độc lập bằng tay:** danh sách 20 đơn hợp lệ được so với danh sách liệt kê thủ công trong test.
5. **Cầu nối** ở mục 2 tái tạo lại đúng con số 23,420,160 của báo cáo nháp, chứng tỏ hiểu đúng nguồn gốc sai lệch.
6. **Thứ tự ưu tiên lý do** được kiểm tra bằng file CSV nhỏ tự tạo (vd dòng trùng của một đơn PENDING phải là `DUPLICATE`, đơn PENDING thiếu tiền phải là `STATUS`, số 0 vẫn hợp lệ).

## 7. Giả định

- Một `order_id` sau khi xuất hiện lần đầu thì mọi lần sau đều là `DUPLICATE`, **kể cả khi dòng đầu bị loại** vì lý do khác (vd O012: dòng đầu `MISSING_AMOUNT`, dòng sau `DUPLICATE`). Đây là cách đọc trực tiếp quy tắc "giữ dòng đầu tiên".
- Chỉ trạng thái đúng chuỗi `COMPLETED` (phân biệt hoa thường, bỏ khoảng trắng hai đầu) được tính.
- Ô số tiền rỗng hoặc chỉ có khoảng trắng là thiếu. Giá trị không phải số nguyên (vd `12.5`) không có mã lý do trong đề, nên chương trình dừng và báo dòng lỗi thay vì tự xếp loại; dữ liệu đề không có trường hợp này.
- Tỷ giá cố định 1 USD = 25,000 VND cho mọi đơn.
