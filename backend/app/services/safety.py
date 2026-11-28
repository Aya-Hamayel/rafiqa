"""Safety rules. The AI never diagnoses; these are fixed, reviewable rules."""


def epds_safety_check(answers: list[int], cutoff: int | None = None) -> dict:
    """answers: 10 scored values (0-3), reverse scoring already applied.

    Item 10 (index 9) asks about thoughts of self-harm: any value above 0
    triggers safety mode immediately, regardless of the total score.
    `cutoff` must come from an approved reference and a specialist (None = not set).
    """
    if len(answers) != 10 or any(a not in (0, 1, 2, 3) for a in answers):
        raise ValueError("EPDS needs exactly 10 answers, each scored 0-3")
    total = sum(answers)
    item10_flag = answers[9] > 0
    cutoff_reached = None if cutoff is None else total >= cutoff
    return {
        "total_score": total,
        "item10_flag": item10_flag,
        "cutoff_reached": cutoff_reached,
        "safety_mode": item10_flag or bool(cutoff_reached),
    }
