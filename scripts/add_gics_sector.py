"""
BƯỚC 3: BỔ SUNG CỘT NGÀNH GICS (GICS_Sector)

Cách chạy (từ thư mục gốc của dự án):
    python scripts/add_gics_sector.py            # dùng lại bảng ngành đã lưu (nếu có)
    python scripts/add_gics_sector.py --force    # tra lại ngành từ Yahoo Finance

Đọc và GHI ĐÈ lại file: data/processed/data_processed.csv
(cần chạy scripts/data_pipeline.py trước để có file này)

Bảng ngành của từng mã được lưu riêng tại data/raw/gics_sector_map.csv,
có cột "Nguon" ghi rõ ngành lấy từ Yahoo Finance hay điền tay.
Lần chạy sau dùng lại bảng này nên nhanh và không cần Internet.
"""

from pathlib import Path
import sys
import time

import pandas as pd
import yfinance as yf
from tqdm import tqdm

# Đường dẫn chuẩn của dự án (chạy từ thư mục nào cũng đúng)
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_PATH = BASE_DIR / "data" / "processed" / "data_processed.csv"
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "data_processed.csv"
SECTOR_MAP_PATH = BASE_DIR / "data" / "raw" / "gics_sector_map.csv"

SO_LAN_THU = 2   # số lần thử tra ngành cho 1 mã khi bị lỗi mạng

# Tên ngành của Yahoo Finance -> mã ngành dùng trong dự án
SECTOR_MAP = {
    "Energy": "EN",
    "Basic Materials": "MAT",
    "Industrials": "IND",
    "Consumer Defensive": "CS",
    "Consumer Cyclical": "CD",
    "Healthcare": "HC",
    "Financial Services": "FIN",
    "Technology": "IT",
    "Communication Services": "COM",
    "Utilities": "UT",
    "Real Estate": "RE",
}

# Một số mã Yahoo Finance không trả về ngành -> điền tay theo danh sách S&P 500
MISSING_SECTOR_MAP = {
    "BK": "FIN",
    "BRK.B": "FIN",
    "CTRA": "EN",
    "DAY": "IND",
    "HOLX": "HC",
    "SEE": "MAT",
}


def tra_nganh_mot_ma(ticker):
    """Tra ngành của 1 mã trên Yahoo Finance. Lỗi mạng thì thử lại. Không tìm thấy thì trả về None."""
    # Yahoo viết mã có dấu chấm bằng dấu gạch ngang (BRK.B -> BRK-B)
    ma_yahoo = str(ticker).replace(".", "-")

    for lan in range(1, SO_LAN_THU + 1):
        try:
            sector = yf.Ticker(ma_yahoo).info.get("sector")
            return SECTOR_MAP.get(sector)
        except Exception:
            if lan < SO_LAN_THU:
                time.sleep(2)
    return None


def tao_bang_nganh(danh_sach_ma):
    """Tạo bảng ngành cho tất cả các mã, ghi rõ nguồn của từng dòng."""
    cac_dong = []
    for ticker in tqdm(danh_sach_ma):
        nganh = tra_nganh_mot_ma(ticker)
        nguon = "Yahoo Finance"

        if nganh is None and ticker in MISSING_SECTOR_MAP:
            nganh = MISSING_SECTOR_MAP[ticker]
            nguon = "Điền tay"

        cac_dong.append({"Ticker": ticker, "GICS_Sector": nganh, "Nguon": nguon})

    return pd.DataFrame(cac_dong)


def main(force=False):
    print("BƯỚC 3: BỔ SUNG CỘT NGÀNH GICS")

    if not INPUT_PATH.exists():
        print(f"LỖI: Chưa có file {INPUT_PATH}")
        print("   Hãy chạy trước: python scripts/data_pipeline.py")
        raise SystemExit(1)

    df = pd.read_csv(INPUT_PATH)
    danh_sach_ma = sorted(df["Ticker"].dropna().unique())

    # Dùng lại bảng ngành đã lưu nếu có đủ các mã, để không phải tra lại Internet
    bang_nganh = None
    if SECTOR_MAP_PATH.exists() and not force:
        bang_cu = pd.read_csv(SECTOR_MAP_PATH)
        if set(danh_sach_ma).issubset(set(bang_cu["Ticker"])):
            print("Dùng lại bảng ngành đã lưu:", SECTOR_MAP_PATH)
            bang_nganh = bang_cu

    if bang_nganh is None:
        print(f"Đang tra ngành của {len(danh_sach_ma)} mã trên Yahoo Finance (mất vài phút)...")
        bang_nganh = tao_bang_nganh(danh_sach_ma)
        SECTOR_MAP_PATH.parent.mkdir(parents=True, exist_ok=True)
        bang_nganh.to_csv(SECTOR_MAP_PATH, index=False)
        print("Đã lưu bảng ngành:", SECTOR_MAP_PATH)

    # Ghép ngành vào dữ liệu (bỏ cột cũ nếu đã chạy bước này trước đó)
    if "GICS_Sector" in df.columns:
        df = df.drop(columns=["GICS_Sector"])
    nganh_theo_ma = dict(zip(bang_nganh["Ticker"], bang_nganh["GICS_Sector"]))
    df["GICS_Sector"] = df["Ticker"].map(nganh_theo_ma)

    # Cảnh báo các mã vẫn chưa có ngành
    ma_thieu = bang_nganh.loc[bang_nganh["GICS_Sector"].isna(), "Ticker"].tolist()
    if len(ma_thieu) > 0:
        print("CẢNH BÁO: Các mã chưa có ngành (thêm vào MISSING_SECTOR_MAP):", ma_thieu)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)

    print(bang_nganh["Nguon"].value_counts().to_string())
    print(df["GICS_Sector"].value_counts(dropna=False).to_string())
    print("Đã lưu:", OUTPUT_PATH)


if __name__ == "__main__":
    main(force="--force" in sys.argv)
