# models/openrouter_model.py

import requests
from config.settings import (
    OPENROUTER_API_KEY,
    OPENROUTER_MODEL,
    OPENROUTER_JUDGE,
    OPENROUTER_BASE_URL
)

# Free models to try in order. Keep the configured defaults first.
ANSWER_MODELS = [
    OPENROUTER_MODEL,
    "deepseek/deepseek-v4-flash:free",
    "poolside/laguna-xs.2:free",
    "baidu/cobuddy:free",
]

JUDGE_MODELS = [
    OPENROUTER_JUDGE,
    "poolside/laguna-xs.2:free",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    "baidu/cobuddy:free",
]


def setup_openrouter():
    try:
        print("✅ OpenRouter setup done!")
        return True
    except Exception as e:
        print(f"❌ OpenRouter setup failed: {e}")
        return False


def call_openrouter(model: str, messages: list):
    """
    Core function to call OpenRouter API.
    """
    try:
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type":  "application/json",
            "HTTP-Referer":  "http://localhost",
            "X-Title":       "LLM Evaluation"
        }

        body = {
            "model":    model,
            "messages": messages
        }

        response = requests.post(
            f"{OPENROUTER_BASE_URL}/chat/completions",
            headers=headers,
            json=body,
            timeout=30
        )

        data = response.json()

        if "error" in data:
            print(f"❌ Error: {data['error']['message']}")
            return None

        if "choices" not in data or len(data["choices"]) == 0:
            print(f"❌ No choices returned")
            return None

        message = data["choices"][0]["message"]
        content = message.get("content")
        if not content:
            print("❌ Empty content returned")
            return None

        return content.strip()

    except Exception as e:
        print(f"❌ Call failed: {e}")
        return None


def ask_openrouter(question: str):
    """
    Tries multiple free models until one works.
    """
    for model in dict.fromkeys(ANSWER_MODELS):
        print(f"  Trying: {model}")
        answer = call_openrouter(
            model=model,
            messages=[{"role": "user", "content": question}]
        )
        if answer:
            print(f"✅ OpenRouter answered! ({len(answer)} chars)")
            return answer
        print(f"  ❌ Failed. Trying next...")

    print("❌ All OpenRouter models failed!")
    return None


def ask_openrouter_judge(system_prompt: str, user_prompt: str):
    """
    Tries multiple free models as judge.
    """
    for model in dict.fromkeys(JUDGE_MODELS):
        print(f"  Judge trying: {model}")
        answer = call_openrouter(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt}
            ]
        )
        if answer:
            print(f"✅ Judge answered! ({len(answer)} chars)")
            return answer
        print(f"  ❌ Failed. Trying next...")

    print("❌ All Judge models failed!")
    return None
