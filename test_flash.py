import os
from dotenv import load_dotenv
load_dotenv()
from groq import Groq
api_key = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=api_key)
prompt = (
    f"Generate exactly 8 flashcards for studying 'Machine Learning'. "
    f"Return ONLY a valid JSON object with a single key 'cards' containing an array of objects. "
    f"Each object: {{\"front\":\"short term or question\",\"back\":\"clear 1-3 sentence explanation\"}}"
)
response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[{"role": "user", "content": prompt}],
    response_format={"type": "json_object"}
)
text = response.choices[0].message.content.strip()
print(text)
