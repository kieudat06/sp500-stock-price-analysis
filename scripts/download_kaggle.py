"""
BƯỚC 0: TẢI DỮ LIỆU GỐC TỪ KAGGLE (không cần tài khoản hay token)

Tải bộ dữ liệu công khai "S&P 500 OHLCV Stock Data" (tác giả jacksaleeby),
giải nén và lưu thành file: data/raw/data_raw.csv

Cách chạy (từ thư mục gốc của dự án):
    python scripts/download_kaggle.py           # tải nếu chưa có file
    python scripts/download_kaggle.py --force   # tải lại dù đã có file
"""

from pathlib import Path
import contextlib
import io
import shutil
import sys

# ===== 1. Đường dẫn chuẩn của dự án =====
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_PATH = RAW_DIR / "data_raw.csv"
TEMP_DIR = RAW_DIR / "kaggle_download"   # thư mục giải nén tạm, xong sẽ xóa

# Mã bộ dữ liệu trên Kaggle (lấy từ đường link của bộ dữ liệu)
DATASET = "jacksaleeby/s-and-p500-historical-data"
DATASET_URL = "https://www.kaggle.com/datasets/" + DATASET

# Các cột bắt buộc phải có trong file gốc
REQUIRED_COLUMNS = ["Ticker", "Date", "Open", "High", "Low", "Close", "Adj Close", "Volume"]


def bao_loi(thong_bao):
    """In thông báo lỗi dễ hiểu rồi dừng chương trình."""
    print("\nLỖI:", thong_bao, "\n")
    raise SystemExit(1)


def tai_du_lieu():
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError as loi:
        bao_loi(f"Thiếu thư viện: {loi}\n   Hãy chạy: pip install -r requirements.txt")

    # Xóa thư mục tạm cũ (nếu lần trước chạy bị dừng giữa chừng)
    shutil.rmtree(TEMP_DIR, ignore_errors=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    print(f"⬇Đang tải '{DATASET}' từ Kaggle (có thể mất vài phút)...")
    try:
        KaggleApi().dataset_download_files(DATASET, path=str(TEMP_DIR), unzip=True, quiet=False)
    except (Exception, SystemExit) as loi:
        shutil.rmtree(TEMP_DIR, ignore_errors=True)
        bao_loi(
            "Không tải được dữ liệu từ Kaggle.\n"
            "   1. Kiểm tra kết nối Internet (mạng trường/công ty có thể chặn kaggle.com) rồi chạy lại.\n"
            f"   2. Hoặc tải tay file tại {DATASET_URL}\n"
            f"      giải nén, đổi tên thành data_raw.csv và đặt vào {RAW_DIR}\n"
            f"   Chi tiết lỗi: {loi}"
        )


def chon_file_csv():
    """Tìm file CSV vừa giải nén. Nếu có nhiều file thì lấy file lớn nhất."""
    danh_sach_csv = list(TEMP_DIR.rglob("*.csv"))
    if len(danh_sach_csv) == 0:
        bao_loi("Đã tải xong nhưng không tìm thấy file .csv nào.")

    file_lon_nhat = danh_sach_csv[0]
    for file in danh_sach_csv:
        if file.stat().st_size > file_lon_nhat.stat().st_size:
            file_lon_nhat = file

    print("Dùng file:", file_lon_nhat.name)
    return file_lon_nhat


def kiem_tra_cot(file_csv):
    """Đọc dòng tiêu đề để chắc chắn file có đủ các cột dự án cần."""
    with open(file_csv, "r", encoding="utf-8") as f:
        cac_cot = [cot.strip().strip('"') for cot in f.readline().split(",")]

    cot_thieu = [cot for cot in REQUIRED_COLUMNS if cot not in cac_cot]
    if len(cot_thieu) > 0:
        print("Cảnh báo: file tải về thiếu các cột:", cot_thieu)
        print("   Bộ dữ liệu trên Kaggle có thể đã thay đổi, hãy kiểm tra lại.")



def main(force=False):
    print("BƯỚC 0: TẢI DỮ LIỆU GỐC TỪ KAGGLE")

    if RAW_PATH.exists() and not force:
        print("Đã có sẵn data/raw/data_raw.csv -> bỏ qua (thêm --force để tải lại)")
        return

    tai_du_lieu()
    file_csv = chon_file_csv()
    kiem_tra_cot(file_csv)

    RAW_PATH.unlink(missing_ok=True)
    shutil.move(str(file_csv), str(RAW_PATH))
    shutil.rmtree(TEMP_DIR, ignore_errors=True)

    kich_thuoc_mb = RAW_PATH.stat().st_size / (1024 ** 2)
    print(f"Đã lưu: data/raw/data_raw.csv ({kich_thuoc_mb:.1f} MB)")


if __name__ == "__main__":
    main(force="--force" in sys.argv)
