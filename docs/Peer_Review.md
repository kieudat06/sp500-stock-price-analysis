# Peer Review – Bài tập 3: EDA & Trực quan hóa dữ liệu

> **Đề tài:** S&P 500 Stock Price Analysis – Phân tích giá cổ phiếu thuộc chỉ số S&P 500 giai đoạn 2016–2026
---

## 1. Thông tin chung

| Mục | Nội dung |
|---|---|
| Tên nhóm / Mã nhóm | 3 |
| Nhóm review chéo với | 5 |
| Ngày thực hiện peer review | 18/12/2026 |
| Sản phẩm được review | `BT3_Visualization.ipynb` (thư mục gốc repo), `notebooks/BT3_EDA_explore.ipynb`, hình trong `data/dashboard/` |
| Repo | https://github.com/kieudat06/sp500-stock-price-analysis |

### Thành viên nhóm

| STT | Họ và tên | MSSV | Vai trò / Nhiệm vụ chính trong Bài tập 3 | Tỉ lệ đóng góp (%) |
|---|---|---|---|---|
| 1 | Kiều Trung Đạt | 24648621 | Hiện thực hóa các biểu đồ | 100 |
| 2 | Nguyễn Thị Mỹ Quyên | 24650281 | Đề xuất biểu đồ | 100 |
| 3 | Nguyễn Hương Duyên | 24649651 | Lên ý tưởng | 80 |
| 4 | Nguyễn Hoàng Đức Anh | 24649531  | Đưa ra nhận xét | 80 |
| 5 | Nguyễn Thành An | 24669441 | Đưa ra nhận xét | 75 |
| 6 | Hà Huy Dũng | 24670401 | Lên ý tưởng | 85 |

---

## 2. Phản hồi nhận được từ nhóm bạn

Ghi lại nguyên văn hoặc tóm tắt từng góp ý, sau đó ghi rõ nhóm quyết định thế nào.

| # | Biểu đồ / phần được góp ý | Nội dung góp ý | Quyết định (Chấp nhận / Chấp nhận một phần / Không chấp nhận) | Lý do | Điều chỉnh đã làm (vị trí trong notebook) |
|---|---|---|---|---|---|
| 1 | Histogram theo ngày/tháng | Không đánh giá được trực quan bộ dữ liệu lớn trải dài nhiều ngày | Bỏ | Khó khai thác đánh giá | Đã loại bỏ khỏi notebook |


---

## 3. Nhật ký điều chỉnh lựa chọn biểu đồ

Bảng dưới ghi lại các thay đổi **thực tế** từ danh sách 7 biểu đồ đề xuất ban đầu đến bộ biểu đồ hiện có trong `BT3_Visualization.ipynb`. Cột **"Nguồn góp ý"** để nhóm điền: *Nhóm …* (peer review), *Giảng viên*, hoặc *Nhóm tự rà soát*.

### 3.1 Danh sách ban đầu

1. Biểu đồ tăng trưởng dựa trên ^GSPC
2. Lợi suất theo năm
3. Histogram theo ngày/tháng (tương tác)
4. Khối lượng giao dịch trong khoảng ngày A–B (tương tác)
5. Heatmap tương quan (top 20 / theo ngành)
6. Chọn năm để so sánh hiệu suất các ngành GICS
7. Chọn một giai đoạn, so sánh diễn biến 11 ngành trên cùng biểu đồ (tương tác)

### 3.2 Các thay đổi

| # | Trước | Sau (mục trong notebook) | Lý do điều chỉnh | Nguồn góp ý |
|---|---|---|---|---|
| 1 | Tăng trưởng của riêng ^GSPC | **I.1** Tăng trưởng tích lũy của 1 USD theo 3 chiến lược: S&P 500, chia đều 11 ngành, danh mục ít dao động nhất (Plotly, trục log) | Chỉ vẽ ^GSPC thì chỉ mô tả thị trường. So sánh với các chiến lược giúp trả lời câu hỏi "nên đầu tư thế nào". Trục log để các giai đoạn tăng/giảm cùng tỉ lệ trông như nhau. | …… |
| 2 | Lợi suất theo năm (chưa chọn loại biểu đồ) | **I.2** Bar chart, cột xanh cho năm tăng và đỏ cho năm giảm | Dữ liệu theo năm là các nhóm rời rạc nên dùng cột, không dùng đường. Màu xanh/đỏ giúp nhận ra ngay các năm giảm (2018, 2022). Năm chưa đủ dữ liệu cần ghi rõ là YTD. | …… |
| 3 | Histogram theo ngày/tháng | **I.3** Histogram **lợi suất ngày** + đường KDE (về sau đã bỏ, xem dòng 10) | Histogram giá không có ý nghĩa vì giá thay đổi theo thời gian. Histogram lợi suất cho thấy phân phối có đuôi dày, tức ngày biến động mạnh xảy ra nhiều hơn phân phối chuẩn. | …… |
| 4 | Khối lượng giao dịch (số cổ phiếu) trong khoảng A–B | **II.1** Dual-axis: đường volatility 30 ngày + cột giá trị giao dịch ước tính (Close × Volume) | Số cổ phiếu không so sánh được giữa các mã có giá khác nhau, nên dùng giá trị giao dịch. Đặt cạnh volatility để thấy rủi ro và thanh khoản cùng tăng khi thị trường hoảng loạn (3/2020, 2022). | …… |
| 5 | Heatmap tương quan top 20 mã / theo ngành | **III.3** Heatmap tương quan 11 ngành, tính trên lợi suất ngày | Repo không có dữ liệu vốn hóa nên không chọn được "top 20" đúng nghĩa. Tính trên lợi suất thay vì giá để tránh tương quan giả do cùng xu hướng tăng. | …… |
| 6 | Chọn 1 năm để so sánh hiệu suất ngành | **III.1** Heatmap lợi suất Ngành × Năm | Heatmap cho thấy tất cả các năm cùng lúc, thấy được ngành dẫn đầu luân chuyển qua các năm mà không cần thao tác chọn năm. | …… |
| 7 | So sánh 11 ngành trong 1 giai đoạn | **III.2** Multi-line chart (Plotly), mỗi ngành chuẩn hóa về mốc 100 ở đầu giai đoạn | Giữ ý tưởng. Chuẩn hóa về 100 để các ngành xuất phát cùng một mốc, so sánh công bằng. Giai đoạn chọn bằng hai biến `NGAY_A`, `NGAY_B`. | …… |
| 8 | (chưa có) | **Bổ sung:** I.4 Drawdown (underwater area chart), II.2 Box plot lợi suất 11 ngành, IV Scatter rủi ro – lợi nhuận + Pie tỉ trọng danh mục ít dao động nhất | Gắn biểu đồ với các chỉ số đã chọn (Max Drawdown, Volatility, Sharpe, danh mục tối thiểu phương sai) để trả lời câu hỏi rủi ro và phân bổ vốn. | …… |
| 9 | (chưa có) | **Bổ sung:** A.1 Số mã theo ngành, V.1 Treemap lợi suất 1 năm từng mã, V.2 Cặp mã biến động cùng nhau, VI.1–VI.3 biểu đồ feature engineering | Treemap Plotly đáp ứng yêu cầu biểu đồ tương tác. Phần V trả lời câu hỏi ở cấp từng mã. Phần VI nối sang Bài tập 4. | …… |
| 10 | I.3 Histogram lợi suất ngày và II.2 Box plot 11 ngành | Đã bỏ khỏi `BT3_Visualization.ipynb` (commit `d6339da`, 18/12/2026) | …… | …… |

---

## 4. Góp ý nhóm mình gửi cho nhóm bạn

| # | Biểu đồ / phần của nhóm bạn | Góp ý của nhóm mình |
|---|---|---|
| 1 | Heatmap tương quan | Điều chỉnh về 1 dạng thống nhất (ngành/ mã) |

---

## 5. Tổng kết và rút kinh nghiệm

- **Thay đổi quan trọng nhất sau peer review:** Đã thay đổi format biểu đồ, rút ngắn 14 về 10 biểu đồ
- **Việc cần làm tiếp ở Bài tập 4:** Chọn mô hình và tiến hành train
