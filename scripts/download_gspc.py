"""
BƯỚC 2: TẢI DỮ LIỆU CHỈ SỐ S&P 500 (^GSPC) TỪ YAHOO FINANCE

Cách chạy (từ thư mục gốc của dự án):
    python scripts/download_gspc.py

Kết quả: data/processed/gspc_historical.csv
Nếu mất mạng, script tự thử lại 3 lần (mỗi lần cách nhau 5 giây) rồi mới báo lỗi.
"""

from pathlib import Path
import time

import pandas as pd
import yfinance as yf

# Đường dẫn chuẩn của dự án (chạy từ thư mục nào cũng đúng)
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "gspc_historical.csv"

# Cố định khoảng thời gian để lần nào chạy cũng ra cùng một bộ dữ liệu
START_DATE = "2016-01-01"
END_DATE = "2026-10-22"

SO_LAN_THU = 3        # số lần thử tải khi bị lỗi mạng
THOI_GIAN_CHO = 5     # số giây chờ giữa 2 lần thử


def tai_gspc():
    """Tải dữ liệu ^GSPC, tự thử lại nếu lỗi mạng. Trả về DataFrame (có thể rỗng)."""
    for lan in range(1, SO_LAN_THU + 1):
        try:
            df = yf.download(
                "^GSPC",
                start=START_DATE,
                end=END_DATE,
                auto_adjust=False,
                progress=False,
            )
            if df is not None and len(df) > 0:
                return df
            print(f"   Lần {lan}: Yahoo Finance trả về dữ liệu rỗng.")
        except Exception as loi:
            print(f"   Lần {lan}: lỗi khi tải ({loi}).")

        if lan < SO_LAN_THU:
            print(f"   Thử lại sau {THOI_GIAN_CHO} giây...")
            time.sleep(THOI_GIAN_CHO)

    return pd.DataFrame()


def chuan_hoa_cot(df):
    """Bỏ MultiIndex của cột, đưa Date ra thành cột và đổi tên cột sang chữ thường."""
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df.reset_index()
    df.columns = [str(cot).lower().replace(" ", "_") for cot in df.columns]
    df["ticker"] = "^GSPC"
    return df


def main():
    print("BƯỚC 2: TẢI DỮ LIỆU CHỈ SỐ S&P 500 (^GSPC)")

    df = tai_gspc()
    if len(df) == 0:
        print("LỖI: Không tải được dữ liệu ^GSPC sau", SO_LAN_THU, "lần thử.")
        print("   Hãy kiểm tra kết nối Internet rồi chạy lại: python scripts/run_scripts.py --tu-buoc 2")
        raise SystemExit(1)

    df = chuan_hoa_cot(df)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)

    print("Shape:", df.shape)
    print("Từ ngày", df["date"].min().date(), "đến", df["date"].max().date())
    print("Đã lưu:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
