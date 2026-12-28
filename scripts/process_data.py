from pathlib import Path
import sqlite3
import pandas as pd
from app.config import RAW_DATA_PATH, CLEAN_DATA_PATH, DB_PATH


def process_data(raw_path: str | Path = RAW_DATA_PATH, clean_path: str | Path = CLEAN_DATA_PATH, db_path: str | Path = DB_PATH) -> pd.DataFrame:
    raw_path = Path(raw_path)
    clean_path = Path(clean_path)
    db_path = Path(db_path)

    df = pd.read_csv(raw_path)
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.drop_duplicates(subset=["student_id"])

    numeric_cols = [
        "attendance_rate",
        "quiz_average",
        "exam_average",
        "assignment_completion",
        "study_hours_per_week",
        "behaviour_incidents",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df[col] = df[col].fillna(df[col].median())

    for col in ["school_name", "internet_access", "device_access", "risk_level", "final_status"]:
        df[col] = df[col].fillna("Unknown")

    df["overall_average"] = ((df["quiz_average"] + df["exam_average"]) / 2).round(2)

    clean_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(clean_path, index=False)

    conn = sqlite3.connect(db_path)
    df.to_sql("student_performance", conn, if_exists="replace", index=False)
    conn.close()
    return df


if __name__ == "__main__":
    process_data()
