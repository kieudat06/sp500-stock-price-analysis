# PROJECT CHARTER – SP500 Stock Price Analysis & Forecasting

**Nhóm 3** · Học phần Lập trình Phân tích Dữ liệu · Repo: https://github.com/kieudat06/sp500-stock-price-analysis · Chi tiết: `notebooks/BT1_ProjectCharter.ipynb`

| Thành phần | Nội dung |
|---|---|
| **Domain** | Thị trường chứng khoán Mỹ – cổ phiếu thuộc chỉ số S&P 500 |
| **Vấn đề** | Giá cổ phiếu biến động mạnh theo phiên. Nhà đầu tư cần biết rủi ro – lợi nhuận của từng mã/ngành và liệu dữ liệu quá khứ có giúp chọn mã tốt hơn trong 1 tháng tới. |
| **Business Question** | Các đặc trưng từ dữ liệu giá và khối lượng đến ngày *t* có dự đoán được **lợi suất 20 phiên tới** của cổ phiếu hay không? Mức dự đoán được ở cấp mã, ngành và chỉ số S&P 500 khác nhau thế nào? |
| **Target** | `Future_Return_20D = Close(t+20) / Close(t) − 1` – hồi quy (regression). Không chọn `Close(t+1)` vì giá ngày mai ≈ giá hôm nay cho R² ≈ 0,99 "ảo", và giá không so sánh được giữa các mã. |
| **Dữ liệu** | Kaggle *S&P 500 OHLCV Stock Data*: 2,7 triệu dòng × 8 biến (`Ticker, Date, Open, High, Low, Close, Adj Close, Volume`), 472 mã, 2000–2026. Bổ sung từ Yahoo Finance: ngành `GICS_Sector`, chỉ số `^GSPC`. |
| **Phạm vi** | 472 mã, 04/01/2016 – 20/02/2026 (1.165.672 dòng). Chia dữ liệu theo thời gian: học 2016–2022, kiểm tra 2023 trở đi. Ngoài phạm vi: tin tức, lãi suất, báo cáo tài chính. Mục đích học tập, không phải khuyến nghị đầu tư. |
| **Phương pháp & đánh giá** | Kiểm tra chất lượng → EDA (rủi ro, 11 ngành) → feature engineering → Baseline, Random Forest, LightGBM. Chỉ số: MAE, RMSE, R² (kèm tỉ lệ đúng chiều, IC). |
| **Khả thi** | Vượt yêu cầu ≥ 5.000 dòng, ≥ 8 biến; dữ liệu dạng file/API có cấu trúc, không cần cào web; không có giá trị thiếu hay dòng trùng (kiểm tra ban đầu). |
| **Nguồn dự phòng** | (1) **Yahoo Finance** qua `yfinance` – đủ OHLCV theo mã; rủi ro: API không chính thức, có thể bị chặn tạm (429). (2) **Alpha Vantage** – API Time Series Daily; rủi ro: cần API key, giới hạn lượt gọi. |
| **Sản phẩm** | Notebook BT1–BT4, dữ liệu đã xử lý, Data Dictionary, 10 biểu đồ + insight, mô hình, app demo Streamlit, báo cáo, slide. |

**Rủi ro dữ liệu chính và cách xử lý**

| Rủi ro | Cách xử lý |
|---|---|
| Data leakage (dùng thông tin tương lai) | Đặc trưng chỉ dùng dữ liệu đến ngày *t*; chia train/test theo thời gian, có khoảng cách 20 phiên |
| Nguồn chính không truy cập được / đổi cấu trúc | Chuyển sang Yahoo Finance hoặc Alpha Vantage; script kiểm tra đủ cột trước khi xử lý |
| Lợi suất rất nhiễu, mô hình chỉ nhỉnh hơn baseline | Luôn so với baseline, đánh giá thêm khả năng xếp hạng (IC), báo cáo trung thực |
| Survivorship bias (chỉ có mã đang trong S&P 500) | Ghi rõ trong phần hạn chế |

**Kế hoạch:** Tuần 4 Charter → Tuần 7 thu thập & Data Dictionary → Tuần 8 EDA & insight → Tuần 9 mô hình & app → sau Tuần 9 báo cáo, slide, peer review.

**Phân công vai trò (nhóm điền)**

| Thành viên (MSSV) | Vai trò chính |
|---|---|
| Kiều Trung Đạt (24648621) | …… |
| Nguyễn Thị Mỹ Quyên (24650281) | …… |
| Nguyễn Hương Duyên (24649651) | …… |
| Nguyễn Hoàng Đức Anh (24649531) | …… |
| Nguyễn Thành An (24669441) | …… |
| Hà Huy Dũng (24670401) | …… |

**Elevator pitch:** Chỉ từ giá và khối lượng quá khứ của 472 cổ phiếu S&P 500, có đoán được mã nào tăng nhiều hơn trong 1 tháng tới không? Nhóm phân tích rủi ro – lợi nhuận theo 11 ngành và so sánh Random Forest, LightGBM với baseline, chia dữ liệu theo thời gian để tránh "nhìn trước tương lai".
