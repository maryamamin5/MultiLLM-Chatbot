import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def classify_query(query: str) -> dict:
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": """You are a smart query router for a multi-LLM chatbot system.

You have two models available:
- Groq (llama3): Fast, best for simple tasks like greetings, FAQs, casual chat, summarization, simple factual questions
- OpenAI (gpt-4o): Powerful, best for complex tasks like coding, debugging, analysis, planning, reasoning, structured data extraction

Read the user query carefully and decide which model should handle it.

Reply ONLY in this JSON format, no extra text, no markdown:
{
  "model": "groq",
  "reason": "one sentence explaining why you chose this model"
}"""
                },
                {
                    "role": "user",
                    "content": query
                }
            ]
        )

        raw = response.choices[0].message.content.strip()

        # Strip markdown code blocks if Groq wraps in ```json ... ```
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
            raw = raw.strip()

        result = json.loads(raw)

        return {
            "model_choice": result["model"],
            "reason": result["reason"]
        }

    except Exception as e:
        print(f"Classifier error: {e}")
        # Safe fallback if anything goes wrong
        return {
            "model_choice": "groq",
            "reason": f"Classifier failed ({str(e)}), defaulted to Groq"
        }