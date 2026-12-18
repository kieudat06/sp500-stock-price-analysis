"""
BƯỚC 2: TẢI DỮ LIỆU CHỈ SỐ S&P 500 (^GSPC) TỪ YAHOO FINANCE

Cách chạy (từ thư mục gốc của dự án):
    python scripts/download_gspc.py

Kết quả: data/processed/gspc_historical.csv
"""

from pathlib import Path
import pandas as pd
import yfinance as yf

# Đường dẫn chuẩn của dự án (chạy từ thư mục nào cũng đúng)
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "gspc_historical.csv"


def main():
    print("BƯỚC 2: TẢI DỮ LIỆU CHỈ SỐ S&P 500 (^GSPC)")


    # Download S&P 500 Index
    df = yf.download(
        "^GSPC",
        start="2016-01-01",
        end="2026-10-22",
        auto_adjust=False,
        progress=False
    )

    # Không tải được (thường do mất mạng) thì báo lỗi rõ ràng
    if df is None or len(df) == 0:
        print("LỖI: Không tải được dữ liệu ^GSPC. Hãy kiểm tra kết nối Internet rồi chạy lại.")
        raise SystemExit(1)

    # Flatten MultiIndex columns
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    # Reset index
    df = df.reset_index()

    # Rename columns
    df.columns = [
        str(col).lower().replace(" ", "_")
        for col in df.columns
    ]

    # Add ticker
    df["ticker"] = "^GSPC"

    # Save data
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)

    print("Shape:", df.shape)
    print(df.head())
    print("Đã lưu:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
