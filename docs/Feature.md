# Giải thích feature BT4

- Feature ngày *t* chỉ dùng dữ liệu **đến ngày t**. Target: `Future_Return_20D = Close(t+20)/Close(t) − 1`.
- Số trong ngoặc = tương quan Spearman với Target trên tập Train. **+** là feature cao thì lợi suất 20 phiên sau thường cao, **−** là ngược lại. Mọi giá trị < 0,13 (yếu, bình thường với chứng khoán).
- Ban đầu 31 feature số (7 nhóm: lợi suất, lag, xu hướng SMA/EMA, động lượng, biến động, thanh khoản, thị trường chung) + ngành. Sau VIF còn **20**.

## 1. 20 feature được giữ

**Lợi suất và độ trễ**
1. `Return_1D`: hôm nay tăng/giảm bao nhiêu % (−0,021)
2. `Return_60D`: lợi suất 3 tháng, top 3 quan trọng (−0,054)
3. `Return_1D_Lag1`: lợi suất hôm qua (−0,008)
4. `Return_1D_Lag2`: lợi suất hôm kia (−0,012)
5. `Return_5D_Lag5`: lợi suất tuần trước (−0,039)
6. `Return_20D_Lag20`: lợi suất tháng trước (−0,019)

**Động lượng**
7. `RSI_14`: "nhiệt kế" 0–100, >70 là quá nóng (−0,079)
8. `MACD`: trung bình 12 phiên so với 26 phiên, đại diện cả nhóm SMA/EMA đã bỏ (−0,069)

**Biến động (rủi ro)**
9. `Volatility_20D`: độ rung lắc giá 1 tháng (+0,106)
10. `Volatility_60D`: độ rung lắc giá 3 tháng (**+0,120**)
11. `Range_20D`: biên độ cao–thấp trung bình mỗi phiên (**+0,117**)

**Thanh khoản**
12. `Volume_Ratio_20D`: khối lượng hôm nay gấp mấy lần bình thường (−0,012)
13. `Log_Dollar_Volume_20D`: lượng tiền giao dịch mỗi ngày, tức quy mô mã (−0,010)
14. `Log_Amihud_20D`: độ khó mua bán, cao là kém thanh khoản (+0,072)

**Thị trường chung (^GSPC)**
15. `GSPC_Return_1D`: thị trường hôm nay (−0,024)
16. `GSPC_Return_5D`: thị trường tuần này (−0,059)
17. `GSPC_Return_20D`: thị trường tháng này (−0,078)
18. `GSPC_Volatility_20D`: thị trường hoảng loạn hay yên ả (giống VIX), **quan trọng nhất** (+0,116)
19. `GSPC_Close_vs_SMA50`: S&P 500 cao hơn trung bình 50 phiên bao nhiêu %, top 3 (−0,088)
20. `Beta_60D`: thị trường đi 1% thì mã đi bao nhiêu % (+0,026)

\+ `GICS_Sector`: 11 ngành, One-Hot thành 11 cột 0/1.

**Top 3 quan trọng** (RF và LightGBM): `GSPC_Volatility_20D`, `GSPC_Close_vs_SMA50`, `Return_60D`. Bối cảnh thị trường quan trọng hơn thông tin riêng của mã.

## 2. 11 feature bị bỏ

| Biến | Lý do | Thông tin còn ở |
|---|---|---|
| `MACD_Signal` | = MACD − MACD_Hist (VIF ∞) | `MACD` |
| `Relative_Return_20D` | = Return_20D − GSPC_Return_20D (VIF ∞) | `GSPC_Return_20D` |
| `Close_vs_EMA12` | trùng Close_vs_SMA10 (r = 0,965), VIF 1.031 | `MACD` |
| `Close_vs_EMA26` | trùng Close_vs_SMA20 (r = 0,959), VIF 953 | `MACD` |
| `MACD_Hist` | VIF 16,1 | `MACD` |
| `Return_5D` | VIF 17,6 | các Return_1D, `Return_5D_Lag5` |
| `Close_vs_SMA10` | VIF 81,7 | `RSI_14`, `MACD` |
| `Close_vs_SMA20` | VIF 26,3 | `MACD`, `RSI_14` |
| `SMA10_vs_SMA50` | VIF 23,0 | `MACD` |
| `Return_20D` | VIF 16,9 | `Return_60D`, `Return_20D_Lag20` |
| `Close_vs_SMA50` | VIF 13,6 | `Return_60D`, `MACD` |

7/11 biến bị bỏ thuộc nhóm SMA/EMA vì cùng trả lời "giá cao hơn trung bình bao nhiêu". `MACD` đủ đại diện.

## 3. VIF

- **VIF = 1/(1 − R²)**, với R² là mức các biến khác đoán ra biến đó. VIF 1 là không trùng, VIF 10 là trùng 90% (ngưỡng nghiêm trọng), VIF ∞ là trùng 100%.
- **Vì sao bỏ dù mô hình cây không lỗi:** biến trùng làm chia nhỏ feature importance (khó giải thích), train chậm hơn và dễ học nhiễu.
- **Cách bỏ (chỉ trên Train):** (1) bỏ 4 biến trùng 100% hoặc EMA trùng SMA; (2) lặp lại: trong các biến VIF > 10, bỏ biến tương quan với Target thấp nhất, cho đến khi mọi VIF ≤ 10 (bỏ 7 biến). Kết quả: **31 → 20, VIF lớn nhất 8,68**.

**Kiểm tra** (LightGBM, Validation 2022):

| Bộ feature | RMSE | Đúng chiều | Thời gian train |
|---|---|---|---|
| 31 feature | 0,1135 | 46,6% | 3,7 s |
| 20 feature | **0,1134** | **47,3%** | **2,8 s** |

Không kém đi, nhanh hơn khoảng 25%.
