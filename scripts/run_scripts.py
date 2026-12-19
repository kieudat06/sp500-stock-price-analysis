"""
CHẠY TOÀN BỘ QUY TRÌNH DỮ LIỆU BẰNG 1 LỆNH (không cần tài khoản Kaggle)

    Bước 0: Tải dữ liệu gốc từ Kaggle   -> data/raw/data_raw.csv
    Bước 1: Lọc dữ liệu từ năm 2016       -> data/processed/data_processed.csv
    Bước 2: Tải chỉ số S&P 500 (^GSPC)    -> data/processed/gspc_historical.csv
    Bước 3: Thêm cột ngành GICS           -> data/processed/data_processed.csv

Cách chạy (từ thư mục gốc của dự án):
    python scripts/run_scripts.py                # chạy tất cả
    python scripts/run_scripts.py --tu-buoc 2    # chạy tiếp từ bước 2 (khi bước 2 bị lỗi)
    python scripts/run_scripts.py --force        # tải lại dữ liệu Kaggle dù đã có file

Mỗi script trong thư mục scripts/ vẫn chạy riêng lẻ được.
"""

from pathlib import Path
import importlib
import sys
import time

# Cho phép import các file cùng thư mục scripts/ với file này
sys.path.insert(0, str(Path(__file__).resolve().parent))

# (tên file trong scripts/, mô tả)
CAC_BUOC = [
    ("download_kaggle", "Tải dữ liệu gốc từ Kaggle"),
    ("data_pipeline", "Lọc dữ liệu từ năm 2016"),
    ("download_gspc", "Tải chỉ số S&P 500 (^GSPC)"),
    ("add_gics_sector", "Thêm cột ngành GICS"),
]


def main():
    # Đọc tham số dòng lệnh
    force = "--force" in sys.argv
    tu_buoc = 0
    if "--tu-buoc" in sys.argv:
        try:
            tu_buoc = int(sys.argv[sys.argv.index("--tu-buoc") + 1])
        except (IndexError, ValueError):
            print("Cách dùng đúng: python scripts/run_scripts.py --tu-buoc 2  (số từ 0 đến 3)")
            raise SystemExit(1)

    bat_dau = time.time()

    for so_buoc, (ten_file, mo_ta) in enumerate(CAC_BUOC):
        if so_buoc < tu_buoc:
            continue

        try:
            # Import lúc cần mới import, để thiếu thư viện của bước sau
            # cũng không làm hỏng bước trước
            module = importlib.import_module(ten_file)
            if ten_file == "download_kaggle":
                module.main(force=force)
            else:
                module.main()
        except SystemExit as loi:
            if loi.code in (None, 0):
                continue
            # Script con đã in lý do lỗi, ở đây chỉ báo dừng ở bước nào
            print(f"DỪNG ở bước {so_buoc} ({mo_ta}). Sửa lỗi rồi chạy: python scripts/run_scripts.py --tu-buoc {so_buoc}")
            raise SystemExit(1)
        except ImportError as loi:
            print(f"\nDỪNG ở bước {so_buoc}: thiếu thư viện ({loi}). Hãy chạy: pip install -r requirements.txt")
            raise SystemExit(1)
        except Exception as loi:
            print(f"\nDỪNG ở bước {so_buoc} ({mo_ta}) vì lỗi: {loi}")
            print(f"   Sửa lỗi rồi chạy: python scripts/run_scripts.py --tu-buoc {so_buoc}")
            raise SystemExit(1)

        print(f"Xong bước {so_buoc}\n")

    tong_thoi_gian = time.time() - bat_dau
    print(f"HOÀN TẤT. Tổng thời gian: {tong_thoi_gian / 60:.1f} phút")


if __name__ == "__main__":
    main()
