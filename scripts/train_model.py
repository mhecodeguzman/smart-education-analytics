from pathlib import Path
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from app.config import CLEAN_DATA_PATH, MODEL_PATH


def train_model(clean_path: str | Path = CLEAN_DATA_PATH, model_path: str | Path = MODEL_PATH):
    df = pd.read_csv(clean_path)

    X = df[
        [
            "school_name",
            "grade_level",
            "attendance_rate",
            "quiz_average",
            "exam_average",
            "assignment_completion",
            "study_hours_per_week",
            "behaviour_incidents",
            "internet_access",
            "device_access",
        ]
    ]
    y = df["final_status"]

    categorical = ["school_name", "internet_access", "device_access"]
    numeric = [
        "grade_level",
        "attendance_rate",
        "quiz_average",
        "exam_average",
        "assignment_completion",
        "study_hours_per_week",
        "behaviour_incidents",
    ]

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
            ("num", "passthrough", numeric),
        ]
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", RandomForestClassifier(n_estimators=150, random_state=42)),
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    pipeline.fit(X_train, y_train)
    preds = pipeline.predict(X_test)

    metrics = {
        "accuracy": float(accuracy_score(y_test, preds)),
        "report": classification_report(y_test, preds),
    }

    model_path = Path(model_path)
    joblib.dump({"pipeline": pipeline, "metrics": metrics}, model_path)
    return metrics


if __name__ == "__main__":
    m = train_model()
    print(m)
