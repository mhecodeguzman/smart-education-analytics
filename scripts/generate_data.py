from pathlib import Path
import numpy as np
import pandas as pd

BATANGAS_SCHOOLS = [
    "Batangas City East Integrated School",
    "Batangas City South National High School",
    "Alangilan Senior High School",
    "Pallocan West National High School",
    "Kumintang Ibaba Integrated School",
    "Balagtas Learning Center",
    "Batangas City Science Academy",
]

GRADE_LEVELS = [7, 8, 9, 10, 11, 12]


def generate_data(output_path: str | Path, rows: int = 1200) -> pd.DataFrame:
    rng = np.random.default_rng(42)

    df = pd.DataFrame(
        {
            "student_id": [f"STU{10000+i}" for i in range(rows)],
            "school_name": rng.choice(BATANGAS_SCHOOLS, rows),
            "grade_level": rng.choice(GRADE_LEVELS, rows),
            "attendance_rate": rng.uniform(65, 100, rows).round(2),
            "quiz_average": rng.uniform(50, 100, rows).round(2),
            "exam_average": rng.uniform(45, 100, rows).round(2),
            "assignment_completion": rng.uniform(55, 100, rows).round(2),
            "study_hours_per_week": rng.uniform(1, 20, rows).round(2),
            "behaviour_incidents": rng.integers(0, 8, rows),
            "internet_access": rng.choice(["Yes", "No"], rows, p=[0.82, 0.18]),
            "device_access": rng.choice(["Personal", "Shared", "None"], rows, p=[0.63, 0.27, 0.10]),
        }
    )

    risk_score = (
        (df["attendance_rate"] < 80).astype(int)
        + (df["quiz_average"] < 70).astype(int)
        + (df["exam_average"] < 68).astype(int)
        + (df["assignment_completion"] < 75).astype(int)
        + (df["study_hours_per_week"] < 5).astype(int)
        + (df["behaviour_incidents"] >= 4).astype(int)
        + (df["internet_access"] == "No").astype(int)
        + (df["device_access"] == "None").astype(int)
    )

    conditions = [risk_score <= 1, (risk_score >= 2) & (risk_score <= 3), risk_score >= 4]
    labels = ["Low", "Moderate", "High"]
    df["risk_level"] = np.select(conditions, labels, default="Low")
    df["final_status"] = np.where(df["risk_level"] == "High", "At Risk", "On Track")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df


if __name__ == "__main__":
    generate_data("data/student_performance_raw.csv")
