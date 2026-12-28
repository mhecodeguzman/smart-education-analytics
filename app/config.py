from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DATA_PATH = DATA_DIR / "student_performance_raw.csv"
CLEAN_DATA_PATH = DATA_DIR / "student_performance_clean.csv"
MODEL_PATH = DATA_DIR / "student_risk_model.joblib"
DB_PATH = DATA_DIR / "education_analytics.db"
