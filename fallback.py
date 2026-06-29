from groq_handler import call_groq
from openai_handler import call_openai

def call_with_fallback(query: str, primary: str) -> dict:
    if primary == "groq":
        primary_fn = call_groq
        fallback_fn = call_openai
        fallback_name = "OpenAI"
    else:
        primary_fn = call_openai
        fallback_fn = call_groq
        fallback_name = "Groq"

    # Try primary
    try:
        result = primary_fn(query)
        result["fallback_used"] = False
        return result
    except Exception as e:
        print(f"Primary model failed: {e}. Trying {fallback_name}...")

    # Try fallback
    try:
        result = fallback_fn(query)
        result["fallback_used"] = True
        return result
    except Exception as e:
        return {
            "response": "Sorry, both models are unavailable right now. Please try again.",
            "model": "None",
            "tokens": 0,
            "fallback_used": True
        }