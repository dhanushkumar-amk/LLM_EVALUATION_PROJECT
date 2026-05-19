# run.py

import sys

from config.settings import validate_settings
from evaluation.evaluator import (
    setup_all,
    run_evaluation,
    run_batch_evaluation,
    get_batch_summary
)
from utils.display import (
    print_full_result,
    print_batch_summary,
    print_header
)
from database.mongodb import (
    get_recent_evaluations,
    get_winner_stats,
    count_evaluations
)


def configure_console():
    """
    Prefer UTF-8 output so the dashboard can print emoji safely on Windows.
    """
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


# ─────────────────────────────────
# SHOW MENU
# ─────────────────────────────────

def show_menu():
    """
    Shows main menu options.
    """
    print("\n" + "="*50)
    print("  🤖 LLM EVALUATION DASHBOARD")
    print("="*50)
    print("  1 → Evaluate single question")
    print("  2 → Evaluate multiple questions")
    print("  3 → View recent evaluations")
    print("  4 → View winner stats")
    print("  5 → Exit")
    print("="*50)
    choice = input("\n  Enter choice (1-5): ").strip()
    return choice


# ─────────────────────────────────
# OPTION 1 — SINGLE QUESTION
# ─────────────────────────────────

def single_evaluation():
    """
    Takes one question from user
    and runs full evaluation.
    """
    print_header("📝 SINGLE EVALUATION")

    question = input("\n  Enter your question: ").strip()

    if not question:
        print("❌ Question cannot be empty!")
        return

    # Run evaluation
    result = run_evaluation(question, save=True)

    if result:
        print_full_result(result)
    else:
        print("❌ Evaluation failed! Try again.")


# ─────────────────────────────────
# OPTION 2 — BATCH QUESTIONS
# ─────────────────────────────────

def batch_evaluation():
    """
    Takes multiple questions from user
    and runs batch evaluation.
    """
    print_header("📋 BATCH EVALUATION")

    print("\n  Enter questions one by one.")
    print("  Type 'done' when finished.\n")

    questions = []

    while True:
        question = input(f"  Question {len(questions)+1}: ").strip()

        if question.lower() == "done":
            break

        if question:
            questions.append(question)
        else:
            print("  ⚠️  Empty question skipped.")

    if not questions:
        print("❌ No questions entered!")
        return

    print(f"\n✅ {len(questions)} questions collected.")

    # Run batch
    results = run_batch_evaluation(questions, save=True)

    # Show each result
    for result in results:
        print_full_result(result)

    # Show summary
    summary = get_batch_summary(results)
    if summary:
        print_batch_summary(summary)


# ─────────────────────────────────
# OPTION 3 — RECENT EVALUATIONS
# ─────────────────────────────────

def view_recent():
    """
    Shows last 5 evaluations from MongoDB.
    """
    print_header("🕐 RECENT EVALUATIONS")

    results = get_recent_evaluations(limit=5)

    if not results:
        print("\n  No evaluations found yet!")
        print("  Run option 1 or 2 first.\n")
        return

    for i, result in enumerate(results, 1):
        print(f"\n  [{i}] Question: {result['question']}")
        print(f"      Winner:   {result['winner'].upper()}")
        print(f"      Groq:     {result['scores']['groq']['percentage']}%")
        print(f"      OpenRouter: {result['scores']['deepseek']['percentage']}%")
        print(f"      Time:     {result['timestamp']}")


# ─────────────────────────────────
# OPTION 4 — WINNER STATS
# ─────────────────────────────────

def view_stats():
    """
    Shows overall winner statistics.
    """
    print_header("📈 WINNER STATISTICS")

    total = count_evaluations()
    stats = get_winner_stats()

    if total == 0:
        print("\n  No evaluations yet!")
        print("  Run option 1 or 2 first.\n")
        return

    print(f"\n  Total Evaluations : {total}")
    print(f"  🟠 Groq Wins      : {stats['groq_wins']}")
    print(f"  🔵 OpenRouter Wins: {stats['deepseek_wins']}")
    print(f"  🤝 Ties           : {stats['ties']}")

    # Overall winner
    if stats["groq_wins"] > stats["deepseek_wins"]:
        print("\n  🏆 Overall Leader: GROQ")
    elif stats["deepseek_wins"] > stats["groq_wins"]:
        print("\n  🏆 Overall Leader: OPENROUTER")
    else:
        print("\n  🏆 Overall Leader: TIE")


# ─────────────────────────────────
# MAIN
# ─────────────────────────────────

def main():
    """
    Main function.
    Validates settings →
    Sets up models →
    Shows menu loop.
    """

    configure_console()
    print("\n🚀 Starting LLM Evaluation Dashboard...")

    # Step 1 validate all keys
    if not validate_settings():
        print("❌ Fix your .env file first!")
        return

    # Step 2 setup all models
    setup_all()

    # Step 3 menu loop
    while True:
        choice = show_menu()

        if choice == "1":
            single_evaluation()

        elif choice == "2":
            batch_evaluation()

        elif choice == "3":
            view_recent()

        elif choice == "4":
            view_stats()

        elif choice == "5":
            print("\n👋 Goodbye!\n")
            break

        else:
            print("❌ Invalid choice! Enter 1-5.")


# ─────────────────────────────────
# RUN
# ─────────────────────────────────

if __name__ == "__main__":
    main()
