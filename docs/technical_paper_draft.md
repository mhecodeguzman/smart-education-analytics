# Smart Education Analytics System for Student Performance Monitoring in Batangas City

## Abstract
This project proposes a small-scale big data analytics prototype for monitoring student performance and identifying at-risk learners in Batangas City schools. The system uses synthetic student data, Python-based ETL, SQLite storage, machine learning for risk prediction, and a Streamlit dashboard for visualization.

## Chosen Domain
Education.

## Problem Statement
Schools often struggle to identify students who are at risk of poor performance early enough for intervention. Manual monitoring is slow and difficult when data grows in size and variety.

## Proposed Solution
Build an analytics system that ingests student records, processes attendance and academic indicators, predicts which students are at risk, and visualizes school-level insights.

## Data Requirements
- Source: synthetic data representing Batangas City schools
- Volume: scalable from hundreds to thousands of student records
- Velocity: can be extended to near-real-time updates
- Variety: categorical and numerical student indicators

## Architecture Design
Data generation -> cleaning/ETL -> SQLite storage -> ML model training -> FastAPI service -> Streamlit dashboard.

## Analytical Methods
- Descriptive analytics: attendance and score summaries
- Predictive analytics: Random Forest classification for at-risk prediction

## Ethics and Privacy
The prototype uses synthetic data only. A real deployment must anonymize student records and comply with privacy policies.

## Impact
This system can help school administrators identify risk patterns earlier and allocate interventions more effectively.
