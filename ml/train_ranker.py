"""Train and evaluate recommendation rankers against the rule-based Baseline.

Target: helpful (1/0). Split BY MOTHER so no mother appears in both train and test.
Metrics: Precision@3 and NDCG@3 per (mother, day) group, averaged.
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import ndcg_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "synthetic_interactions.csv"
MODEL_OUT = HERE / "models" / "ranker.joblib"
NUMERIC = ["sleep_mean_3d", "low_sleep_days_5d", "energy", "loneliness", "stress"]
CATEGORICAL = ["category"]


def evaluate(df: pd.DataFrame, score_col: str, k: int = 3) -> dict:
    p_at_k, ndcgs = [], []
    for _, g in df.groupby(["mother_id", "day"]):
        if g["helpful"].sum() == 0:
            continue  # NDCG is undefined without any relevant item
        top = g.sort_values(score_col, ascending=False).head(k)
        p_at_k.append(top["helpful"].mean())
        ndcgs.append(ndcg_score([g["helpful"].values], [g[score_col].values], k=k))
    return {"precision@3": round(float(np.mean(p_at_k)), 3), "ndcg@3": round(float(np.mean(ndcgs)), 3)}


def build(model):
    pre = ColumnTransformer([("num", StandardScaler(), NUMERIC), ("cat", OneHotEncoder(), CATEGORICAL)])
    return make_pipeline(pre, model)


def main():
    df = pd.read_csv(DATA)
    train_idx, test_idx = next(GroupShuffleSplit(n_splits=1, test_size=0.3, random_state=0).split(df, groups=df["mother_id"]))
    train, test = df.iloc[train_idx].copy(), df.iloc[test_idx].copy()

    # Baseline: rule score, with a random tie-break so ties are not ordered by catalog position
    rng = np.random.default_rng(0)
    test["baseline"] = test["rule_score"] + rng.random(len(test)) * 1e-3
    results = {"rule-based baseline": evaluate(test, "baseline")}

    models = {
        "logistic regression": LogisticRegression(max_iter=1000),
        "gradient boosting": GradientBoostingClassifier(random_state=0),
    }
    best_name, best_model, best_ndcg = None, None, -1.0
    for name, model in models.items():
        pipe = build(model).fit(train[NUMERIC + CATEGORICAL], train["helpful"])
        test[name] = pipe.predict_proba(test[NUMERIC + CATEGORICAL])[:, 1]
        results[name] = evaluate(test, name)
        if results[name]["ndcg@3"] > best_ndcg:
            best_name, best_model, best_ndcg = name, pipe, results[name]["ndcg@3"]

    print("Results on held-out mothers (SYNTHETIC data):")
    for name, r in results.items():
        print(f"  {name:22s} {r}")
    MODEL_OUT.parent.mkdir(exist_ok=True)
    joblib.dump(best_model, MODEL_OUT)
    print(f"Saved best model ({best_name}) to {MODEL_OUT}")


if __name__ == "__main__":
    main()
