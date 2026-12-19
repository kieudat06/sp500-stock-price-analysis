# DATA DICTIONARY – S&P 500 HISTORICAL STOCK DATA

## 1. Thông tin tổng quan

| Thuộc tính | Mô tả |
|---|---|
| Tên bộ dữ liệu | S&P 500 OHLCV Stock Data |
| Nguồn chính | Kaggle – jacksaleeby: https://www.kaggle.com/datasets/jacksaleeby/s-and-p500-historical-data |
| Nguồn bổ sung | Yahoo Finance (thư viện `yfinance`): chỉ số `^GSPC` và ngành GICS của từng mã |
| Lĩnh vực | Tài chính – Thị trường chứng khoán Mỹ |
| Tần suất | Theo ngày giao dịch |
| Đơn vị quan sát | 1 dòng = 1 mã cổ phiếu tại 1 ngày giao dịch (khóa: `Ticker` + `Date`) |
| Dữ liệu gốc | `data/raw/data_raw.csv`: 2.703.531 dòng × 8 biến, 472 mã, 03/01/2000 → 20/02/2026 |
| Dữ liệu sau tổ chức | `data/processed/data_processed.csv`: 1.165.672 dòng × 9 biến, 472 mã, 04/01/2016 → 20/02/2026 |
| Dữ liệu sau làm sạch (BT3) | `data/processed/data_clean.csv` |

## 2. Danh sách file dữ liệu

| File | Thư mục | Tạo bởi | Nội dung |
|---|---|---|---|
| `data_raw.csv` | `data/raw/` | `scripts/download_kaggle.py` | Dữ liệu gốc tải từ Kaggle, giữ nguyên |
| `gics_sector_map.csv` | `data/raw/` | `scripts/add_gics_sector.py` | Ngành của từng mã + cột `Nguon` (Yahoo Finance / Điền tay) |
| `data_raw.parquet`, `data_raw.json` | `data/raw/` | `notebooks/BT2_DataCollection.ipynb` | Bản Parquet và JSON Lines của dữ liệu gốc, dùng để so sánh định dạng |
| `data_processed.csv` | `data/processed/` | `scripts/data_pipeline.py` + `scripts/add_gics_sector.py` | Dữ liệu từ 2016, có thêm cột `GICS_Sector` |
| `gspc_historical.csv` | `data/processed/` | `scripts/download_gspc.py` | Lịch sử chỉ số S&P 500 (`^GSPC`) |
| `bt2_chat_luong_du_lieu.xlsx` | `report/` | `notebooks/BT2_DataCollection.ipynb` | Các bảng đánh giá chất lượng dữ liệu (Excel) |

Các file trong `data/raw/` và `data/processed/` không đưa lên GitHub vì dung lượng lớn; chạy `python scripts/run_scripts.py` để tạo lại.

## 3. Từ điển dữ liệu – `data_processed.csv` (cổ phiếu)

| Tên biến | Kiểu dữ liệu | Đơn vị | Ý nghĩa | Nguồn gốc |
|---|---|---|---|---|
| Ticker | string (category) | Không có | Mã cổ phiếu của doanh nghiệp (ví dụ `AAPL`) | Kaggle |
| Date | datetime64 (đọc CSV là chuỗi `YYYY-MM-DD`) | Ngày | Ngày diễn ra phiên giao dịch | Kaggle |
| Open | float64 | USD/cổ phiếu | Giá mở cửa (đã điều chỉnh, xem ghi chú) | Kaggle |
| High | float64 | USD/cổ phiếu | Giá cao nhất trong phiên | Kaggle |
| Low | float64 | USD/cổ phiếu | Giá thấp nhất trong phiên | Kaggle |
| Close | float64 | USD/cổ phiếu | Giá đóng cửa, **đã điều chỉnh theo cổ tức và chia tách** | Kaggle |
| Adj Close | float64 | USD/cổ phiếu | Giá đóng cửa điều chỉnh; trong bộ dữ liệu này **giống hệt `Close`** ở 100% số dòng | Kaggle |
| Volume | int64 | Cổ phiếu | Số cổ phiếu được giao dịch trong phiên (không phải giá trị USD) | Kaggle |
| GICS_Sector | string (category) | Không có | Ngành cấp 1 theo chuẩn GICS, mã hóa: `IT, IND, FIN, CD, HC, CS, RE, UT, MAT, COM, EN` | Yahoo Finance (467 mã), điền tay (5 mã) |

**Mã ngành GICS:** IT = Công nghệ thông tin, IND = Công nghiệp, FIN = Tài chính, CD = Tiêu dùng không thiết yếu, HC = Chăm sóc sức khỏe, CS = Tiêu dùng thiết yếu, RE = Bất động sản, UT = Tiện ích, MAT = Nguyên vật liệu, COM = Dịch vụ truyền thông, EN = Năng lượng.

**Ghi chú về giá:** Đối chiếu 5 mã (AAPL, MSFT, JPM, XOM, NVDA) với Yahoo Finance cho thấy giá ngày 20/02/2026 khớp đúng, còn giá các ngày cũ khớp với `Adj Close` của Yahoo (lệch 0,3–2%) chứ không khớp `Close` chưa điều chỉnh (lệch tới 19% với XOM). Vì vậy `Close` của Kaggle là giá **đã điều chỉnh cổ tức và chia tách**, phù hợp để tính lợi suất.

## 4. Từ điển dữ liệu – `gspc_historical.csv` (chỉ số S&P 500)

2.716 dòng × 8 biến, 04/01/2016 → 21/10/2026. Tên cột viết thường.

| Tên biến | Kiểu dữ liệu | Đơn vị | Ý nghĩa | Nguồn gốc |
|---|---|---|---|---|
| date | datetime64 | Ngày | Ngày giao dịch | Yahoo Finance |
| open, high, low, close | float64 | Điểm chỉ số | Giá trị mở cửa, cao nhất, thấp nhất, đóng cửa của chỉ số | Yahoo Finance |
| adj_close | float64 | Điểm chỉ số | Đóng cửa điều chỉnh (với chỉ số thì bằng `close`) | Yahoo Finance |
| volume | int64 | Cổ phiếu | Tổng khối lượng giao dịch của các mã trong chỉ số | Yahoo Finance |
| ticker | string | Không có | Luôn là `^GSPC` | Thêm trong script |

## 5. Quy trình thu thập và tổ chức

Chạy `python scripts/run_scripts.py` ở thư mục gốc (chi tiết trong README):

1. `scripts/download_kaggle.py`: tải bộ dữ liệu công khai từ Kaggle (không cần token), kiểm tra đủ cột, lưu `data/raw/data_raw.csv`.
2. `scripts/data_pipeline.py`: chuyển `Date` sang kiểu ngày, báo lỗi nếu có ngày sai, giữ dữ liệu từ 01/01/2016, lưu `data/processed/data_processed.csv`.
3. `scripts/download_gspc.py`: tải `^GSPC` từ Yahoo Finance (tự thử lại 3 lần khi mất mạng).
4. `scripts/add_gics_sector.py`: tra ngành từng mã trên Yahoo Finance, mã không tra được thì điền tay; lưu bảng ngành kèm nguồn vào `data/raw/gics_sector_map.csv` rồi thêm cột `GICS_Sector`.

Dữ liệu gốc trong `data/raw/` không bị sửa, nên luôn có thể tái lập lại toàn bộ quá trình.

## 6. Đánh giá chất lượng dữ liệu ban đầu

Kết quả thực tế từ `notebooks/BT2_DataCollection.ipynb` (mục 2), tính trên dữ liệu thô 2.703.531 dòng:

| Kiểm tra | Kết quả | Hướng xử lý ở BT3 |
|---|---|---|
| Giá trị thiếu | 0% ở cả 8 cột | Vẫn giữ bước kiểm tra |
| Dòng trùng hoàn toàn / trùng (`Ticker`, `Date`) | 0 / 0 | Giữ bước `drop_duplicates` |
| Kiểu dữ liệu chưa nhất quán | `Date` đọc từ CSV là chuỗi; 0 ngày sai định dạng | Chuyển sang `datetime64` khi đọc |
| Giá ≤ 0, `High < Low`, `Volume < 0` | 0 dòng | – |
| `Open`/`Close` nằm ngoài [`Low`, `High`] | 1 dòng | Gắn cờ, xem lại |
| `Volume = 0` | 4.398 dòng (0,16%) ở 30 mã; từ 2016 còn 1.889 dòng ở 15 mã | Kiểm tra từng mã, không tính chỉ báo từ ngày không giao dịch |
| `Adj Close` khác `Close` | 0 dòng (2 cột giống hệt) | Chỉ dùng 1 cột giá |
| Lợi suất 1 ngày vượt ±50% (từ 2016) | 7 ngày | Phát hiện ngoại lai (IQR), gắn cờ chứ không xóa |
| Mã không đủ lịch sử (từ 2016) | 36/472 mã có ít hơn 2.548 phiên (ít nhất 256 phiên) | Ghi chú khi so sánh nhiều năm |
| `^GSPC` so với cổ phiếu | `^GSPC` kéo dài đến 21/10/2026, cổ phiếu dừng ở 20/02/2026 | Cắt theo ngày cuối của cổ phiếu khi ghép |

Bảng chi tiết được lưu trong `report/bt2_chat_luong_du_lieu.xlsx`.

## 7. Hạn chế của bộ dữ liệu

- Danh sách 472 mã là danh sách S&P 500 tại thời điểm tác giả thu thập, nên thiếu các công ty đã bị loại khỏi chỉ số (survivorship bias).
- Giá đã điều chỉnh theo cổ tức tại ngày thu thập; nếu tải lại sau này, giá các ngày cũ có thể lệch nhẹ.
- Ngành GICS lấy theo phân loại hiện tại của Yahoo Finance, không phản ánh việc đổi ngành trong quá khứ.
- Dữ liệu chưa có yếu tố vĩ mô, tin tức hay báo cáo tài chính.

## 8. Tài liệu tham khảo

- Saleeby, J. (n.d.). *S&P 500 OHLCV Stock Data* [Data set]. Kaggle. https://www.kaggle.com/datasets/jacksaleeby/s-and-p500-historical-data
- Yahoo Finance, truy cập qua thư viện `yfinance`: https://finance.yahoo.com
