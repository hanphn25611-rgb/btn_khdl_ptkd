# Hướng dẫn dựng dashboard Power BI

Nguồn dữ liệu: `dashboard/powerbi_churn.csv` (do notebook 05 tạo). Power BI Desktop chỉ chạy trên Windows; nếu nhóm dùng macOS, nhờ một bạn dùng Windows dựng, hoặc dùng Power BI trên máy ảo/Power BI Service (web, tính năng hạn chế hơn).

## Phương án khi dùng macOS

Power BI Desktop không có bản cho macOS. Chọn theo thứ tự ưu tiên:

| Ưu tiên | Phương án | Ghi chú |
|---|---|---|
| 1 | Nhờ một thành viên có máy Windows (hoặc máy phòng lab) dựng dashboard từ `powerbi_churn.csv` | Nhanh, miễn phí, đầy đủ tính năng. Chỉ cần dựng một lần rồi chụp ảnh, xuất `.pbix` |
| 2 | Power BI Service (bản web, app.powerbi.com) | Tải CSV lên và tạo báo cáo trên trình duyệt; tính năng ít hơn Desktop; thường cần tài khoản trường/cơ quan (thử email sinh viên UEL) |
| 3 | Máy ảo Windows trên Mac (Parallels, VMware Fusion, UTM) | Đầy đủ tính năng nhưng tốn công cài và dung lượng; Mac chip Apple Silicon chạy Windows bản ARM, có thể chậm hơn |
| 4 | **Thay thế Power BI** bằng Tableau Public (miễn phí, có bản Mac) hoặc Looker Studio (miễn phí, chạy web) | Chỉ dùng nếu giảng viên cho phép đổi công cụ. Dùng cùng file `powerbi_churn.csv` và cùng bố cục ở mục 3 |

Quy ước: hỏi giảng viên (trước 15/12) xem có bắt buộc Power BI không, rồi chốt phương án chậm nhất ngày 19/12 để còn kịp dựng dashboard.

## 1. Nạp dữ liệu

1. Power BI Desktop: **Get Data > Text/CSV**, chọn `powerbi_churn.csv`, chọn **Transform Data**.
2. Trong Power Query kiểm tra kiểu dữ liệu: `tenure`, `MonthlyCharges`, `TotalCharges`, `churn_probability`, `monthly_revenue_at_risk` là số; `risk_segment`, `Contract`... là văn bản. Bấm **Close and Apply**.

## 2. Measure (DAX) gợi ý

Tạo bảng measure: **Home > Enter Data**, đặt tên `_Measures`, rồi **New measure**.

```DAX
Tong Khach Hang = COUNTROWS(powerbi_churn)

Ty Le Churn Thuc Te = DIVIDE(CALCULATE(COUNTROWS(powerbi_churn), powerbi_churn[Churn] = 1), [Tong Khach Hang])

Khach Rui Ro Cao = CALCULATE(COUNTROWS(powerbi_churn), powerbi_churn[risk_segment] = "Cao")

Doanh Thu Bi De Doa = SUM(powerbi_churn[monthly_revenue_at_risk])

Cuoc Trung Binh = AVERAGE(powerbi_churn[MonthlyCharges])
```

## 3. Bố cục dashboard đề xuất (1 trang tổng quan + 1 trang chi tiết)

**Trang 1: Tổng quan**

| Vị trí | Thành phần | Trường dữ liệu |
|---|---|---|
| Hàng trên | 4 thẻ (Card): Tổng khách, Tỷ lệ churn, Khách rủi ro cao, Doanh thu bị đe dọa | Các measure ở trên |
| Giữa trái | Biểu đồ cột: tỷ lệ churn theo **Contract** | Trục: Contract; Giá trị: Ty Le Churn Thuc Te |
| Giữa phải | Biểu đồ tròn/donut: số khách theo **risk_segment** | Legend: risk_segment |
| Dưới trái | Biểu đồ cột: tỷ lệ churn theo **tenure_group** | |
| Dưới phải | Biểu đồ cột: doanh thu bị đe dọa theo **InternetService** hoặc **PaymentMethod** | |
| Bên cạnh | Slicer: Contract, InternetService, risk_segment | |

**Trang 2: Danh sách hành động**

- Bảng (Table) khách hàng rủi ro cao: `customerID`, `Contract`, `tenure`, `MonthlyCharges`, `churn_probability`, `monthly_revenue_at_risk`, sắp xếp giảm dần theo `churn_probability`, lọc `risk_segment = "Cao"`.
- Biểu đồ phân tán: `tenure` (trục X) và `MonthlyCharges` (trục Y), màu theo `risk_segment`.

## 4. Nguyên tắc trình bày

- Mỗi trang có một câu thông điệp rõ ràng trong tiêu đề (ví dụ: "Khách hợp đồng tháng chiếm phần lớn nguy cơ rời bỏ").
- Dùng tối đa 3 màu; dùng màu đỏ chỉ cho nhóm rủi ro cao.
- Đặt tên trục, đơn vị; bỏ biểu đồ không phục vụ câu hỏi nào trong báo cáo.
- Đủ nhỏ để chụp ảnh chèn vào báo cáo và slide (File > Export, hoặc chụp màn hình).

## 5. Lưu và nộp

- Lưu file `Churn_Dashboard.pbix` vào thư mục `dashboard/`.
- Chụp ảnh các trang dashboard vào `reports/figures/` để chèn vào báo cáo Chương 6.
- Nếu giảng viên cần xem trực tiếp, nộp kèm file `.pbix` và file `powerbi_churn.csv`.

Lưu ý: file CSV có cột `tap_du_lieu` (train/test). Khi báo cáo độ chính xác mô hình, chỉ dùng số liệu từ notebook 04 (tập test); dashboard dùng để minh họa nhóm rủi ro, không dùng để chứng minh độ chính xác.
