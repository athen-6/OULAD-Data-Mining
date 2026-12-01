
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
FILE_PATH = BASE_DIR / "data_raw" / "studentVle.csv"
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("Dang doc studentVle.csv...")
df = pd.read_csv(FILE_PATH)

# Cac cot du kien tao thanh khoa cua mot ban ghi hoat dong
key_cols = [
    "code_module",
    "code_presentation",
    "id_student",
    "id_site",
    "date",
]

# 1. Kiem tra kich thuoc va ty le dong trung lap chinh xac
exact_duplicate_count = int(df.duplicated().sum())

print("\n--- 1. TONG QUAN ---")
print("So dong:", len(df))
print("So cot:", len(df.columns))
print("Dong trung lap chinh xac:", exact_duplicate_count)
print(
    "Ty le dong trung lap tren tong so dong (%):",
    round(exact_duplicate_count / len(df) * 100, 2)
)

# 2. Xem cac dong trung lap chinh xac
exact_duplicates = df[df.duplicated(keep=False)]

print("\n--- 2. VI DU DONG TRUNG LAP CHINH XAC ---")
if exact_duplicates.empty:
    print("Khong tim thay.")
else:
    print(exact_duplicates.head(20).to_string(index=False))
    exact_duplicates.head(200).to_csv(
        REPORT_DIR / "04_studentVle_duplicate_sample.csv",
        index=False
    )

# 3. Kiem tra khoa du kien co bi lap khong
missing_key_cols = [c for c in key_cols if c not in df.columns]

print("\n--- 3. KIEM TRA KHOA DU KIEN ---")
if missing_key_cols:
    print("Thieu cot:", missing_key_cols)
else:
    duplicate_key_mask = df.duplicated(
        subset=key_cols,
        keep=False
    )
    duplicate_key_rows = df[duplicate_key_mask]

    print(
        "So dong thuoc nhom co khoa bi lap:",
        int(duplicate_key_mask.sum())
    )

    if not duplicate_key_rows.empty:
        print("\nVi du cac khoa bi lap:")
        print(
            duplicate_key_rows
            .sort_values(key_cols)
            .head(20)
            .to_string(index=False)
        )

        duplicate_key_rows.head(200).to_csv(
            REPORT_DIR / "05_studentVle_duplicate_keys_sample.csv",
            index=False
        )

print("\nHoan tat dieu tra.")
print("Khong xoa hay ghi de du lieu goc.")