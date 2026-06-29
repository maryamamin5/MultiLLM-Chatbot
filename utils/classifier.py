import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# If ANY of these appear in the query → always OpenAI, no matter what else is said
COMPLEX_KEYWORDS = [
    "code", "write a", "function", "debug", "error",
    "algorithm", "implement", "program", "script",
    "analyze", "analysis", "compare", "evaluate",
    "plan", "strategy", "architecture", "design",
    "extract", "json", "structured", "schema",
    "build", "develop", "create a", "fix",
    "explain in detail", "step by step", "how does", "why does"
]

def classify_query(query: str) -> dict:
    query_lower = query.lower()

    # Check complex keywords FIRST — overrides everything
    for keyword in COMPLEX_KEYWORDS:
        if keyword in query_lower:
            return {
                "model_choice": "openai",
                "reason": f"Detected complex keyword '{keyword}' — routed to OpenAI regardless of other content"
            }

    # No complex keyword found — ask LLM to decide
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": """You are a smart query router for a multi-LLM chatbot.

You have two models:
- Groq: for simple tasks — greetings, FAQs, casual chat, summarization
- OpenAI: for complex tasks — coding, analysis, planning, reasoning, JSON extraction

Reply ONLY in this JSON format, no extra text:
{"model": "groq", "reason": "one sentence why"}"""
                },
                {
                    "role": "user",
                    "content": query
                }
            ]
        )

        raw = response.choices[0].message.content.strip()

        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
            raw = raw.strip()

        result = json.loads(raw)
        return {
            "model_choice": result["model"],
            "reason":       result["reason"]
        }

    except Exception as e:
        print(f"Classifier error: {e}")
        return {
            "model_choice": "groq",
            "reason": f"Classifier failed, defaulted to Groq"
        }