# S&P 500 Stock Price Analysis

Dự án phân tích dữ liệu giá cổ phiếu thuộc chỉ số S&P 500 giai đoạn 2016–2026 bằng Python, gồm 4 bài tập: định nghĩa vấn đề (BT1), thu thập dữ liệu (BT2), EDA và trực quan hóa (BT3), mô hình hóa dự đoán lợi suất 20 phiên (BT4), kèm một ứng dụng demo Streamlit.

- **Dữ liệu:** [S&P 500 Historical Data – Kaggle](https://www.kaggle.com/datasets/jacksaleeby/s-and-p500-historical-data) (giá OHLCV theo ngày) và chỉ số `^GSPC` từ Yahoo Finance.
- **Câu hỏi chính:** Từ dữ liệu giá và khối lượng quá khứ, có dự đoán được lợi suất 20 phiên tới của từng cổ phiếu, từng ngành và của chỉ số S&P 500 không?

## 1. Cài đặt

Yêu cầu Python 3.11 trở lên.

```bash
git clone https://github.com/kieudat06/sp500-stock-price-analysis.git
cd sp500-stock-price-analysis
pip install -r requirements.txt
```

## 2. Tải và xử lý dữ liệu (1 lệnh)

Chạy từ thư mục gốc dự án (cần Internet, **không cần tài khoản hay token Kaggle**):

```bash
python scripts/run_scripts.py
```

Lệnh này chạy lần lượt 4 bước:

| Bước | Script | Việc làm | Kết quả |
| ---- | ------ | -------- | ------- |
| 0 | `scripts/download_kaggle.py` | Tải dữ liệu gốc từ Kaggle | `data/raw/data_raw.csv` |
| 1 | `scripts/data_pipeline.py` | Lọc dữ liệu từ 01/01/2016 | `data/processed/data_processed.csv` |
| 2 | `scripts/download_gspc.py` | Tải chỉ số `^GSPC` từ Yahoo Finance | `data/processed/gspc_historical.csv` |
| 3 | `scripts/add_gics_sector.py` | Thêm cột ngành `GICS_Sector` | ghi đè `data/processed/data_processed.csv` |

Tùy chọn:

```bash
python scripts/run_scripts.py --tu-buoc 2   # chạy tiếp từ bước 2 (khi bước trước đã xong)
python scripts/run_scripts.py --force       # tải lại dữ liệu Kaggle dù đã có data_raw.csv
```

Nếu một bước lỗi, chương trình dừng và in ra bước cần chạy lại. Mỗi script trong `scripts/` cũng chạy riêng được, ví dụ `python scripts/download_gspc.py`. Bước 3 truy vấn ngành của từng mã nên có thể mất vài phút.

## 3. Chạy các notebook

Mở Jupyter tại thư mục gốc (`jupyter lab`) rồi chạy **theo đúng thứ tự** (Run All), vì notebook sau dùng file do notebook trước tạo ra:

| Thứ tự | Notebook | Nội dung | File tạo ra |
| ------ | -------- | -------- | ----------- |
| 1 | `notebooks/BT1_ProjectCharter.ipynb` | Business question, biến mục tiêu, phạm vi, rủi ro, phân công | – |
| 2 | `notebooks/BT2_DataCollection.ipynb` | Kiểm tra dữ liệu; so sánh CSV / JSON / Parquet | `data/raw/data_raw.parquet`, `data/raw/data_raw.json` |
| 3 | `notebooks/BT3_EDA.ipynb` | Kiểm tra chất lượng, xử lý thiếu & ngoại lai | `data/processed/data_clean.csv`, `report/outliers_report.csv` |
| 4 | `notebooks/BT3_EDA_dashboard.ipynb` | 10 biểu đồ EDA và insight | `data/dashboard/bieu_do_*.png / .html` |
| 5 | `notebooks/BT4_Model.ipynb` | Feature engineering, Random Forest & LightGBM, đánh giá, diễn giải | `models/`, `data/app/`, `report/bt4/` |

`BT4_Model.ipynb` chạy khoảng 10–15 phút.

## 4. Mô hình (BT4) – tóm tắt

- **Target:** lợi suất 20 phiên tới (`Future_Return_20D`), bài toán hồi quy.
- **Mô hình:** Baseline, Random Forest, LightGBM; mô hình riêng cho cổ phiếu và cho chỉ số `^GSPC`; tổng hợp theo 11 ngành GICS.
- **Chia dữ liệu theo thời gian:** Train 2016–2021, Validation 2022, Test 2023 → 01/2026, có khoảng cách 20 phiên giữa các tập để tránh rò rỉ dữ liệu.
- **Chỉ số đánh giá:** RMSE, MAE, R², tỉ lệ đoán đúng chiều, IC.
- **Kết quả:** R² trên Test gần 0, tức là dự đoán chính xác độ lớn lợi suất 20 phiên là rất khó; mô hình chỉ xếp hạng cổ phiếu ở mức yếu. Chi tiết ở mục 16 của notebook và hình trong `report/bt4/`.

## 5. Demo Streamlit

App dùng sẵn mô hình trong `models/` và dữ liệu trong `data/app/` (đã có trong repo), **không cần chạy lại notebook**:

```bash
streamlit run app/streamlit_app.py
```

App có 3 tab: dự đoán theo mã, so sánh 11 ngành, thông tin mô hình. Ở thanh bên có thể chọn tải dữ liệu mới từ Yahoo Finance (cần Internet). Kết quả chỉ phục vụ học tập, không phải khuyến nghị đầu tư.

## 6. Cấu trúc thư mục

```text
sp500-stock-price-analysis/
├── app/
│   └── streamlit_app.py          # Demo Streamlit (BT4)
├── data/
│   ├── raw/                      # data_raw.csv (tải về, không đưa lên git)
│   ├── processed/                # data_processed.csv, gspc_historical.csv, data_clean.csv (không đưa lên git)
│   ├── dashboard/                # Hình biểu đồ BT3
│   └── app/                      # Dữ liệu nhỏ cho app Streamlit
├── docs/
│   ├── Project_Charter.md
│   ├── Data_Dictionary.md
│   └── Peer_Review.md
├── models/                       # Mô hình đã huấn luyện (.joblib) + model_info.json
├── notebooks/                    # BT1 → BT4
├── report/
│   ├── outliers_report.csv       # Danh sách điểm ngoại lai (BT3)
│   └── bt4/                      # Hình và bảng kết quả BT4
├── scripts/
│   ├── download_kaggle.py
│   ├── data_pipeline.py
│   ├── download_gspc.py
│   ├── add_gics_sector.py
│   ├── bt4_features.py           # Hàm tạo feature dùng chung cho notebook BT4 và app
│   └── run_scripts.py            # Chạy toàn bộ bước tải và xử lý dữ liệu
├── slides/                       # Slide thuyết trình
├── requirements.txt
└── README.md
```

## 7. Tài liệu

- `docs/Project_Charter.md` – Project Charter (BT1)
- `docs/Data_Dictionary.md` – Mô tả các biến dữ liệu (BT2)
- `docs/Peer_Review.md` – Ghi nhận peer review (BT3)
