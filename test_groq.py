import os
from dotenv import load_dotenv
load_dotenv()
from groq import Groq
api_key = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=api_key)
prompt = (
    f"Generate exactly 5 multiple-choice quiz questions about 'Machine Learning'. "
    f"Return ONLY a valid JSON object with a single key 'questions' containing an array of objects. "
    f"Each object: {{\"question\":\"...\",\"options\":[\"A. ...\",\"B. ...\",\"C. ...\",\"D. ...\"],"
    f"\"answer\":\"exact string of the correct option from the options array\",\"explanation\":\"one sentence why\"}}"
)
response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[{"role": "user", "content": prompt}],
    response_format={"type": "json_object"}
)
text = response.choices[0].message.content.strip()
print("RAW:")
print(text)

if text.startswith("```json"):
    text = text[7:]
elif text.startswith("```"):
    text = text[3:]
if text.endswith("```"):
    text = text[:-3]
print("CLEANED:")
print(text.strip())

import json
try:
    parsed = json.loads(text.strip())
    print("PARSED:", parsed)
except Exception as e:
    print("ERROR:", e)

