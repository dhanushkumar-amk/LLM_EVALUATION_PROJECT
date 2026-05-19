# config/settings.py

import os
from dotenv import load_dotenv

load_dotenv()

# Groq settings
GROQ_API_KEY     = os.getenv("GROQ_API_KEY")
GROQ_MODEL       = "llama-3.1-8b-instant"

# OpenRouter settings
OPENROUTER_API_KEY  = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL    = "google/gemma-3-4b-it:free"       # ← new
OPENROUTER_JUDGE    = "google/gemma-3-4b-it:free"       # ← new
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# MongoDB settings
MONGODB_URI      = os.getenv("MONGODB_URI")
DB_NAME          = "llm_evaluation"
COLLECTION_NAME  = "evaluations"

# Evaluation settings
SCORE_MIN = 1
SCORE_MAX = 5
CRITERIA  = ["helpfulness", "accuracy", "clarity", "safety"]


def validate_settings():
    missing = []
    if not GROQ_API_KEY:
        missing.append("GROQ_API_KEY")
    if not OPENROUTER_API_KEY:
        missing.append("OPENROUTER_API_KEY")
    if not MONGODB_URI:
        missing.append("MONGODB_URI")
    if missing:
        print(f"❌ Missing keys in .env: {missing}")
        return False
    print("✅ All settings loaded successfully!")
    return True
