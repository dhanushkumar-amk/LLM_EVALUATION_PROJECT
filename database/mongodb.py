# database/mongodb.py

from pymongo import MongoClient
from datetime import datetime
from config.settings import (
    MONGODB_URI,
    DB_NAME,
    COLLECTION_NAME
)

# ─────────────────────────────────
# CONNECT TO MONGODB
# ─────────────────────────────────

def get_connection():
    """
    Creates and returns MongoDB connection.
    Call this once at startup.
    """
    try:
        client = MongoClient(MONGODB_URI)
        client.admin.command('ping')
        print("✅ MongoDB connected!")
        return client
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        return None


# ─────────────────────────────────
# GET COLLECTION
# ─────────────────────────────────

def get_collection():
    """
    Returns the evaluations collection.
    """
    client = get_connection()
    if client:
        db         = client[DB_NAME]
        collection = db[COLLECTION_NAME]
        return collection
    return None


# ─────────────────────────────────
# SAVE RESULT
# ─────────────────────────────────

def save_evaluation(result: dict):
    """
    Saves one evaluation result to MongoDB.
    Adds timestamp automatically.
    """
    try:
        collection = get_collection()
        if collection is None:
            print("⚠️ Save skipped because MongoDB is unavailable.")
            return None

        # Add timestamp
        result["saved_at"] = datetime.now()

        inserted = collection.insert_one(result)
        print(f"✅ Saved! MongoDB ID: {inserted.inserted_id}")
        return str(inserted.inserted_id)

    except Exception as e:
        print(f"❌ Save failed: {e}")
        return None


# ─────────────────────────────────
# GET ALL RESULTS
# ─────────────────────────────────

def get_all_evaluations():
    """
    Fetches all past evaluations.
    Returns list of results.
    """
    try:
        collection = get_collection()
        if collection is None:
            return []
        results    = list(collection.find({}, {"_id": 0}))
        print(f"✅ Found {len(results)} evaluations")
        return results

    except Exception as e:
        print(f"❌ Fetch failed: {e}")
        return []


# ─────────────────────────────────
# GET LAST N RESULTS
# ─────────────────────────────────

def get_recent_evaluations(limit: int = 5):
    """
    Fetches most recent N evaluations.
    Default is last 5.
    """
    try:
        collection = get_collection()
        if collection is None:
            return []
        results    = list(
            collection.find({}, {"_id": 0})
            .sort("saved_at", -1)
            .limit(limit)
        )
        print(f"✅ Fetched last {len(results)} evaluations")
        return results

    except Exception as e:
        print(f"❌ Fetch failed: {e}")
        return []


# ─────────────────────────────────
# COUNT TOTAL EVALUATIONS
# ─────────────────────────────────

def count_evaluations():
    """
    Returns total number of evaluations saved.
    """
    try:
        collection = get_collection()
        if collection is None:
            return 0
        count      = collection.count_documents({})
        print(f"✅ Total evaluations: {count}")
        return count

    except Exception as e:
        print(f"❌ Count failed: {e}")
        return 0


# ─────────────────────────────────
# GET WINNER STATS
# ─────────────────────────────────

def get_winner_stats():
    """
    Returns how many times each model won.
    """
    try:
        collection = get_collection()
        if collection is None:
            return {
                "deepseek_wins": 0,
                "groq_wins": 0,
                "ties": 0,
                "total": 0
            }

        deepseek_wins = collection.count_documents({"winner": "deepseek"})
        groq_wins     = collection.count_documents({"winner": "groq"})
        ties          = collection.count_documents({"winner": "tie"})

        stats = {
            "deepseek_wins": deepseek_wins,
            "groq_wins":     groq_wins,
            "ties":          ties,
            "total":         deepseek_wins + groq_wins + ties
        }

        print(f"✅ OpenRouter wins: {deepseek_wins} | Groq wins: {groq_wins} | Ties: {ties}")
        return stats

    except Exception as e:
        print(f"❌ Stats failed: {e}")
        return {}
