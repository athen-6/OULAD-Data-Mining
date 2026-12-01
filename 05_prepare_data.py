
from pathlib import Path
from collections import Counter
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent

RAW = BASE_DIR / "data_raw"
CLEAN = BASE_DIR / "data_clean"
REPORTS = BASE_DIR / "reports"
ANALYSIS = BASE_DIR / "data_analysis"

for folder in [CLEAN, REPORTS, ANALYSIS]:
    folder.mkdir(exist_ok=True)

files = [
    "courses",
    "assessments",
    "studentInfo",
    "studentRegistration",
    "studentAssessment",
    "vle",
    "studentVle"
]

metrics = Counter()
tables = {}

# Doc du lieu, nhan dien ky tu thieu
options = {
    "dtype": "string",
    "keep_default_na": False,
    "na_values": ["", "?"]
}

course_key = ["code_module", "code_presentation"]
student_key = course_key + ["id_student"]
site_key = course_key + ["id_site"]

primary_keys = {
    "courses": course_key,
    "assessments": ["id_assessment"],
    "studentInfo": student_key,
    "studentRegistration": student_key,
    "studentAssessment": ["id_student", "id_assessment"],
    "vle": site_key
}


# Kiem tra gia tri thieu va so dong
def audit(name, df):
    metrics[name, "total_rows"] += len(df)

    for col in df.columns:
        metrics[name, f"missing_{col}"] += int(
            df[col].isna().sum()
        )


# Kiem tra mien gia tri so
def check_range(name, df, col, lower, upper=None):
    values = pd.to_numeric(df[col], errors="coerce")

    invalid = values.isna() | (values < lower)

    if upper is not None:
        invalid = invalid | (values > upper)

    invalid = df[col].notna() & invalid.fillna(False)

    metrics[name, f"invalid_{col}"] += int(
        invalid.sum()
    )


# Kiem tra khoa lien ket
def check_fk(name, df, parent, keys):
    child_index = pd.MultiIndex.from_frame(df[keys])
    parent_index = pd.MultiIndex.from_frame(
        tables[parent][keys].dropna()
    )

    invalid = (
        ~child_index.isin(parent_index)
        | df[keys].isna().any(axis=1).to_numpy()
    )

    metrics[name, f"unmatched_{parent}"] += int(
        invalid.sum()
    )


# 1. Xu ly 6 bang nho
for name in files[:-1]:
    print("Dang xu ly:", name)

    df = pd.read_csv(RAW / f"{name}.csv", **options)
    tables[name] = df

    audit(name, df)

    keys = primary_keys[name]

    metrics[name, "duplicate_key_rows"] = int(
        df.duplicated(subset=keys).sum()
    )

    metrics[name, "missing_key_rows"] = int(
        df[keys].isna().any(axis=1).sum()
    )


# 2. Kiem tra mien gia tri
check_range(
    "studentAssessment",
    tables["studentAssessment"],
    "score", 0, 100
)

check_range(
    "studentInfo",
    tables["studentInfo"],
    "studied_credits", 0
)

check_range(
    "studentInfo",
    tables["studentInfo"],
    "num_of_prev_attempts", 0
)

check_range(
    "assessments",
    tables["assessments"],
    "weight", 0, 100
)

valid_results = [
    "Pass", "Fail", "Withdrawn", "Distinction"
]

result = tables["studentInfo"]["final_result"]

metrics["studentInfo", "invalid_final_result"] = int(
    (result.notna() & ~result.isin(valid_results)).sum()
)


# 3. Kiem tra khoa lien ket
for name in [
    "studentInfo",
    "studentRegistration",
    "assessments",
    "vle"
]:
    check_fk(name, tables[name], "courses", course_key)

check_fk(
    "studentRegistration",
    tables["studentRegistration"],
    "studentInfo", student_key
)

check_fk(
    "studentAssessment",
    tables["studentAssessment"],
    "assessments", ["id_assessment"]
)


# 4. Luu 6 bang da chuan hoa gia tri thieu
for name, df in tables.items():
    df.to_csv(
        CLEAN / f"{name}.csv",
        index=False,
        na_rep=""
    )


# 5. Xu ly studentVle theo tung phan
# Tranh doc hon 10 trieu dong cung luc
output = CLEAN / "studentVle.csv"

for i, chunk in enumerate(pd.read_csv(
    RAW / "studentVle.csv",
    chunksize=500000,
    **options
)):
    print("Dang xu ly studentVle - phan", i + 1)

    audit("studentVle", chunk)

    check_range(
        "studentVle", chunk, "sum_click", 0
    )

    check_fk(
        "studentVle", chunk,
        "studentInfo", student_key
    )

    check_fk(
        "studentVle", chunk,
        "vle", site_key
    )

    # Khong xoa dong trung hoac ngoai le
    chunk.to_csv(
        output,
        mode="w" if i == 0 else "a",
        header=(i == 0),
        index=False,
        na_rep=""
    )


# 6. Luu bao cao kiem tra
report = pd.DataFrame([
    {
        "table": table,
        "metric": metric,
        "count": count
    }
    for (table, metric), count in metrics.items()
])

report.to_csv(
    REPORTS / "10_data_quality_report.csv",
    index=False
)

print("\n--- KET QUA KIEM TRA ---")
print(
    report[report["count"] > 0]
    .to_string(index=False)
)

print("\nDA HOAN TAT CHUAN HOA BAN DAU.")
print("Du lieu lam viec: data_clean")
print("Bao cao: reports/10_data_quality_report.csv")
print("Khong xoa dong, khong ghi de du lieu goc.")
