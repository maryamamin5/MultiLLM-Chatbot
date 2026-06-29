import os
from groq import Groq
from utils.prompts import GROQ_SYSTEM_PROMPT
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def call_groq(query: str) -> dict:
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": GROQ_SYSTEM_PROMPT},
            {"role": "user",   "content": query}
        ]
    )
    return {
        "response": response.choices[0].message.content,
        "model":    "Groq (llama-3.1-8b)",
        "tokens":   response.usage.total_tokens
    }