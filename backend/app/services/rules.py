"""Rule-based recommendation engine (the Baseline the ML model is compared against)."""
import csv
from pathlib import Path

ENGINE_VERSION = "rules-0.1"
CATALOG_PATH = Path(__file__).resolve().parents[3] / "catalog" / "recommendations_seed.csv"


def load_catalog(path: Path = CATALOG_PATH) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def identify_needs(summary: dict) -> dict[str, str]:
    """Return {need: reason}. Thresholds are placeholders, to be reviewed by a specialist."""
    needs: dict[str, str] = {}
    if summary.get("low_sleep_days_5d", 0) >= 3:
        needs["rest"] = "سجّلتِ نومًا قليلًا في 3 من آخر 5 أيام"
    if (summary.get("energy_mean_3d") or 5) <= 2 and (summary.get("loneliness_mean_3d") or 0) >= 4:
        needs["social"] = "طاقتك منخفضة وتشعرين بالوحدة في الأيام الأخيرة"
    if (summary.get("stress_mean_3d") or 0) >= 4:
        needs["emotional"] = "مستوى التوتر مرتفع في الأيام الأخيرة"
    return needs


def recommend(summary: dict, catalog: list[dict], recently_shown: set[str] | None = None, k: int = 3) -> list[dict]:
    recently_shown = recently_shown or set()
    needs = identify_needs(summary)
    ranked = []
    for item in catalog:
        if item["status"] not in ("approved", "draft"):  # in production: approved only
            continue
        cat = item["category"]
        score = (2.0 if cat in needs else 0.0) - (1.0 if item["recommendation_id"] in recently_shown else 0.0)
        if score > 0:
            ranked.append({
                "recommendation_id": item["recommendation_id"],
                "category": cat,
                "content_ar": item["content_ar"],
                "reason": needs[cat],
                "score": score,
                "engine_version": ENGINE_VERSION,
            })
    ranked.sort(key=lambda r: -r["score"])
    return ranked[:k]
