# sp500-stock-price-analysis

# S&P 500 Stock Price Analysis

Dự án phân tích dữ liệu giá cổ phiếu thuộc chỉ số S&P 500 trong giai đoạn 2016–2026 bằng Python.

## 1. Cài đặt dự án

Clone repository:

```bash
git clone https://github.com/kieudat06/sp500-stock-price-analysis.git
cd sp500-stock-price-analysis
```

Cài đặt các thư viện cần thiết:

```bash
pip install -r requirements.txt
```

## 2. Chạy nhanh toàn bộ quy trình (1 lệnh)

Sau khi cài thư viện và chuẩn bị Kaggle token (mục 3), chỉ cần chạy từ thư mục gốc:

```bash
python run_all.py
```

`run_all.py` sẽ chạy lần lượt 4 bước:

| Bước | Script | Việc làm | Kết quả |
| ---- | ------ | -------- | ------- |
| 0 | `scripts/download_kaggle.py` | Tải dữ liệu gốc từ Kaggle | `data/raw/data_raw.csv` |
| 1 | `scripts/data_pipeline.py` | Lọc dữ liệu từ 01/01/2016 | `data/processed/data_processed.csv` |
| 2 | `scripts/download_gspc.py` | Tải chỉ số S&P 500 (`^GSPC`) từ Yahoo Finance | `data/processed/gspc_historical.csv` |
| 3 | `scripts/add_gics_sector.py` | Thêm cột `GICS_Sector` | ghi đè `data/processed/data_processed.csv` |

Một số tùy chọn:

```bash
python run_all.py --tu-buoc 2   # chạy tiếp từ bước 2 (ví dụ khi bước 2 bị lỗi mạng)
python run_all.py --force       # tải lại dữ liệu Kaggle dù đã có data_raw.csv
```

Nếu một bước bị lỗi, chương trình dừng lại, in lý do bằng tiếng Việt và gợi ý lệnh để chạy tiếp từ đúng bước đó.

**Lưu ý:** Cả 3 bước 0, 2, 3 đều cần Internet. Bước 3 truy vấn ngành của từng mã nên có thể mất vài phút.

## 3. Lấy Kaggle API token (chỉ làm 1 lần)

Bước 0 cần token Kaggle để tải dữ liệu tự động.

1. Đăng nhập https://www.kaggle.com (tạo tài khoản miễn phí nếu chưa có).
2. Vào https://www.kaggle.com/settings, kéo xuống mục **API**.
3. Chọn **một** trong hai cách:
   * **Cách A (khuyên dùng):** bấm **Generate New Token**, copy chuỗi token (dạng `KGAT_...`), tạo file `kaggle_token.txt` ở thư mục gốc dự án và dán chuỗi đó vào.
   * **Cách B:** bấm **Create Legacy API Key**, trình duyệt tải về file `kaggle.json`. Chép file này vào thư mục gốc dự án.

```text
sp500-stock-price-analysis/
├── kaggle_token.txt   <- Cách A
├── kaggle.json        <- hoặc Cách B
└── run_all.py
```

Nếu chưa tạo file, khi chạy script sẽ hỏi để bạn dán token trực tiếp và có thể lưu lại cho lần sau. Script cũng dùng được token đã có sẵn trên máy (`~/.kaggle/kaggle.json`, `~/.kaggle/access_token` hoặc biến môi trường `KAGGLE_API_TOKEN`).

> ⚠️ `kaggle_token.txt` và `kaggle.json` đã nằm trong `.gitignore` nên không bị đẩy lên GitHub. Không gửi token cho người khác.

## 4. Chạy riêng từng bước

Mỗi script vẫn chạy độc lập được (từ thư mục gốc dự án):

```bash
python scripts/download_kaggle.py   # Bước 0: tải data_raw.csv (thêm --force để tải lại)
python scripts/data_pipeline.py     # Bước 1: lọc dữ liệu từ năm 2016
python scripts/download_gspc.py     # Bước 2: tải chỉ số ^GSPC
python scripts/add_gics_sector.py   # Bước 3: thêm cột GICS_Sector
```

### Bước 0: Tải dữ liệu gốc từ Kaggle

* Tải bộ dữ liệu [S&P 500 Historical Data](https://www.kaggle.com/datasets/jacksaleeby/s-and-p500-historical-data) bằng Kaggle API.
* Giải nén, đổi tên file CSV thành `data_raw.csv` và đặt vào `data/raw/`.
* Kiểm tra file có đủ các cột `Ticker, Date, Open, High, Low, Close, Adj Close, Volume`.
* Nếu đã có `data/raw/data_raw.csv` thì bỏ qua (không tải lại).

> Không dùng được Kaggle API? Có thể tải tay file trên Kaggle, giải nén, đổi tên thành `data_raw.csv` và đặt vào `data/raw/`. Bước 0 sẽ tự bỏ qua.

### Bước 1: Lọc dữ liệu từ năm 2016

* Đọc dữ liệu từ `data/raw/data_raw.csv`.
* Chuyển đổi cột `Date` sang định dạng ngày tháng.
* Kiểm tra ngày không hợp lệ.
* Lọc dữ liệu từ ngày 01/01/2016 trở đi và lưu vào `data/processed/data_processed.csv`.

### Bước 2: Tải dữ liệu chỉ số S&P 500

Dùng thư viện `yfinance` tải dữ liệu lịch sử của chỉ số S&P 500 (`^GSPC`) từ Yahoo Finance, lưu vào `data/processed/gspc_historical.csv`.

### Bước 3: Bổ sung thông tin ngành GICS

* Đọc `data/processed/data_processed.csv`.
* Truy vấn ngành của từng mã cổ phiếu từ Yahoo Finance và ánh xạ sang mã ngành của dự án (`IT`, `FIN`, `HC`, ...).
* Thêm cột `GICS_Sector` và ghi đè lại `data/processed/data_processed.csv`.

Một số mã có thể không lấy được ngành từ Yahoo Finance; các mã đã biết được điền tay trong script.

## 5. Kết quả sau khi chạy

```text
sp500-stock-price-analysis/
├── data/
│   ├── raw/
│   │   └── data_raw.csv
│   └── processed/
│       ├── data_processed.csv
│       └── gspc_historical.csv
├── scripts/
│   ├── download_kaggle.py
│   ├── data_pipeline.py
│   ├── download_gspc.py
│   └── add_gics_sector.py
├── run_all.py
├── requirements.txt
└── README.md
```

| File                  | Nội dung                                          |
| --------------------- | ------------------------------------------------- |
| `data_raw.csv`        | Dữ liệu cổ phiếu gốc tải từ Kaggle                |
| `data_processed.csv`  | Dữ liệu cổ phiếu từ năm 2016, có cột `GICS_Sector` |
| `gspc_historical.csv` | Dữ liệu lịch sử chỉ số S&P 500                    |

Sau đó mở `notebooks/BT3_EDA.ipynb` để làm sạch dữ liệu và tạo `data/processed/data_clean.csv`.
