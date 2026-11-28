# Data plan (draft)

| Stage | Source | Purpose | Condition |
|---|---|---|---|
| 1 | Synthetic data (`ml/generate_synthetic.py`) | Build and test the pipeline | Always labeled as simulated |
| 2 | Initial survey of new mothers | Understand needs, shape the catalog | Consent form + ethical approval |
| 3 | Pilot study inside the app | Real check-ins and feedback for evaluation | Consent form + ethical approval + specialist-reviewed catalog |

Target: `helpful = 1` if the mother rates a suggestion 4 or 5 out of 5.
Split: by mother (no mother in both train and test).
Metrics: Precision@3 and NDCG@3 versus the rule-based baseline.
