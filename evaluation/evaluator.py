# evaluation/evaluator.py

from datetime import datetime
from models.groq_model import ask_groq, setup_groq
from models.openrouter_model import ask_openrouter, setup_openrouter
from evaluation.judge import judge_answers
from evaluation.scorer import process_scores
from database.mongodb import save_evaluation


def setup_all():
    print("\n🚀 Setting up all models...")
    setup_groq()
    setup_openrouter()
    print("✅ All models ready!\n")


def run_evaluation(question: str, save: bool = True):
    print("\n" + "="*50)
    print(f"📝 QUESTION: {question}")
    print("="*50)

    # Step 1 Groq answers
    print("\n📡 Step 1: Getting Groq answer...")
    groq_answer = ask_groq(question)
    if not groq_answer:
        print("❌ Groq failed!")
        return None

    # Step 2 DeepSeek answers
    print("\n📡 Step 2: Getting DeepSeek answer...")
    deepseek_answer = ask_openrouter(question)
    if not deepseek_answer:
        print("❌ DeepSeek failed!")
        return None

    # Step 3 Judge both
    print("\n⚖️  Step 3: Judging both answers...")
    raw_scores = judge_answers(question, groq_answer, deepseek_answer)
    if not raw_scores:
        print("❌ Judging failed!")
        return None

    # Step 4 Process scores
    print("\n📊 Step 4: Processing scores...")
    processed = process_scores(raw_scores)
    if not processed:
        print("❌ Processing failed!")
        return None

    # Step 5 Build result
    final_result = {
        "question":         question,
        "groq_answer":      groq_answer,
        "deepseek_answer":  deepseek_answer,
        "scores":           processed,
        "winner":           processed["winner"],
        "winner_reason":    processed["winner_reason"],
        "timestamp":        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # Step 6 Save
    if save:
        print("\n💾 Step 6: Saving to MongoDB...")
        save_evaluation(final_result)

    print("\n" + "="*50)
    print(f"🏆 WINNER: {processed['winner'].upper()}")
    print("="*50 + "\n")

    return final_result


def run_batch_evaluation(questions: list, save: bool = True):
    print(f"\n🔄 Batch: {len(questions)} questions...")
    results = []
    for i, question in enumerate(questions, 1):
        print(f"\n📌 Question {i}/{len(questions)}")
        result = run_evaluation(question, save=save)
        if result:
            results.append(result)
    print(f"\n✅ Done! {len(results)}/{len(questions)} succeeded")
    return results


def get_batch_summary(results: list):
    if not results:
        return None

    groq_wins     = sum(1 for r in results if r["winner"] == "groq")
    deepseek_wins = sum(1 for r in results if r["winner"] == "deepseek")
    ties          = sum(1 for r in results if r["winner"] == "tie")

    groq_avg     = sum(r["scores"]["groq"]["percentage"] for r in results) / len(results)
    deepseek_avg = sum(r["scores"]["deepseek"]["percentage"] for r in results) / len(results)

    summary = {
        "total_questions":    len(results),
        "groq_wins":          groq_wins,
        "deepseek_wins":      deepseek_wins,
        "ties":               ties,
        "groq_avg_score":     round(groq_avg, 1),
        "deepseek_avg_score": round(deepseek_avg, 1),
        "overall_winner":     "groq" if groq_wins > deepseek_wins else "deepseek" if deepseek_wins > groq_wins else "tie"
    }

    print("\n📊 BATCH SUMMARY")
    print("="*40)
    print(f"Total     : {summary['total_questions']}")
    print(f"Groq Wins : {groq_wins}")
    print(f"DeepSeek  : {deepseek_wins}")
    print(f"Ties      : {ties}")
    print(f"Winner    : {summary['overall_winner'].upper()}")
    print("="*40)

    return summary
