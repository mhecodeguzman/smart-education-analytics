import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel
from app.config import CLEAN_DATA_PATH, MODEL_PATH

app = FastAPI(title="Education Analytics API", version="1.0.0")
model_bundle = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None


class StudentPayload(BaseModel):
    school_name: str
    grade_level: int
    attendance_rate: float
    quiz_average: float
    exam_average: float
    assignment_completion: float
    study_hours_per_week: float
    behaviour_incidents: int
    internet_access: str
    device_access: str


@app.get("/")
def home():
    return {"message": "Smart Education Analytics API for Batangas City"}


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model_bundle is not None}


@app.get("/summary")
def summary():
    df = pd.read_csv(CLEAN_DATA_PATH)
    return {
        "rows": int(len(df)),
        "schools": sorted(df["school_name"].unique().tolist()),
        "average_attendance": round(float(df["attendance_rate"].mean()), 2),
        "at_risk_students": int((df["final_status"] == "At Risk").sum()),
    }


@app.post("/predict")
def predict(payload: StudentPayload):
    if model_bundle is None:
        return {"error": "Model not found. Run the pipeline first."}

    pipeline = model_bundle["pipeline"]
    sample = pd.DataFrame([payload.model_dump()])
    prediction = pipeline.predict(sample)[0]
    probabilities = pipeline.predict_proba(sample)[0]
    classes = pipeline.classes_.tolist()
    prob_map = {cls: round(float(prob), 4) for cls, prob in zip(classes, probabilities)}
    return {"prediction": prediction, "probabilities": prob_map}
