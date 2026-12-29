# Smart Education Analytics

An end-to-end data platform that identifies students at risk of falling behind.
It generates a synthetic dataset, runs it through an ETL pipeline into SQLite,
trains a Random Forest classifier, and serves predictions through a REST API and
an interactive dashboard.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.5-F7931E?logo=scikitlearn&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40-FF4B4B?logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Hadoop](https://img.shields.io/badge/Hadoop_HDFS-3.3.6-66CCFF?logo=apachehadoop&logoColor=black)

> Built as a final project for CpEE 402 (Cognate Elective 2 — Big Data) at
> Batangas State University. The dataset is **synthetic**, modelled on seven
> secondary schools in Batangas City, Philippines. No real student records are
> used anywhere in this repository.

---

## Screenshots

**Dashboard** — filter by school and grade level, with headline metrics across 1,200 students.

![Dashboard](docs/dashboard.png)

**Analysis** — attendance against exam average, coloured by predicted status, above the record table.

![Analysis](docs/analysis.png)

**Single-student prediction** — the trained model scored through the dashboard form.

![Prediction](docs/prediction.png)

**Storage layer** — Hadoop HDFS NameNode holding the raw, clean and model directories.

![HDFS](docs/hdfs.png)

---

## Results

A Random Forest classifier (150 trees) predicts whether a student is `At Risk`
or `On Track` from ten features, evaluated on a stratified 20% hold-out set of
240 students.

| Metric | At Risk | On Track |
|---|---|---|
| Precision | 0.98 | 0.91 |
| Recall | 0.76 | 0.99 |
| F1-score | 0.86 | 0.95 |
| Support | 67 | 173 |

**Overall accuracy: 92.92%**

The precision/recall split is the interesting part. When the model flags a
student as at risk it is almost always right (0.98 precision), but it only
catches 76% of the students who actually are. For an early-warning system that
trade-off is backwards — missing an at-risk student costs more than reviewing
one extra false positive. See [Limitations](#limitations).

---

## Architecture

```
scripts/generate_data.py     1,200 synthetic student records, seeded
          │
          ▼
scripts/process_data.py      deduplicate · coerce types · median-fill
          │                  gaps · derive overall_average
          ├──────────────►   data/student_performance_clean.csv
          └──────────────►   data/education_analytics.db   (SQLite)
          │
          ▼
scripts/train_model.py       ColumnTransformer (one-hot + passthrough)
          │                  → RandomForestClassifier
          └──────────────►   data/student_risk_model.joblib
          │
          ├──────────────►   app/api.py         FastAPI  :8000
          └──────────────►   app/dashboard.py   Streamlit :8501
```

The whole pipeline runs end to end with one command, and the data generator is
seeded, so results reproduce exactly.

---

## Quick start

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows
source .venv/bin/activate           # macOS / Linux

pip install -r requirements.txt
python -m scripts.run_pipeline
```

Start the API:

```bash
uvicorn app.api:app --reload
```

Start the dashboard, in a second terminal:

```bash
streamlit run app/dashboard.py
```

| Service | URL |
|---|---|
| API | http://127.0.0.1:8000 |
| Interactive API docs | http://127.0.0.1:8000/docs |
| Dashboard | http://localhost:8501 |

---

## API

| Method | Endpoint | Returns |
|---|---|---|
| `GET` | `/` | Service name |
| `GET` | `/health` | Status and whether the model loaded |
| `GET` | `/summary` | Row count, school list, mean attendance, at-risk count |
| `POST` | `/predict` | Predicted status with class probabilities |

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "school_name": "Alangilan Senior High School",
    "grade_level": 10,
    "attendance_rate": 72.5,
    "quiz_average": 64.0,
    "exam_average": 58.5,
    "assignment_completion": 61.0,
    "study_hours_per_week": 3.5,
    "behaviour_incidents": 4,
    "internet_access": "No",
    "device_access": "None"
  }'
```

```json
{
  "prediction": "At Risk",
  "probabilities": { "At Risk": 0.98, "On Track": 0.02 }
}
```

---

## Dashboard

Built with Streamlit and Plotly. Filter by school and grade level, then explore:

- Risk level distribution
- Average performance by school
- Attendance against exam average
- A form that scores a single student through the trained model

---

## Dataset

1,200 records across 7 schools and grades 7–12.

| Column | Type | Description |
|---|---|---|
| `student_id` | str | Synthetic identifier |
| `school_name` | cat | One of 7 Batangas City schools |
| `grade_level` | int | 7 to 12 |
| `attendance_rate` | float | Percentage, 65–100 |
| `quiz_average` | float | 50–100 |
| `exam_average` | float | 45–100 |
| `assignment_completion` | float | 55–100 |
| `study_hours_per_week` | float | 1–20 |
| `behaviour_incidents` | int | 0–7 |
| `internet_access` | cat | Yes / No |
| `device_access` | cat | Personal / Shared / None |
| `risk_level` | cat | Low / Moderate / High — **target** |
| `final_status` | cat | On Track / At Risk — **target** |

Class balance: 863 On Track, 337 At Risk.

`data/queries.sql` holds the SQL analytics queries used against the SQLite
database — average score by school, at-risk counts by grade, attendance
summaries.

---

## Project structure

```
├── app/
│   ├── api.py            FastAPI service
│   ├── dashboard.py      Streamlit dashboard
│   └── config.py         Centralised paths
├── scripts/
│   ├── generate_data.py  Synthetic dataset generator
│   ├── process_data.py   ETL into CSV and SQLite
│   ├── train_model.py    Model training and evaluation
│   └── run_pipeline.py   Runs all three in order
├── data/                 Generated datasets, SQLite db, model, SQL queries
├── services/             systemd unit for scheduled pipeline runs
└── docs/                 Technical paper draft
```

---

## Limitations

Stated plainly, because they shape how far the results can be trusted:

- **Synthetic data.** Records are generated from seeded distributions, and the
  risk label is derived from a rule over those same features. High accuracy
  partly reflects the model recovering a known rule, not discovering structure
  in real behaviour. Performance on real student data would be lower.
- **Recall on the minority class is the weak point.** At 0.76, roughly a quarter
  of at-risk students are missed. For an early-warning tool, recall matters more
  than precision — a class-weighted model or a lowered decision threshold would
  trade some false positives for better coverage.
- **No temporal dimension.** Each student is a single snapshot, so the model
  cannot detect a decline in progress over a term, which is what an intervention
  system would actually want.
- **No fairness evaluation.** Features such as `internet_access` and
  `device_access` are proxies for household income. A deployed version would
  need per-group error analysis before being used for anything consequential.

---

## Deployment environment

The prototype ran on **Ubuntu Server 24.04 inside Oracle VirtualBox**, which gave it
a Linux server environment rather than a developer laptop.

| Component | Role |
|---|---|
| Hadoop HDFS 3.3.6 | Big-data storage layer, with `raw`, `clean` and `model` directories |
| PySpark | Installed for distributed processing as the dataset grows |
| systemd | `services/education_pipeline.service` runs the pipeline as a managed service |
| VirtualBox port forwarding | Controlled network access to the API and dashboard |

The HDFS transfers were performed through the Hadoop CLI rather than from the
Python scripts, so they are not reproduced in this repository. SQLite is the
relational layer the application actually queries; HDFS held the file-level
artefacts.

---

## Team

Group 8 — Bachelor of Science in Computer Engineering, Batangas State University,
Alangilan Campus. Course adviser: Engr. Kurt Cydrick Atienza.

Crisenciano Altamirano Jr. · **Mheco De Guzman** · Akisha Gweneth Eleazar ·
Erlynne Evangelista · Romavele Anne Jolo · Cedrick Madlangbayan

---

## Tech stack

Python · pandas · NumPy · scikit-learn · FastAPI · Streamlit · Plotly · SQLite ·
joblib · Hadoop HDFS · PySpark · Ubuntu Server
