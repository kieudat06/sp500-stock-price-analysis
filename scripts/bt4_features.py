"""
BT4 – HÀM TẠO FEATURE VÀ TARGET DÙNG CHUNG

File này được dùng ở HAI nơi:
    1. notebooks/BT4_Model.ipynb  (huấn luyện mô hình)
    2. app/streamlit_app.py       (demo dự đoán)

Vì cả hai nơi gọi CÙNG một hàm nên feature lúc huấn luyện và lúc dự đoán
luôn được tính giống hệt nhau (tránh lệch feature giữa notebook và app).

Nguyên tắc chống rò rỉ dữ liệu (data leakage):
    - Mọi feature tại ngày t chỉ dùng dữ liệu từ ngày t trở về trước
      (rolling / ewm / shift(k) với k >= 0).
    - Chỉ có TARGET dùng giá tương lai: Close(t+20) / Close(t) - 1.
      Target không bao giờ được đưa vào danh sách feature.
"""

import numpy as np
import pandas as pd

# ===== Các hằng số dùng chung =====
TRADING_DAYS_PER_YEAR = 252     # số phiên giao dịch trong 1 năm (giống BT3)
HORIZON = 20                    # dự đoán lợi suất 20 phiên tiếp theo
WARMUP_DAYS = 60                # cửa sổ dài nhất dùng để tính feature (60 phiên)
TARGET_COLUMN = "Future_Return_20D"

# Mã ngành (giống BT3_EDA_dashboard) -> tên tiếng Việt
SECTOR_NAMES = {
    "EN": "Năng lượng",
    "MAT": "Nguyên vật liệu",
    "IND": "Công nghiệp",
    "CS": "Tiêu dùng thiết yếu",
    "CD": "Tiêu dùng không thiết yếu",
    "HC": "Y tế",
    "FIN": "Tài chính",
    "IT": "Công nghệ thông tin",
    "COM": "Dịch vụ truyền thông",
    "UT": "Tiện ích",
    "RE": "Bất động sản",
}

# ===== Danh sách feature theo nhóm =====
# (Danh sách cuối cùng sau khi xét đa cộng tuyến nằm trong notebook BT4, mục 2.)
RETURN_FEATURES = ["Return_1D", "Return_5D", "Return_20D", "Return_60D"]
LAG_FEATURES = ["Return_1D_Lag1", "Return_1D_Lag2", "Return_5D_Lag5", "Return_20D_Lag20"]
TREND_FEATURES = ["Close_vs_SMA10", "Close_vs_SMA20", "Close_vs_SMA50",
                  "SMA10_vs_SMA50", "Close_vs_EMA12", "Close_vs_EMA26"]
MOMENTUM_FEATURES = ["RSI_14", "MACD", "MACD_Signal", "MACD_Hist"]
VOLATILITY_FEATURES = ["Volatility_20D", "Volatility_60D", "Range_20D"]
LIQUIDITY_FEATURES = ["Volume_Ratio_20D", "Log_Dollar_Volume_20D", "Log_Amihud_20D"]
MARKET_FEATURES = ["GSPC_Return_1D", "GSPC_Return_5D", "GSPC_Return_20D",
                   "GSPC_Volatility_20D", "GSPC_Close_vs_SMA50",
                   "Beta_60D", "Relative_Return_20D"]
CATEGORICAL_FEATURES = ["GICS_Sector"]

ALL_NUMERIC_FEATURES = (RETURN_FEATURES + LAG_FEATURES + TREND_FEATURES
                        + MOMENTUM_FEATURES + VOLATILITY_FEATURES
                        + LIQUIDITY_FEATURES + MARKET_FEATURES)

# Feature cho mô hình riêng của chỉ số ^GSPC (chỉ dùng dữ liệu của chính chỉ số)
GSPC_MODEL_FEATURES = ["Return_1D", "Return_5D", "Return_20D", "Return_60D",
                       "Return_1D_Lag1", "Return_5D_Lag5", "Return_20D_Lag20",
                       "Close_vs_SMA20", "Close_vs_SMA50", "SMA10_vs_SMA50",
                       "RSI_14", "MACD_Hist", "Volatility_20D", "Volatility_60D",
                       "Range_20D", "Volume_Ratio_20D"]


# ---------------------------------------------------------------------------
# 1. Các chỉ báo kỹ thuật cơ bản (tự viết bằng pandas, không cần thư viện ta)
# ---------------------------------------------------------------------------
def compute_rsi(close, window=14):
    """RSI theo cách của Wilder: trung bình mức tăng / trung bình mức giảm.

    RSI = 100 - 100 / (1 + RS),  RS = avg_gain / avg_loss
    Giá trị 0–100: > 70 thường gọi là "quá mua", < 30 là "quá bán".
    """
    change = close.diff()
    gain = change.clip(lower=0)
    loss = -change.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / window, adjust=False, min_periods=window).mean()
    avg_loss = loss.ewm(alpha=1 / window, adjust=False, min_periods=window).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - 100 / (1 + rs)
    # avg_loss = 0 (chỉ tăng, không giảm) -> RSI = 100
    rsi = rsi.where(avg_loss != 0, 100.0)
    return rsi


def add_price_features(df):
    """Tính feature từ giá & khối lượng cho MỘT chuỗi thời gian (1 mã hoặc ^GSPC).

    df phải được sắp xếp theo ngày và có các cột: Close, High, Low, Volume.
    Trả về DataFrame mới có thêm các cột feature.
    """
    df = df.copy()
    close = df["Close"]

    # --- Nhóm lợi suất (daily, weekly, monthly, quarterly) ---
    df["Return_1D"] = close.pct_change(1, fill_method=None)
    df["Return_5D"] = close.pct_change(5, fill_method=None)
    df["Return_20D"] = close.pct_change(20, fill_method=None)
    df["Return_60D"] = close.pct_change(60, fill_method=None)

    # --- Biến trễ (lag): giá trị của các phiên trước ---
    df["Return_1D_Lag1"] = df["Return_1D"].shift(1)
    df["Return_1D_Lag2"] = df["Return_1D"].shift(2)
    df["Return_5D_Lag5"] = df["Return_5D"].shift(5)      # lợi suất của tuần trước đó
    df["Return_20D_Lag20"] = df["Return_20D"].shift(20)  # lợi suất của tháng trước đó

    # --- Nhóm xu hướng: dùng TỈ LỆ giá / đường trung bình thay vì giá trị SMA thô ---
    # (SMA thô phụ thuộc mức giá của từng mã: 10 USD hay 1000 USD -> không so sánh được)
    sma10 = close.rolling(10).mean()
    sma20 = close.rolling(20).mean()
    sma50 = close.rolling(50).mean()
    ema12 = close.ewm(span=12, adjust=False, min_periods=12).mean()
    ema26 = close.ewm(span=26, adjust=False, min_periods=26).mean()
    df["Close_vs_SMA10"] = close / sma10 - 1
    df["Close_vs_SMA20"] = close / sma20 - 1
    df["Close_vs_SMA50"] = close / sma50 - 1
    df["SMA10_vs_SMA50"] = sma10 / sma50 - 1
    df["Close_vs_EMA12"] = close / ema12 - 1
    df["Close_vs_EMA26"] = close / ema26 - 1

    # --- Nhóm động lượng: RSI, MACD (chia cho giá để đưa về cùng thang đo) ---
    df["RSI_14"] = compute_rsi(close, 14)
    macd_line = ema12 - ema26
    signal_line = macd_line.ewm(span=9, adjust=False, min_periods=9).mean()
    df["MACD"] = macd_line / close
    df["MACD_Signal"] = signal_line / close
    df["MACD_Hist"] = (macd_line - signal_line) / close

    # --- Nhóm biến động (rủi ro), quy ra năm giống BT3: std * sqrt(252) ---
    df["Volatility_20D"] = df["Return_1D"].rolling(20).std() * np.sqrt(TRADING_DAYS_PER_YEAR)
    df["Volatility_60D"] = df["Return_1D"].rolling(60).std() * np.sqrt(TRADING_DAYS_PER_YEAR)
    intraday_range = (df["High"] - df["Low"]) / close
    df["Range_20D"] = intraday_range.rolling(20).mean()

    # --- Nhóm khối lượng & thanh khoản ---
    volume = df["Volume"].astype(float)
    volume_mean_20 = volume.rolling(20).mean()
    df["Volume_Ratio_20D"] = volume / volume_mean_20          # >1: hôm nay giao dịch sôi động hơn bình thường
    dollar_volume = close * volume                             # giá trị giao dịch (USD)
    dollar_volume_mean_20 = dollar_volume.rolling(20).mean()
    df["Log_Dollar_Volume_20D"] = np.log1p(dollar_volume_mean_20)
    # Amihud: |lợi suất| / giá trị giao dịch -> càng lớn càng kém thanh khoản
    # (ngày Volume = 0 -> chia cho 0 -> để NaN, không tạo giá trị vô cùng)
    amihud_daily = df["Return_1D"].abs() / dollar_volume.replace(0, np.nan)
    # Phân phối rất lệch phải -> lấy log1p để giảm ảnh hưởng của vài giá trị cực lớn
    df["Log_Amihud_20D"] = np.log1p(amihud_daily.rolling(20, min_periods=10).mean() * 1e9)

    df = df.replace([np.inf, -np.inf], np.nan)
    return df


# ---------------------------------------------------------------------------
# 2. Feature của chỉ số ^GSPC (đặc trưng thị trường)
# ---------------------------------------------------------------------------
def prepare_gspc(gspc_raw, last_date=None):
    """Chuẩn hóa file gspc_historical.csv về các cột Date, Close, High, Low, Volume.

    last_date: cắt ^GSPC về cùng ngày cuối của dữ liệu cổ phiếu
    (file ^GSPC tải sau nên dài hơn, giống cách BT3 xử lý).
    """
    gspc = gspc_raw.rename(columns={
        "date": "Date", "close": "Close", "high": "High",
        "low": "Low", "open": "Open", "volume": "Volume", "adj_close": "Adj Close",
    }).copy()
    gspc["Date"] = pd.to_datetime(gspc["Date"])
    gspc = gspc.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    if last_date is not None:
        gspc = gspc[gspc["Date"] <= pd.Timestamp(last_date)].reset_index(drop=True)
    return gspc[["Date", "Open", "High", "Low", "Close", "Volume"]]


def build_gspc_market_features(gspc):
    """Các feature thị trường gắn vào từng dòng cổ phiếu (ghép theo ngày giao dịch)."""
    g = add_price_features(gspc)
    market = pd.DataFrame({
        "Date": g["Date"],
        "GSPC_Return_1D": g["Return_1D"],
        "GSPC_Return_5D": g["Return_5D"],
        "GSPC_Return_20D": g["Return_20D"],
        "GSPC_Volatility_20D": g["Volatility_20D"],
        "GSPC_Close_vs_SMA50": g["Close_vs_SMA50"],
    })
    return market


# ---------------------------------------------------------------------------
# 3. Bảng feature cho toàn bộ cổ phiếu
# ---------------------------------------------------------------------------
def add_target(df, price_column="Close"):
    """Target: lợi suất 20 phiên tiếp theo, tính riêng cho từng mã.

    Future_Return_20D(t) = Close(t+20) / Close(t) - 1
    20 phiên cuối cùng của mỗi mã không có Close(t+20) -> Target = NaN.
    """
    df = df.copy()
    future_close = df.groupby("Ticker")[price_column].shift(-HORIZON)
    df[TARGET_COLUMN] = future_close / df[price_column] - 1
    return df


def build_stock_features(stock_data, gspc):
    """Tạo toàn bộ feature cho nhiều mã cổ phiếu.

    stock_data: các cột Ticker, Date, Open, High, Low, Close, Volume, GICS_Sector
    gspc      : kết quả prepare_gspc()
    Trả về bảng 1 dòng / (Ticker, Date), có cột Days_Since_Start để bỏ giai đoạn khởi động.
    """
    stock_data = stock_data.sort_values(["Ticker", "Date"]).reset_index(drop=True)

    # (a) Ghép đặc trưng thị trường ^GSPC theo NGÀY GIAO DỊCH (left join theo Date).
    #     Giá đóng cửa ^GSPC ngày t đã biết khi thị trường đóng cửa ngày t -> không rò rỉ.
    market = build_gspc_market_features(gspc)
    stock_data = stock_data.merge(market, on="Date", how="left")

    # (b) Feature riêng của từng mã: tính theo từng mã để không lấy dữ liệu của mã khác
    parts = []
    for ticker, one_stock in stock_data.groupby("Ticker", sort=False):
        one_stock = add_price_features(one_stock)

        # Beta 60 phiên: cov(r_mã, r_thị trường) / var(r_thị trường)
        cov_60 = one_stock["Return_1D"].rolling(60).cov(one_stock["GSPC_Return_1D"])
        var_60 = one_stock["GSPC_Return_1D"].rolling(60).var()
        one_stock["Beta_60D"] = cov_60 / var_60

        # Số phiên kể từ phiên đầu tiên của mã (dùng để bỏ giai đoạn khởi động)
        one_stock["Days_Since_Start"] = np.arange(len(one_stock))
        parts.append(one_stock)
    features = pd.concat(parts, ignore_index=True)

    # (c) Lợi suất vượt trội so với thị trường trong 20 phiên
    features["Relative_Return_20D"] = features["Return_20D"] - features["GSPC_Return_20D"]

    features = features.replace([np.inf, -np.inf], np.nan)
    return features


def build_gspc_model_table(gspc):
    """Bảng feature + target cho mô hình riêng của chỉ số ^GSPC."""
    g = add_price_features(gspc)
    g["Ticker"] = "^GSPC"
    g["Days_Since_Start"] = np.arange(len(g))
    g = add_target(g)
    return g


def to_float32(df, columns):
    """Ép các cột số về float32 để tiết kiệm RAM (≈ một nửa so với float64)."""
    df = df.copy()
    for col in columns:
        df[col] = df[col].astype("float32")
    return df
