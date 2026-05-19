# models/gemini_model.py

import time
from google import genai
from google.genai import types
from config.settings import GEMINI_API_KEY, GEMINI_MODEL


def setup_gemini():
    try:
        print("✅ Gemini setup done!")
        return True
    except Exception as e:
        print(f"❌ Gemini setup failed: {e}")
        return False


def get_gemini_client():
    client = genai.Client(api_key=GEMINI_API_KEY)
    return client


def ask_gemini(question: str, retries: int = 3):
    """
    Asks Gemini with retry on rate limit.
    Waits 60 seconds before retrying.
    """
    for attempt in range(retries):
        try:
            client   = get_gemini_client()
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=question
            )
            answer = response.text.strip()
            print(f"✅ Gemini answered! ({len(answer)} chars)")
            return answer

        except Exception as e:
            error = str(e)

            # Rate limit hit
            if "429" in error or "RESOURCE_EXHAUSTED" in error:
                wait = 60
                print(f"⚠️  Gemini rate limit hit!")
                print(f"⏳ Waiting {wait} seconds... (attempt {attempt+1}/{retries})")
                time.sleep(wait)

            else:
                print(f"❌ Gemini answer failed: {e}")
                return None

    print("❌ Gemini failed after all retries!")
    return None


def ask_gemini_with_system(system_prompt: str, user_prompt: str, retries: int = 3):
    """
    Asks Gemini with system prompt and retry.
    """
    for attempt in range(retries):
        try:
            client   = get_gemini_client()
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt
                )
            )
            answer = response.text.strip()
            print(f"✅ Gemini (system) answered! ({len(answer)} chars)")
            return answer

        except Exception as e:
            error = str(e)

            if "429" in error or "RESOURCE_EXHAUSTED" in error:
                wait = 60
                print(f"⚠️  Gemini rate limit hit!")
                print(f"⏳ Waiting {wait} seconds... (attempt {attempt+1}/{retries})")
                time.sleep(wait)

            else:
                print(f"❌ Gemini system answer failed: {e}")
                return None

    print("❌ Gemini failed after all retries!")
    return None
