# models/groq_model.py

from groq import Groq
from config.settings import GROQ_API_KEY, GROQ_MODEL


def get_groq_client():
    return Groq(api_key=GROQ_API_KEY)


def setup_groq():
    try:
        print("✅ Groq setup done!")
        return True
    except Exception as e:
        print(f"❌ Groq setup failed: {e}")
        return False


def ask_groq(question: str):
    """
    Llama3 on Groq answers the question.
    """
    try:
        client   = get_groq_client()
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": question}]
        )
        answer = response.choices[0].message.content.strip()
        print(f"✅ Groq answered! ({len(answer)} chars)")
        return answer
    except Exception as e:
        print(f"❌ Groq failed: {e}")
        return None


def ask_groq_with_system(system_prompt: str, user_prompt: str):
    try:
        client   = get_groq_client()
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt}
            ]
        )
        answer = response.choices[0].message.content.strip()
        print(f"✅ Groq (system) answered! ({len(answer)} chars)")
        return answer
    except Exception as e:
        print(f"❌ Groq system failed: {e}")
        return None
