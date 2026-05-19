# utils/display.py

from tabulate import tabulate
from config.settings import CRITERIA

# ─────────────────────────────────
# PRINT HEADER
# ─────────────────────────────────

def print_header(text: str):
    """
    Prints a clean section header.
    """
    print("\n" + "="*50)
    print(f"  {text}")
    print("="*50)


# ─────────────────────────────────
# PRINT QUESTION
# ─────────────────────────────────

def print_question(question: str):
    """
    Prints the question clearly.
    """
    print_header("📝 QUESTION")
    print(f"\n  {question}\n")


# ─────────────────────────────────
# PRINT ANSWERS
# ─────────────────────────────────

def print_answers(groq_answer: str, deepseek_answer: str):
    """
    Prints both answers side by side.
    Truncates long answers to 300 chars.
    """
    print_header("💬 ANSWERS")

    print("\n🟠 GROQ:")
    print("-"*40)
    print(groq_answer[:300])
    if len(groq_answer) > 300:
        print("... (truncated)")

    print("\n🔵 OPENROUTER:")
    print("-"*40)
    print(deepseek_answer[:300])
    if len(deepseek_answer) > 300:
        print("... (truncated)")


# ─────────────────────────────────
# PRINT SCORES TABLE
# ─────────────────────────────────

def print_scores_table(processed: dict):
    """
    Prints scores as a clean table.
    Shows each criterion side by side.
    """
    print_header("📊 SCORES")

    # Build table rows
    rows = []

    for criterion in CRITERIA:
        groq_score     = processed["breakdown"][criterion]["groq"]
        deepseek_score = processed["breakdown"][criterion]["deepseek"]

        # Add emoji based on who won
        if groq_score > deepseek_score:
            winner_col = "🟠 Groq"
        elif deepseek_score > groq_score:
            winner_col = "🔵 OpenRouter"
        else:
            winner_col = "🤝 Tie"

        rows.append([
            criterion.capitalize(),
            f"{groq_score}/5",
            f"{deepseek_score}/5",
            winner_col
        ])

    # Add total row
    rows.append([
        "─────────",
        "─────",
        "─────",
        "─────────"
    ])
    rows.append([
        "TOTAL",
        f"{processed['groq']['total']}/20",
        f"{processed['deepseek']['total']}/20",
        ""
    ])
    rows.append([
        "PERCENTAGE",
        f"{processed['groq']['percentage']}%",
        f"{processed['deepseek']['percentage']}%",
        ""
    ])

    # Print table
    headers = ["Criteria", "🟠 Groq", "🔵 OpenRouter", "Winner"]
    print("\n" + tabulate(rows, headers=headers, tablefmt="grid"))


# ─────────────────────────────────
# PRINT WINNER
# ─────────────────────────────────

def print_winner(processed: dict):
    """
    Prints the winner clearly.
    """
    print_header("🏆 WINNER")

    winner = processed["winner"]
    reason = processed["winner_reason"]

    if winner == "groq":
        print("\n  🟠 GROQ WINS!")
    elif winner == "deepseek":
        print("\n  🔵 OPENROUTER WINS!")
    else:
        print("\n  🤝 IT IS A TIE!")

    print(f"\n  Reason: {reason}\n")


# ─────────────────────────────────
# PRINT EXPLANATIONS
# ─────────────────────────────────

def print_explanations(processed: dict):
    """
    Prints judge explanations for each model.
    """
    print_header("💡 JUDGE EXPLANATIONS")

    print(f"\n🟠 Groq:       {processed['groq']['explanation']}")
    print(f"\n🔵 OpenRouter: {processed['deepseek']['explanation']}\n")


# ─────────────────────────────────
# PRINT FULL RESULT
# ─────────────────────────────────

def print_full_result(result: dict):
    """
    Prints everything for one evaluation.
    Call this after run_evaluation().
    """
    print_question(result["question"])
    print_answers(result["groq_answer"], result["deepseek_answer"])
    print_scores_table(result["scores"])
    print_explanations(result["scores"])
    print_winner(result["scores"])


# ─────────────────────────────────
# PRINT BATCH SUMMARY
# ─────────────────────────────────

def print_batch_summary(summary: dict):
    """
    Prints summary of batch evaluation.
    """
    print_header("📈 BATCH SUMMARY")

    rows = [
        ["Total Questions",  summary["total_questions"]],
        ["Groq Wins",        f"🟠 {summary['groq_wins']}"],
        ["OpenRouter Wins",  f"🔵 {summary['deepseek_wins']}"],
        ["Ties",             f"🤝 {summary['ties']}"],
        ["Groq Avg Score",   f"{summary['groq_avg_score']}%"],
        ["OpenRouter Avg",   f"{summary['deepseek_avg_score']}%"],
        ["Overall Winner",   summary["overall_winner"].upper()]
    ]

    print("\n" + tabulate(rows, tablefmt="grid"))
