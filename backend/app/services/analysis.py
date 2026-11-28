"""Pattern analysis: simple statistics over daily check-ins (not machine learning)."""
from statistics import mean, pstdev


def trend_slope(values: list[float]) -> float:
    """Least-squares slope per day. Positive = rising, negative = falling."""
    n = len(values)
    if n < 2:
        return 0.0
    xs = list(range(n))
    x_bar, y_bar = mean(xs), mean(values)
    num = sum((x - x_bar) * (y - y_bar) for x, y in zip(xs, values))
    den = sum((x - x_bar) ** 2 for x in xs)
    return num / den if den else 0.0


def z_score_vs_baseline(today: float, history: list[float]) -> float:
    """How far today is from the mother's own average, in standard deviations."""
    if len(history) < 3:
        return 0.0
    sd = pstdev(history)
    return (today - mean(history)) / sd if sd else 0.0


def summarize(checkins: list[dict]) -> dict:
    """checkins: oldest -> newest, each with mood, energy, sleep_hours, stress, loneliness."""
    if not checkins:
        return {}
    last3, last5, last7 = checkins[-3:], checkins[-5:], checkins[-7:]

    def col(rows, key):
        return [r[key] for r in rows if r.get(key) is not None]

    sleep5 = col(last5, "sleep_hours")
    return {
        "days_recorded": len(checkins),
        "sleep_mean_3d": mean(col(last3, "sleep_hours")) if col(last3, "sleep_hours") else None,
        "sleep_mean_7d": mean(col(last7, "sleep_hours")) if col(last7, "sleep_hours") else None,
        "low_sleep_days_5d": sum(1 for s in sleep5 if s < 5),  # threshold: to be reviewed by a specialist
        "energy_slope_7d": trend_slope(col(last7, "energy")),
        "mood_slope_7d": trend_slope(col(last7, "mood")),
        "energy_mean_3d": mean(col(last3, "energy")) if col(last3, "energy") else None,
        "stress_mean_3d": mean(col(last3, "stress")) if col(last3, "stress") else None,
        "loneliness_mean_3d": mean(col(last3, "loneliness")) if col(last3, "loneliness") else None,
    }
