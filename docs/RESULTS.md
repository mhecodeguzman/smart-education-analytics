# Model results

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

The model is highly precise when it flags a student (0.98), and recall on the
at-risk class is the metric targeted for improvement — class weighting and a
tuned decision threshold are the next step for an early-warning use case, where
coverage matters more than precision.

