"""
BT4 – DEMO STREAMLIT: DỰ ĐOÁN LỢI SUẤT 20 PHIÊN CỦA CỔ PHIẾU S&P 500 VÀ CHỈ SỐ ^GSPC

Cách chạy (từ thư mục gốc của dự án):
    streamlit run app/streamlit_app.py

App KHÔNG huấn luyện lại mô hình. App chỉ đọc:
    models/*.joblib, models/model_info.json      (tạo bởi notebooks/BT4_Model.ipynb, mục 15.2)
    data/app/latest_stock_prices.csv, latest_gspc.csv
Feature được tính bằng đúng hàm của notebook: scripts/bt4_features.py
"""

import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ===== 1. Đường dẫn & hàm tạo feature dùng chung =====
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"
APP_DATA_DIR = BASE_DIR / "data" / "app"
sys.path.insert(0, str(BASE_DIR / "scripts"))
import bt4_features as F  # noqa: E402

MODEL_COLORS = {"Random Forest": "#2e7d32", "LightGBM": "#1f4e79"}
MODEL_NAMES = ["Random Forest", "LightGBM"]

st.set_page_config(page_title="Dự đoán lợi suất S&P 500 – BT4", page_icon="📈", layout="wide")


# ===== 2. Đọc mô hình và dữ liệu (chỉ đọc 1 lần nhờ cache) =====
@st.cache_resource
def load_models():
    needed = ["stock_random_forest.joblib", "stock_lightgbm.joblib", "gspc_random_forest.joblib",
              "gspc_lightgbm.joblib", "model_info.json"]
    missing = [name for name in needed if not (MODEL_DIR / name).exists()]
    if missing:
        return None, None, None, missing
    stock_models = {
        "Random Forest": joblib.load(MODEL_DIR / "stock_random_forest.joblib"),
        "LightGBM": joblib.load(MODEL_DIR / "stock_lightgbm.joblib"),
    }
    gspc_models = {
        "Random Forest": joblib.load(MODEL_DIR / "gspc_random_forest.joblib"),
        "LightGBM": joblib.load(MODEL_DIR / "gspc_lightgbm.joblib"),
    }
    with open(MODEL_DIR / "model_info.json", encoding="utf-8") as file:
        info = json.load(file)
    return stock_models, gspc_models, info, []


@st.cache_data
def load_snapshot():
    stock = pd.read_csv(APP_DATA_DIR / "latest_stock_prices.csv", parse_dates=["Date"])
    gspc = pd.read_csv(APP_DATA_DIR / "latest_gspc.csv", parse_dates=["Date"])
    return stock, gspc


@st.cache_data(ttl=3600, show_spinner="Đang tải dữ liệu từ Yahoo Finance...")
def download_from_yahoo(symbol):
    """Tải 1 năm dữ liệu ngày từ Yahoo Finance. Trả về DataFrame hoặc None nếu lỗi."""
    try:
        import yfinance as yf
        data = yf.download(symbol, period="1y", auto_adjust=True, progress=False)  # giá đã điều chỉnh cổ tức & chia tách, giống dữ liệu Kaggle
    except Exception:
        return None
    if data is None or len(data) == 0:
        return None
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    data = data.reset_index()[["Date", "Open", "High", "Low", "Close", "Volume"]]
    data["Date"] = pd.to_datetime(data["Date"]).dt.tz_localize(None)
    return data.dropna(subset=["Close"])


# ===== 3. Tạo feature & dự đoán =====
def predict_stock(history, gspc_history, sector, stock_models, info):
    """Dự đoán cho 1 mã từ lịch sử giá. Trả về (dòng feature cuối, dict lợi suất dự đoán)."""
    history = history.copy()
    history["Ticker"] = history.get("Ticker", "MA")
    history["GICS_Sector"] = sector
    features = F.build_stock_features(history, gspc_history)
    last_row = features.iloc[[-1]]
    columns = info["stock_numeric_features"] + info["stock_categorical_features"]
    predictions = {name: float(model.predict(last_row[columns])[0]) for name, model in stock_models.items()}
    return last_row, predictions


def predict_gspc(gspc_history, gspc_models, info):
    table = F.build_gspc_model_table(gspc_history)
    last_row = table.iloc[[-1]]
    predictions = {name: float(model.predict(last_row[info["gspc_features"]])[0]) for name, model in gspc_models.items()}
    return last_row, predictions


@st.cache_data(show_spinner="Đang dự đoán cho toàn bộ mã...")
def predict_all_snapshot(_stock_models, _info, stock, gspc):
    """Dự đoán cho mọi mã trong dữ liệu có sẵn (dùng cho tab 11 ngành)."""
    features = F.build_stock_features(stock, gspc)
    last_date = features["Date"].max()
    latest = features[features["Date"] == last_date].copy()
    columns = _info["stock_numeric_features"] + _info["stock_categorical_features"]
    for name, model in _stock_models.items():
        latest[name] = model.predict(latest[columns])
    latest["Nganh"] = latest["GICS_Sector"].map(F.SECTOR_NAMES)
    return latest[["Ticker", "GICS_Sector", "Nganh", "Date", "Close"] + MODEL_NAMES]


def price_chart(history, last_close, last_date, predictions, title, unit):
    """Biểu đồ giá lịch sử + 2 điểm dự đoán sau 20 phiên."""
    target_date = pd.bdate_range(last_date, periods=F.HORIZON + 1)[-1]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=history["Date"], y=history["Close"], name="Giá đóng cửa lịch sử",
                             line=dict(color="#424242")))
    for name, value in predictions.items():
        fig.add_trace(go.Scatter(x=[last_date, target_date], y=[last_close, last_close * (1 + value)],
                                 mode="lines+markers", line=dict(color=MODEL_COLORS[name], dash="dash"),
                                 name=f"{name}: {value:+.2%}"))
    fig.update_layout(title=title, xaxis_title="Ngày (ngày đích là ước tính, chưa trừ ngày lễ)",
                      yaxis_title=unit, legend=dict(orientation="h", y=-0.25), height=460)
    return fig


# ===== 4. Giao diện =====
stock_models, gspc_models, info, missing_files = load_models()
st.title("📈 Dự đoán lợi suất 20 phiên – Cổ phiếu S&P 500 và chỉ số ^GSPC")

if missing_files:
    st.error("Chưa có mô hình đã huấn luyện: " + ", ".join(missing_files)
             + ".\n\nHãy chạy `notebooks/BT4_Model.ipynb` đến hết mục 15.2 để tạo thư mục `models/`.")
    st.stop()

stock_snapshot, gspc_snapshot = load_snapshot()
sector_of_ticker = stock_snapshot.drop_duplicates("Ticker").set_index("Ticker")["GICS_Sector"].to_dict()
best = info["best_stock_model"]
best_metrics = info["stock_test_metrics"][best]

with st.sidebar:
    st.header("Nguồn dữ liệu")
    source = st.radio("Dữ liệu dùng để tính feature",
                      [f"Dữ liệu trong dự án (đến {info['last_data_date']})", "Tải mới từ Yahoo Finance (cần Internet)"])
    use_yahoo = source.startswith("Tải mới")
    st.caption("Dữ liệu trong dự án chạy không cần mạng và cho kết quả tái lập được. "
               "Yahoo Finance cho dữ liệu mới nhất nhưng có thể lỗi khi mất mạng.")
    st.divider()
    st.markdown(f"**Mô hình huấn luyện trên:** {info['train_period']}  \n**Kiểm tra (Test):** {info['test_period']}")
    st.markdown(f"**Mô hình được chọn (theo walk-forward CV):** {best}")
    st.caption("Mô hình được chọn trước khi xem Test. Trên Test, Random Forest và LightGBM gần như ngang nhau "
               "(RF nhỉnh hơn chút về RMSE), xem tab Thông tin mô hình.")

st.warning(
    f"⚠️ **Giới hạn dự đoán.** Trên tập Test, mô hình {best} có R² = {best_metrics['R2']:.3f} "
    f"(≈ 0: gần như không giải thích được độ lớn lợi suất), đoán đúng chiều {best_metrics['Direction_Acc']:.1%} "
    f"và IC = {best_metrics['IC']:.3f} (chỉ có khả năng xếp hạng yếu). Kết quả chỉ để tham khảo cho mục đích học tập, "
    "không phải khuyến nghị đầu tư."
)

tab_stock, tab_sector, tab_info = st.tabs(["🔎 Dự đoán theo mã", "🏭 So sánh 11 ngành", "ℹ️ Thông tin mô hình"])

# ----- Tab 1: dự đoán theo mã -----
with tab_stock:
    options = ["^GSPC"] + sorted(sector_of_ticker.keys())
    col_select, col_type = st.columns([2, 1])
    with col_select:
        symbol = st.selectbox("Chọn mã cổ phiếu hoặc chỉ số ^GSPC", options, index=options.index("AAPL") if "AAPL" in options else 0)
    with col_type:
        typed = st.text_input("Hoặc nhập mã khác (chỉ dùng được với Yahoo Finance)", "").strip().upper()
    if typed:
        symbol = typed

    # Lấy dữ liệu lịch sử
    if use_yahoo:
        gspc_history = download_from_yahoo("^GSPC")
        history = gspc_history if symbol == "^GSPC" else download_from_yahoo(symbol)
        if history is None or gspc_history is None:
            st.error("Không tải được dữ liệu từ Yahoo Finance. Chuyển sang dữ liệu trong dự án.")
            use_yahoo = False
    if not use_yahoo:
        gspc_history = gspc_snapshot[["Date", "Open", "High", "Low", "Close", "Volume"]]
        if symbol == "^GSPC":
            history = gspc_history
        elif symbol in sector_of_ticker:
            history = stock_snapshot[stock_snapshot["Ticker"] == symbol][["Date", "Open", "High", "Low", "Close", "Volume"]]
        else:
            st.error(f"Mã {symbol} không có trong dữ liệu dự án. Hãy chọn 'Tải mới từ Yahoo Finance' ở thanh bên.")
            st.stop()

    if len(history) < F.WARMUP_DAYS + 20:
        st.error(f"Cần ít nhất {F.WARMUP_DAYS + 20} phiên dữ liệu để tính feature, hiện có {len(history)} phiên.")
        st.stop()

    # Dự đoán
    if symbol == "^GSPC":
        last_row, predictions = predict_gspc(history, gspc_models, info)
        unit = "Điểm chỉ số"
        sector_text = "Chỉ số thị trường"
    else:
        sector = sector_of_ticker.get(symbol)
        if sector is None:
            st.info("Mã này không có trong danh sách 472 mã của dự án nên không biết ngành GICS; "
                    "mô hình dự đoán như một mã không thuộc ngành nào (kém tin cậy hơn).")
        history = history.copy()
        history["Ticker"] = symbol
        common_gspc = gspc_history[gspc_history["Date"] <= history["Date"].max()]
        last_row, predictions = predict_stock(history, common_gspc, sector, stock_models, info)
        unit = "Giá (USD)"
        sector_text = F.SECTOR_NAMES.get(sector, "Không rõ")

    last_close = float(last_row["Close"].iloc[0])
    last_date = pd.Timestamp(last_row["Date"].iloc[0])
    days_old = (pd.Timestamp.today().normalize() - last_date).days

    st.subheader(f"{symbol} – {sector_text}")
    st.caption(f"Ngày dữ liệu gần nhất: **{last_date.date()}** ({days_old} ngày trước). "
               f"Dự đoán là lợi suất của 20 phiên giao dịch **tính từ ngày này**.")
    if days_old > 30:
        st.warning("Dữ liệu đã cũ hơn 30 ngày nên kỳ dự đoán có thể đã trôi qua. "
                   "Chọn 'Tải mới từ Yahoo Finance' để dự đoán từ dữ liệu mới nhất.")

    metric_cols = st.columns(4)
    metric_cols[0].metric(f"Giá đóng cửa ({last_date.date()})", f"{last_close:,.2f}")
    for i, name in enumerate(MODEL_NAMES):
        metric_cols[i + 1].metric(f"{name}: giá sau 20 phiên", f"{last_close * (1 + predictions[name]):,.2f}",
                                  f"{predictions[name]:+.2%}")
    same_direction = np.sign(predictions["Random Forest"]) == np.sign(predictions["LightGBM"])
    gap = abs(predictions["Random Forest"] - predictions["LightGBM"])
    metric_cols[3].metric("Chênh lệch 2 mô hình", f"{gap:.2%}", "cùng chiều" if same_direction else "ngược chiều",
                          delta_color="normal" if same_direction else "inverse")

    st.plotly_chart(price_chart(history.tail(250), last_close, last_date, predictions,
                                f"{symbol}: giá lịch sử và giá dự đoán sau 20 phiên", unit), width="stretch")

    with st.expander("Xem các feature tại ngày dự đoán"):
        feature_columns = info["gspc_features"] if symbol == "^GSPC" else info["stock_numeric_features"]
        st.dataframe(last_row[feature_columns].T.rename(columns={last_row.index[0]: "Giá trị"}), width="stretch")

# ----- Tab 2: 11 ngành -----
with tab_sector:
    st.caption(f"Dùng dữ liệu trong dự án (ngày {info['last_data_date']}) cho toàn bộ mã. "
               "Lợi suất ngành = trung bình cộng đều dự đoán của các mã trong ngành (giống cách BT3 tính lợi suất ngành).")
    all_predictions = predict_all_snapshot(stock_models, info, stock_snapshot, gspc_snapshot)
    sector_mean = all_predictions.groupby("Nganh")[MODEL_NAMES].mean().sort_values(best)
    sector_count = all_predictions.groupby("Nganh").size()

    fig = go.Figure()
    for name in MODEL_NAMES:
        fig.add_trace(go.Bar(y=sector_mean.index, x=sector_mean[name], orientation="h", name=name,
                             marker_color=MODEL_COLORS[name], text=[f"{v:+.2%}" for v in sector_mean[name]]))
    fig.update_layout(barmode="group", title="Lợi suất 20 phiên dự đoán trung bình của 11 ngành",
                      xaxis_title="Lợi suất dự đoán trung bình", xaxis_tickformat=".1%", yaxis_title="Ngành", height=560)
    st.plotly_chart(fig, width="stretch")

    chosen_sector = st.selectbox("Xem các mã trong ngành", sector_mean.index[::-1])
    in_sector = all_predictions[all_predictions["Nganh"] == chosen_sector].sort_values(best, ascending=False).copy()
    for name in MODEL_NAMES:
        in_sector[f"Giá dự đoán ({name})"] = in_sector["Close"] * (1 + in_sector[name])
    st.dataframe(
        in_sector[["Ticker", "Close"] + MODEL_NAMES + [f"Giá dự đoán ({n})" for n in MODEL_NAMES]]
        .style.format({"Close": "{:.2f}", "Random Forest": "{:+.2%}", "LightGBM": "{:+.2%}",
                       "Giá dự đoán (Random Forest)": "{:.2f}", "Giá dự đoán (LightGBM)": "{:.2f}"}),
        width="stretch", hide_index=True)
    st.caption(f"{chosen_sector}: {sector_count[chosen_sector]} mã.")

# ----- Tab 3: thông tin mô hình -----
with tab_info:
    st.markdown(f"""
**Bài toán:** dự đoán `Future_Return_20D = Close(t+20) / Close(t) − 1`, sau đó suy ra
`Giá dự đoán = Close(t) × (1 + lợi suất dự đoán)`.

**Mô hình:** Random Forest (bagging) và LightGBM (boosting), cùng Pipeline tiền xử lý (điền trung vị, chuẩn hóa,
One-Hot ngành), cùng feature, huấn luyện trên {info['train_period']}, kiểm tra trên {info['test_period']}.
""")
    st.markdown("**Kết quả trên tập Test – cổ phiếu**")
    st.dataframe(pd.DataFrame(info["stock_test_metrics"]).T.style.format("{:.4f}"), width="stretch")
    st.markdown("**Kết quả trên tập Test – chỉ số ^GSPC**")
    st.dataframe(pd.DataFrame(info["gspc_test_metrics"]).T.style.format("{:.4f}"), width="stretch")
    st.markdown("**Feature của mô hình cổ phiếu:** " + ", ".join(f"`{f}`" for f in info["stock_numeric_features"] + info["stock_categorical_features"]))
    st.markdown("**Feature của mô hình ^GSPC:** " + ", ".join(f"`{f}`" for f in info["gspc_features"]))
    st.info("Giới hạn: lợi suất 20 phiên chịu tác động lớn của tin tức (kết quả kinh doanh, vĩ mô) mà dữ liệu giá không chứa; "
            "dữ liệu chỉ gồm các mã đang nằm trong S&P 500 (survivorship bias); giá dùng để tính lợi suất là giá đã điều chỉnh cổ tức và chia tách tại ngày thu thập dữ liệu.")
