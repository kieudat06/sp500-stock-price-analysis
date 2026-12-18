"""
BƯỚC 3: BỔ SUNG CỘT NGÀNH GICS (GICS_Sector)

Cách chạy (từ thư mục gốc của dự án):
    python scripts/add_gics_sector.py

Đọc và GHI ĐÈ lại file: data/processed/data_processed.csv
(cần chạy scripts/data_pipeline.py trước để có file này)
"""

from pathlib import Path
import pandas as pd
import yfinance as yf
from tqdm import tqdm

# Đường dẫn chuẩn của dự án (chạy từ thư mục nào cũng đúng)
BASE_DIR = Path(__file__).resolve().parent.parent

# Them cot GICS_Sector vao data_processed.csv
input_path = BASE_DIR / "data" / "processed" / "data_processed.csv"
output_path = BASE_DIR / "data" / "processed" / "data_processed.csv"

sector_map = {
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
    "Real Estate": "RE"
}

# Một số mã Yahoo Finance không trả về ngành -> điền tay
missing_sector_map = {
    "BK": "FIN",
    "BRK.B": "FIN",
    "CTRA": "EN",
    "DAY": "IND",
    "HOLX": "HC",
    "SEE": "MAT"
}


def main():
    print("BƯỚC 3: BỔ SUNG CỘT NGÀNH GICS")

    if not input_path.exists():
        print(f"LỖI: Chưa có file {input_path}")
        print("   Hãy chạy trước: python scripts/data_pipeline.py")
        raise SystemExit(1)

    df = pd.read_csv(input_path)

    sector_data = {}

    for ticker in tqdm(df["Ticker"].dropna().unique()):
        try:
            sector = yf.Ticker(str(ticker)).info.get("sector")
            sector_data[ticker] = sector_map.get(sector)
        except Exception:
            sector_data[ticker] = None

    df["GICS_Sector"] = df["Ticker"].map(sector_data)

    df["GICS_Sector"] = df["GICS_Sector"].fillna(
        df["Ticker"].map(missing_sector_map)
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    print(df["GICS_Sector"].value_counts(dropna=False))
    print("Đã lưu:", output_path)


if __name__ == "__main__":
    main()
