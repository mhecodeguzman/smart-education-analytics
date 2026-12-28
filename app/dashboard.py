import joblib
import pandas as pd
import plotly.express as px
import streamlit as st
from app.config import CLEAN_DATA_PATH, MODEL_PATH

st.set_page_config(page_title="Education Analytics Dashboard", layout="wide")
st.title("Smart Education Analytics Dashboard — Batangas City")
st.caption("Prototype for student performance monitoring and at-risk prediction")

if not CLEAN_DATA_PATH.exists():
    st.error("Clean dataset not found. Run: python -m scripts.run_pipeline")
    st.stop()


df = pd.read_csv(CLEAN_DATA_PATH)

school_filter = st.sidebar.multiselect("Select school(s)", sorted(df["school_name"].unique()), default=sorted(df["school_name"].unique()))
grade_filter = st.sidebar.multiselect("Select grade level(s)", sorted(df["grade_level"].unique()), default=sorted(df["grade_level"].unique()))

filtered = df[df["school_name"].isin(school_filter) & df["grade_level"].isin(grade_filter)]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Students", len(filtered))
col2.metric("Avg Attendance", f"{filtered['attendance_rate'].mean():.2f}%")
col3.metric("Avg Overall Score", f"{filtered['overall_average'].mean():.2f}")
col4.metric("At-Risk Students", int((filtered["final_status"] == "At Risk").sum()))

st.subheader("Risk Level Distribution")
fig1 = px.histogram(filtered, x="risk_level", color="risk_level")
st.plotly_chart(fig1, use_container_width=True)

st.subheader("Average Performance by School")
by_school = filtered.groupby("school_name", as_index=False)[["attendance_rate", "overall_average"]].mean()
fig2 = px.bar(by_school, x="school_name", y="overall_average", hover_data=["attendance_rate"])
st.plotly_chart(fig2, use_container_width=True)

st.subheader("Attendance vs Exam Average")
fig3 = px.scatter(filtered, x="attendance_rate", y="exam_average", color="final_status", hover_data=["school_name", "grade_level"])
st.plotly_chart(fig3, use_container_width=True)

st.subheader("Sample Records")
st.dataframe(filtered.head(25), use_container_width=True)

st.subheader("Single Student Risk Prediction")
if MODEL_PATH.exists():
    model_bundle = joblib.load(MODEL_PATH)
    pipeline = model_bundle["pipeline"]

    with st.form("predict_form"):
        school_name = st.selectbox("School", sorted(df["school_name"].unique()))
        grade_level = st.selectbox("Grade Level", sorted(df["grade_level"].unique()))
        attendance_rate = st.slider("Attendance Rate", 50.0, 100.0, 85.0)
        quiz_average = st.slider("Quiz Average", 40.0, 100.0, 75.0)
        exam_average = st.slider("Exam Average", 40.0, 100.0, 75.0)
        assignment_completion = st.slider("Assignment Completion", 40.0, 100.0, 80.0)
        study_hours_per_week = st.slider("Study Hours / Week", 0.0, 25.0, 6.0)
        behaviour_incidents = st.slider("Behaviour Incidents", 0, 10, 1)
        internet_access = st.selectbox("Internet Access", ["Yes", "No"])
        device_access = st.selectbox("Device Access", ["Personal", "Shared", "None"])
        submitted = st.form_submit_button("Predict")

    if submitted:
        sample = pd.DataFrame([
            {
                "school_name": school_name,
                "grade_level": grade_level,
                "attendance_rate": attendance_rate,
                "quiz_average": quiz_average,
                "exam_average": exam_average,
                "assignment_completion": assignment_completion,
                "study_hours_per_week": study_hours_per_week,
                "behaviour_incidents": behaviour_incidents,
                "internet_access": internet_access,
                "device_access": device_access,
            }
        ])
        pred = pipeline.predict(sample)[0]
        probs = pipeline.predict_proba(sample)[0]
        cls = pipeline.classes_.tolist()
        st.success(f"Predicted Status: {pred}")
        st.write({c: round(float(p), 4) for c, p in zip(cls, probs)})
else:
    st.info("Model not found yet. Run the pipeline first.")
