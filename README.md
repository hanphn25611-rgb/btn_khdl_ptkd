# Dự đoán tỷ lệ rời bỏ của khách hàng (Customer Churn Prediction) và đề xuất chiến lược giữ chân

Môn Khoa học dữ liệu và Phân tích kinh doanh, UEL. Giảng viên: TS. Trần Duy Thanh. Nhóm 5 thành viên, hạn nộp **29/12/2026** (kế hoạch nộp sớm 28/12).

**Dashboard (Streamlit):** https://btnkhdlptkd-bgwio2dkieekbncpkfnwfs.streamlit.app/

## 1. Dữ liệu

| Mục | Nội dung |
|---|---|
| Tên | BankChurners (Credit Card Customers, Kaggle) |
| File | `data/BankChurners.csv` |
| Quy mô | 10.127 khách hàng, 23 cột, không có giá trị thiếu, không có dòng trùng |
| Nhãn | `Attrition_Flag`: 1.627 `Attrited Customer` (16,07%), 8.500 `Existing Customer` |
| Lĩnh vực | Thẻ tín dụng ngân hàng |

Các điểm bắt buộc xử lý khi làm dữ liệu:

- **Bỏ hai cột `Naive_Bayes_Classifier_...`** (cột cuối file). Đây là kết quả của một mô hình khác đã dùng chính nhãn để dự đoán, nếu giữ lại sẽ gây rò rỉ nhãn.
- **Bỏ `CLIENTNUM`**: chỉ là mã khách hàng, không dùng huấn luyện.
- **Nhóm "Unknown"** có ở `Education_Level`, `Marital_Status`, `Income_Category`: giữ như một nhóm riêng, không xóa dòng.
- **`Avg_Open_To_Buy`** gần bằng `Credit_Limit` trừ `Total_Revolving_Bal`, hai biến tương quan rất mạnh, cần lưu ý khi diễn giải mức độ quan trọng của biến.
- Dữ liệu mất cân bằng (16,07% churn): dùng Recall, Precision, F1, ROC-AUC, không chỉ Accuracy.

## 2. Phạm vi kỹ thuật (theo đề cương V00)

- Ba mô hình: Logistic Regression, Decision Tree, Random Forest.
- Chia phân tầng 80% train, 20% test, cố định `random_state = 42`; kiểm định chéo 5-fold trên tập train; tập test chỉ dùng để đánh giá cuối.
- Phân nhóm khách hàng theo xác suất rời bỏ `p` (ngưỡng mặc định, nhóm có thể chỉnh): **Xanh** (an toàn, không rời bỏ) khi `p` ≤ 0,30; **Vàng** (có nguy cơ rời bỏ) khi 0,30 < `p` ≤ 0,60; **Đỏ** (nguy cơ cao) khi `p` > 0,60. Điểm rủi ro của mọi khách hàng đều là xác suất ngoài fold (tập train) hoặc xác suất trên tập test, không dùng xác suất trong mẫu huấn luyện.
- Dashboard dùng **Streamlit**, 3 trang: Customer Overview, Churn Analysis, Churn Prediction.
- Công cụ: Python, Pandas, NumPy, Matplotlib, Seaborn, scikit-learn, Streamlit (chạy local hoặc Google Colab).

## 3. Cấu trúc thư mục

```
de_tai_churn/
  data/                BankChurners.csv (gốc) và các file do notebook tạo ra
  notebooks/
    01_eda.ipynb            kiểm tra dữ liệu, Data Dictionary, EDA
    02_preprocessing.ipynb  tiền xử lý, chia train/test
    03_modeling.ipynb       3 mô hình, đánh giá, mức độ quan trọng của biến, phân nhóm Xanh/Vàng/Đỏ
  app/app.py           dashboard Streamlit 3 trang
  reports/             bảng kết quả (csv) và figures/ (biểu đồ)
  models/              mô hình đã lưu
  requirements.txt     danh sách thư viện
  bao_cao/, slide/     báo cáo Word, slide (bản khung, cần cập nhật nội dung theo dữ liệu BankChurners)
```

**Tình trạng hiện tại:** 3 notebook đã chạy xong trên dữ liệu thật và đã xuất các file kết quả (`reports/*.csv`, `reports/figures/`, `data/scored_customers.csv`, `models/best_model.joblib`). Dashboard Streamlit (`app/app.py`) đã được dựng nhưng chưa kiểm tra đầy đủ khi chạy thật (xem mục 4). File Word và slide trong `bao_cao/`, `slide/` mới là bản khung, chưa dùng cho bài nộp.

## 4. Chạy code

Cài thư viện (một lần):

```bash
cd ~/Documents/TMDT-UEL/data_science_and_business_analytics/de_tai_churn
pip3 install -r requirements.txt
```

Chạy lần lượt 3 notebook (notebook sau cần file do notebook trước tạo ra):

```bash
cd notebooks
python3 -m jupyter nbconvert --to notebook --execute 01_eda.ipynb --inplace
python3 -m jupyter nbconvert --to notebook --execute 02_preprocessing.ipynb --inplace
python3 -m jupyter nbconvert --to notebook --execute 03_modeling.ipynb --inplace
```

Chạy dashboard Streamlit (sau khi đã chạy xong 3 notebook):

```bash
cd ~/Documents/TMDT-UEL/data_science_and_business_analytics/de_tai_churn
streamlit run app/app.py
```

Notebook 03 có `GridSearchCV` cho Random Forest nên có thể chạy vài phút. Nếu chạy chậm, giảm lưới tham số trong ô "Thiết lập mô hình".

**Link public hiện tại:** https://btnkhdlptkd-bgwio2dkieekbncpkfnwfs.streamlit.app/ (sau khi sửa `app.py`, đẩy lên GitHub để Streamlit tự cập nhật).

**Cách tạo link public (đã làm):** đưa thư mục lên GitHub (kèm `requirements.txt`, `app/app.py`, `data/scored_customers.csv`, `reports/*.csv`, `models/meta.json`), rồi triển khai trên Streamlit Community Cloud (miễn phí) với file chính là `app/app.py`. Kiểm tra lại các thông tin triển khai trên trang chính thức của Streamlit trước khi làm.

## 5. Cấu trúc báo cáo (outline giảng viên)

Tóm tắt (Abstract) và từ khóa; 1. Giới thiệu; 2. Cơ sở lý thuyết; 3. Phương pháp thực hiện (có sơ đồ giải thuật và đặc tả hệ thống); 4. Kết quả và phân tích; 5. Thảo luận; 6. Kết luận và đề xuất; 7. Tài liệu tham khảo; 8. Phụ lục.

Quy tắc tài liệu tham khảo: ưu tiên công trình trong 5 năm gần đây (2021-2026); **cấm** MDPI, Frontiers, Hindawi; dùng chuẩn APA 7; mọi liên kết trong Phụ lục phải công khai và đủ quyền truy cập (mở thử bằng trình duyệt ẩn danh).

## 6. Phân công

| Mảng | Nội dung |
|---|---|
| Code | EDA, tiền xử lý, huấn luyện và đánh giá mô hình, mức độ quan trọng của biến, chấm điểm rủi ro, dashboard Streamlit, đóng gói code và link public |
| Báo cáo | Sửa đề cương sang lĩnh vực ngân hàng, viết các phần 1 đến 8, tóm tắt, tài liệu tham khảo, ghép báo cáo, slide |

## 7. Lịch làm việc

Nguyên tắc: việc làm độc lập được thì làm trước (14-20/12), họp 21/12 để cập nhật các phần chung, các việc phụ thuộc kết quả và ghép bài làm sau (22-28/12).

**Giai đoạn 1: Làm độc lập (14-21/12)**

| STT | Mảng | Việc cần làm | Hạn |
|---|---|---|---|
| 1 | Code | Kiểm tra dữ liệu, lập Data Dictionary | 15/12 |
| 2 | Code | EDA: tỷ lệ churn, churn theo nhóm, biến số, tương quan; xuất biểu đồ | 15/12 |
| 3 | Báo cáo | Sửa đề cương sang lĩnh vực ngân hàng/thẻ tín dụng | 16/12 |
| 4 | Code | Tiền xử lý: bỏ cột rò rỉ, xử lý "Unknown", mã hóa, chuẩn hóa, chia train/test | 16/12 |
| 5 | Code | Huấn luyện 3 mô hình, kiểm định chéo 5-fold, thử `class_weight` | 17/12 |
| 6 | Báo cáo | Viết phần 1 Giới thiệu | 18/12 |
| 7 | Code | Đánh giá trên tập test, chọn mô hình và ngưỡng, mức độ quan trọng của biến | 18/12 |
| 8 | Báo cáo | Sơ đồ giải thuật, đặc tả hệ thống; viết 3.1 đến 3.4 | 19/12 |
| 9 | Code | Chấm điểm rủi ro, phân ba mức, xuất file kết quả (giao nhóm báo cáo) | 19/12 |
| 10 | Báo cáo | Viết phần 2 Cơ sở lý thuyết; nháp tài liệu tham khảo | 20/12 |
| 11 | Báo cáo | Phụ lục 1, 2; khung slide phần lý thuyết | 20/12 |
| 12 | Code | Dashboard Streamlit 3 trang, bản đầu để demo | 21/12 |

**Mốc họp 21/12:** đối chiếu mô hình và chỉ số giữa mục 2 và 3.5, chốt tiền xử lý đã làm, thống nhất cách đánh số hình và bảng, xem demo dashboard và góp ý.

**Giai đoạn 2: Phụ thuộc kết quả và ghép bài (22-28/12)**

| STT | Mảng | Việc cần làm | Hạn |
|---|---|---|---|
| 13 | Báo cáo | Viết 3.5 đến 3.7 và 4.1 đến 4.6 từ kết quả đã giao | 22/12 |
| 14 | Code | Hoàn thiện dashboard, đóng gói code, link public, chạy lại toàn bộ từ đầu | 23/12 |
| 15 | Báo cáo | Viết 4.7 (ảnh dashboard), Thảo luận, Kết luận và chiến lược giữ chân | 25/12 |
| 16 | Báo cáo | Hoàn thiện tài liệu tham khảo (APA 7, xác nhận năm các nguồn HUFLIT) | 25/12 |
| 17 | Báo cáo | Tóm tắt, Abstract; ghép báo cáo, cập nhật mục lục | 26/12 |
| 18 | Cả nhóm | Hoàn thiện slide, Phụ lục 3 đến 7 | 26/12 |
| 19 | Cả nhóm | Kiểm tra chéo: số liệu khớp giữa báo cáo, slide, code; link public mở được | 27/12 |
| 20 | Cả nhóm | Tập thuyết trình, kiểm tra lần cuối, nộp (29/12 là ngày dự phòng) | 28/12 |

## 8. Quy ước làm việc chung

- Không sửa phần của thành viên khác khi chưa báo.
- Mọi biểu đồ lưu vào `reports/figures/` để chèn vào báo cáo và slide; đánh số thống nhất.
- Chỉ fit chuẩn hóa và mã hóa trên tập train hoặc từng fold; không dùng tập test để chọn mô hình hay tinh chỉnh.
- Không suy luận nhân quả từ mức độ quan trọng của biến hay tương quan.
- Số liệu của bài báo khác phải ghi rõ nguồn, không trình bày như kết quả của nhóm.
- Trước khi nộp: chạy lại toàn bộ code từ đầu, mở thử mọi link public bằng trình duyệt ẩn danh.
