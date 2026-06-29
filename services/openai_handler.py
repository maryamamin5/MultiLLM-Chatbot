import os
from openai import OpenAI
from utils.prompts import OPENAI_SYSTEM_PROMPT
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def call_openai(query: str) -> dict:
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": OPENAI_SYSTEM_PROMPT},
            {"role": "user",   "content": query}
        ]
    )
    return {
        "response": response.choices[0].message.content,
        "model":    "OpenAI (gpt-4o)",
        "tokens":   response.usage.total_tokens
    }