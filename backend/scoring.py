from __future__ import annotations

DIMENSION_MAX = {
    "problem_clarity": 20,
    "differentiation": 20,
    "market_focus": 15,
    "execution_plan": 20,
    "founder_fit": 10,
    "production_readiness": 15,
}


def compute_score(
    thor_scores: dict[str, int],
    market_quality: int | None = None,
    founder_fit: int | None = None,
) -> tuple[int, dict[str, int]]:
    breakdown = {
        "problem_clarity": min(thor_scores.get("problem_clarity", 0), 20),
        "differentiation": min(thor_scores.get("differentiation", 0), 20),
        "market_focus": min(market_quality if market_quality is not None else 8, 15),
        "execution_plan": min(thor_scores.get("execution_plan", 0), 20),
        "founder_fit": min(founder_fit if founder_fit is not None else 5, 10),
        "production_readiness": min(thor_scores.get("production_readiness", 0), 15),
    }
    total = sum(breakdown.values())
    return total, breakdown


def assess_market_quality(freya_output: dict) -> int:
    score = 0
    if freya_output.get("icp"):
        score += 4
    if freya_output.get("alternatives"):
        score += 3
    if freya_output.get("wedge"):
        score += 4
    if freya_output.get("tamsom"):
        score += 4
    return min(score, 15)
