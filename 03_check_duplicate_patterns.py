
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
FILE_PATH = BASE_DIR / "data_raw" / "studentVle.csv"
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

key_cols = [
    "code_module",
    "code_presentation",
    "id_student",
    "id_site",
    "date",
]

print("Dang doc studentVle.csv...")
df = pd.read_csv(FILE_PATH)

print("\n--- A. SO DONG VA SO KHOA ---")
print("Tong so dong:", len(df))
print("So dong trung chinh xac:", int(df.duplicated().sum()))

# Dem so ban ghi cho moi khoa du kien
print("\nDang thong ke cac khoa...")

grouped = (
    df.groupby(key_cols, dropna=False, sort=False)
      .agg(
          row_count=("sum_click", "size"),
          distinct_sum_click=("sum_click", "nunique"),
      )
      .reset_index()
)

duplicate_groups = grouped[grouped["row_count"] > 1].copy()

# Cac khoa co nhieu ban ghi va gia tri sum_click khac nhau
conflicting_groups = duplicate_groups[
    duplicate_groups["distinct_sum_click"] > 1
].copy()

# Cac khoa co nhieu ban ghi nhung sum_click giong nhau
same_click_groups = duplicate_groups[
    duplicate_groups["distinct_sum_click"] == 1
].copy()

print("\n--- B. KET QUA THEO KHOA ---")
print("So khoa duy nhat:", len(grouped))
print("So khoa xuat hien nhieu hon 1 lan:", len(duplicate_groups))
print("So khoa co sum_click khac nhau:", len(conflicting_groups))
print("So khoa lap lai, sum_click giong nhau:", len(same_click_groups))

print("\n--- C. VI DU KHOA CO sum_click KHAC NHAU ---")
if conflicting_groups.empty:
    print("Khong tim thay khoa co sum_click khac nhau.")
else:
    print(conflicting_groups.head(20).to_string(index=False))
    conflicting_groups.head(200).to_csv(
        REPORT_DIR / "06_conflicting_duplicate_keys.csv",
        index=False
    )

print("\n--- D. VI DU KHOA LAP LAI, sum_click GIONG NHAU ---")
if same_click_groups.empty:
    print("Khong tim thay.")
else:
    print(same_click_groups.head(20).to_string(index=False))
    same_click_groups.head(200).to_csv(
        REPORT_DIR / "07_repeated_keys_same_clicks.csv",
        index=False
    )

# Luu bang thong ke tong hop
summary = pd.DataFrame([{
    "total_rows": len(df),
    "exact_duplicate_rows": int(df.duplicated().sum()),
    "unique_keys": len(grouped),
    "duplicate_key_groups": len(duplicate_groups),
    "groups_with_different_sum_click": len(conflicting_groups),
    "groups_with_same_sum_click": len(same_click_groups),
}])

summary.to_csv(
    REPORT_DIR / "08_duplicate_pattern_summary.csv",
    index=False
)

print("\nHoan tat. Du lieu goc khong bi thay doi.")