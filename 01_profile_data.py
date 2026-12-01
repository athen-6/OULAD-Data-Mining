
from pathlib import Path
import pandas as pd

# Thu muc goc cua du an
BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data_raw"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# 7 bang du lieu goc
FILES = [
    "assessments.csv",
    "courses.csv",
    "studentAssessment.csv",
    "studentInfo.csv",
    "studentRegistration.csv",
    "studentVle.csv",
    "vle.csv",
]

summary = []
missing_details = []
duplicate_details = []

for filename in FILES:
    path = RAW_DIR / filename

    print(f"\n{'=' * 60}")
    print(f"DANG KIEM TRA: {filename}")

    # Doc du lieu, chua thay doi hay xoa dong nao
    df = pd.read_csv(path)

    print("Kich thuoc:", df.shape)
    print("Cac cot:", df.columns.tolist())
    print("\nKieu du lieu:")
    print(df.dtypes.to_string())

    # Thong ke gia tri thieu
    missing = df.isna().sum()
    missing = missing[missing > 0]

    if not missing.empty:
        print("\nCot co gia tri thieu:")
        print(missing.to_string())

        for column, count in missing.items():
            missing_details.append({
                "file": filename,
                "column": column,
                "missing_count": int(count),
                "missing_percent": round(count / len(df) * 100, 2),
            })
    else:
        print("\nKhong co gia tri thieu theo pandas.")

    # Dem dong trung lap toan bo cot
    exact_duplicates = int(df.duplicated().sum())
    print("\nSo dong trung lap toan bo cot:", exact_duplicates)

    duplicate_details.append({
        "file": filename,
        "exact_duplicate_rows": exact_duplicates,
    })

    summary.append({
        "file": filename,
        "rows": len(df),
        "columns": len(df.columns),
        "exact_duplicate_rows": exact_duplicates,
    })

    # In mot vai dong de quan sat
    print("\n5 dong dau:")
    print(df.head().to_string(index=False))

# Luu ket qua kiem tra, khong ghi de len du lieu goc
pd.DataFrame(summary).to_csv(
    REPORT_DIR / "01_table_summary.csv", index=False
)

pd.DataFrame(
    missing_details,
    columns=["file", "column", "missing_count", "missing_percent"]
).to_csv(
    REPORT_DIR / "02_missing_values.csv", index=False
)

pd.DataFrame(duplicate_details).to_csv(
    REPORT_DIR / "03_exact_duplicates.csv", index=False
)

print("\n\nDA HOAN TAT KIEM TRA BAN DAU.")
print("Ket qua duoc luu trong thu muc reports.")
print("Du lieu goc trong data_raw khong bi sua.")