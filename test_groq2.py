import os
from dotenv import load_dotenv
load_dotenv()
from groq import Groq
api_key = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=api_key)
prompt = (
    f"Generate exactly 5 multiple-choice quiz questions about 'Machine Learning'. "
    f"Return ONLY a valid JSON object with a single key 'questions' containing an array of objects. "
    f"Each object MUST HAVE EXACTLY these keys: "
    f"'question' (the question text), 'options' (an array of exactly 4 strings starting with A, B, C, D), "
    f"'answer' (the exact string of the correct option from the options array), and 'explanation' (one sentence why)."
)
response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[{"role": "user", "content": prompt}],
    response_format={"type": "json_object"}
)
text = response.choices[0].message.content.strip()
print(text)
