import os
from groq import Groq

# Set up Groq client with your API key
groq_api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=groq_api_key)

def rewrite_with_tone(text: str, tone: str) -> str:
    prompt = f"Rewrite the following in a {tone} tone:\n{text}"

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",  # or another Groq-supported model
        messages=[
            {"role": "system", "content": "You are an assistant that rewrites text with a given tone."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=150
    )

    return response.choices[0].message.content.strip()

