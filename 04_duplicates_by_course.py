
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
FILE_PATH = BASE_DIR / "data_raw" / "studentVle.csv"
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(FILE_PATH)

# Xac dinh dong trung chinh xac theo ca 6 cot
df["is_exact_duplicate"] = df.duplicated(keep="first")

# Thong ke theo khoa hoc va dot trien khai
summary = (
    df.groupby(["code_module", "code_presentation"], dropna=False)
      .agg(
          total_rows=("is_exact_duplicate", "size"),
          exact_duplicate_rows=("is_exact_duplicate", "sum"),
      )
      .reset_index()
)

summary["duplicate_percent"] = (
    summary["exact_duplicate_rows"] / summary["total_rows"] * 100
).round(2)

summary = summary.sort_values(
    "duplicate_percent", ascending=False
)

summary.to_csv(
    REPORT_DIR / "09_duplicates_by_course.csv",
    index=False
)

print(summary.to_string(index=False))
print("\nDa luu reports/09_duplicates_by_course.csv")
print("Du lieu goc khong bi thay doi.")