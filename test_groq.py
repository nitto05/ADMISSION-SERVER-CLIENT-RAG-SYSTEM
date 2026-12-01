
from groq import Groq

from backend.config import GROQ_API_KEY, GROQ_MODEL


if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from .env")


client = Groq(api_key=GROQ_API_KEY)

print("Testing Groq API...")
print("Model:", GROQ_MODEL)

response = client.chat.completions.create(
    model=GROQ_MODEL,
    messages=[
        {
            "role": "user",
            "content": "Explain what RAG is in three simple sentences."
        }
    ],
    temperature=0.2,
    max_tokens=150
)

print("\nGROQ RESPONSE:")
print(response.choices[0].message.content)

print("\nGroq API test completed successfully!")
