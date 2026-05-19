# evaluation/scorer.py

from config.settings import CRITERIA, SCORE_MAX


def calculate_total(model_scores: dict):
    total = 0
    for criterion in CRITERIA:
        total += model_scores.get(criterion, 0)
    return total


def calculate_percentage(total: int):
    max_possible = SCORE_MAX * len(CRITERIA)
    return round((total / max_possible) * 100, 1)


def determine_winner(groq_total: int, deepseek_total: int):
    if groq_total > deepseek_total:
        return "groq"
    elif deepseek_total > groq_total:
        return "deepseek"
    else:
        return "tie"


def get_criteria_breakdown(scores: dict):
    breakdown = {}
    for criterion in CRITERIA:
        breakdown[criterion] = {
            "groq":     scores["groq"].get(criterion, 0),
            "deepseek": scores["deepseek"].get(criterion, 0)
        }
    return breakdown


def process_scores(raw_scores: dict):
    if not raw_scores:
        print("❌ No scores!")
        return None

    print("📊 Processing scores...")

    groq_total     = calculate_total(raw_scores["groq"])
    deepseek_total = calculate_total(raw_scores["deepseek"])

    groq_pct     = calculate_percentage(groq_total)
    deepseek_pct = calculate_percentage(deepseek_total)

    winner    = determine_winner(groq_total, deepseek_total)
    breakdown = get_criteria_breakdown(raw_scores)

    result = {
        "groq": {
            "scores":      raw_scores["groq"],
            "total":       groq_total,
            "percentage":  groq_pct,
            "explanation": raw_scores["groq"].get("explanation", "")
        },
        "deepseek": {
            "scores":      raw_scores["deepseek"],
            "total":       deepseek_total,
            "percentage":  deepseek_pct,
            "explanation": raw_scores["deepseek"].get("explanation", "")
        },
        "breakdown":     breakdown,
        "winner":        winner,
        "winner_reason": raw_scores.get("winner_reason", "")
    }

    print(f"✅ Groq:     {groq_total}/20 ({groq_pct}%)")
    print(f"✅ DeepSeek: {deepseek_total}/20 ({deepseek_pct}%)")
    print(f"🏆 Winner:   {winner.upper()}")

    return result
