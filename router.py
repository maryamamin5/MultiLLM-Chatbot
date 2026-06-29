from utils.classifier import classify_query
from services.fallback import call_with_fallback

def route_query(query: str) -> dict:
    classification = classify_query(query)
    model_choice = classification["model_choice"]
    reason       = classification["reason"]

    result = call_with_fallback(query, model_choice)
    result["model_choice"] = model_choice
    result["reason"]       = reason

    return result