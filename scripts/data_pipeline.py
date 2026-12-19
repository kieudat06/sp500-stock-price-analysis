"""
BƯỚC 1: LỌC DỮ LIỆU TỪ NĂM 2016

Cách chạy (từ thư mục gốc của dự án):
    python scripts/data_pipeline.py

Đọc data/raw/data_raw.csv, kiểm tra cột và ngày, giữ các dòng từ 01/01/2016,
lưu ra data/processed/data_processed.csv. File gốc trong data/raw/ không bị sửa.
"""

from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PATH = BASE_DIR / "data" / "raw" / "data_raw.csv"
PROCESSED_PATH = BASE_DIR / "data" / "processed" / "data_processed.csv"

START_DATE = "2016-01-01"
REQUIRED_COLUMNS = ["Ticker", "Date", "Open", "High", "Low", "Close", "Adj Close", "Volume"]


def load_data():
    """Đọc file dữ liệu gốc. Chưa có file thì hướng dẫn chạy bước tải Kaggle."""
    if not RAW_PATH.exists():
        print(f"LỖI: Chưa có file {RAW_PATH}")
        print("   Hãy chạy trước: python scripts/download_kaggle.py")
        raise SystemExit(1)

    df = pd.read_csv(RAW_PATH)

    cot_thieu = [cot for cot in REQUIRED_COLUMNS if cot not in df.columns]
    if len(cot_thieu) > 0:
        print("LỖI: File gốc thiếu các cột:", cot_thieu)
        raise SystemExit(1)

    return df


def filter_data(df):
    """Chuyển Date sang kiểu ngày, báo lỗi nếu có ngày sai, giữ dữ liệu từ START_DATE."""
    df = df.copy()

    df["Date"] = pd.to_datetime(df["Date"], format="%Y-%m-%d", errors="coerce")

    invalid_dates = df["Date"].isna().sum()
    if invalid_dates > 0:
        raise ValueError(
            f"Có {invalid_dates} dòng chứa ngày không hợp lệ. Vui lòng kiểm tra dữ liệu RAW."
        )

    df = df[df["Date"] >= START_DATE].copy()
    return df


def save_data(df):
    """Lưu dữ liệu đã lọc vào data/processed/."""
    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED_PATH, index=False)


def main():
    print("BƯỚC 1: LỌC DỮ LIỆU TỪ NĂM 2016")
    df = load_data()
    print("Số dòng dữ liệu RAW:", len(df))

    df = filter_data(df)
    save_data(df)

    print("Số dòng sau khi lọc:", len(df))
    print("Số mã cổ phiếu:", df["Ticker"].nunique())
    print("Ngày bắt đầu:", df["Date"].min().date())
    print("Ngày kết thúc:", df["Date"].max().date())
    print("Đã lưu tại:", PROCESSED_PATH)


if __name__ == "__main__":
    main()
