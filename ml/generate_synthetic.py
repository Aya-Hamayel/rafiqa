"""Generate SYNTHETIC interaction data to develop and test the ML pipeline.

IMPORTANT: this data is simulated from rules we wrote ourselves. It proves the pipeline works;
it says NOTHING about real mothers. State this clearly in the report. Real evaluation needs
pilot data collected with consent and ethical approval.
"""
import csv
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_MOTHERS = 200
DAYS = 14
ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog" / "recommendations_seed.csv"
OUT = Path(__file__).resolve().parent / "data" / "synthetic_interactions.csv"


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def main():
    rng = np.random.default_rng(SEED)
    with open(CATALOG, encoding="utf-8") as f:
        catalog = list(csv.DictReader(f))
    categories = ["rest", "emotional", "social", "educational"]
    rows = []
    for m in range(N_MOTHERS):
        # each simulated mother has hidden personal traits
        base_sleep = rng.normal(5.5, 1.2)
        base_energy = rng.normal(3.0, 0.8)
        base_lonely = rng.normal(2.8, 1.0)
        base_stress = rng.normal(3.0, 0.9)
        likes_social = rng.normal(0, 0.7)
        history = []
        for d in range(DAYS):
            sleep = float(np.clip(rng.normal(base_sleep, 1.0), 2, 10))
            energy = float(np.clip(rng.normal(base_energy, 0.7), 1, 5))
            lonely = float(np.clip(rng.normal(base_lonely, 0.8), 1, 5))
            stress = float(np.clip(rng.normal(base_stress, 0.8), 1, 5))
            history.append(sleep)
            sleep3 = float(np.mean(history[-3:]))
            low_sleep_days = sum(1 for s in history[-5:] if s < 5)
            for item in catalog:
                cat = item["category"]
                # rule score = the Baseline logic (needs matched by simple thresholds)
                rule_score = 2.0 * (
                    (cat == "rest" and low_sleep_days >= 3)
                    or (cat == "social" and energy <= 2.5 and lonely >= 4)
                    or (cat == "emotional" and stress >= 4)
                )
                # hidden "ground truth" of helpfulness, DIFFERENT from the rules, plus noise
                logit = -0.8
                if cat == "rest":
                    logit += 0.9 * (6 - sleep3) / 2
                if cat == "social":
                    logit += 0.7 * (lonely - 3) + likes_social
                if cat == "emotional":
                    logit += 0.6 * (stress - 3)
                if cat == "educational":
                    logit += 0.2
                helpful = int(rng.random() < sigmoid(logit + rng.normal(0, 0.5)))
                rows.append({
                    "mother_id": m, "day": d, "recommendation_id": item["recommendation_id"],
                    "category": cat, "sleep_mean_3d": round(sleep3, 2), "low_sleep_days_5d": low_sleep_days,
                    "energy": round(energy, 2), "loneliness": round(lonely, 2), "stress": round(stress, 2),
                    "rule_score": rule_score, "helpful": helpful,
                })
    df = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Wrote {len(df)} rows to {OUT} (SYNTHETIC DATA)")


if __name__ == "__main__":
    main()
