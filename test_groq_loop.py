import os, json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

prompt = (
    f"Generate exactly 5 multiple-choice quiz questions about 'Photosynthesis'. "
    "Return ONLY a valid JSON object with a single key 'questions' containing an array of objects. "
    "Each object MUST have exactly these 4 keys: "
    "'question' (the question text), "
    "'options' (an array of exactly 4 strings, each starting with 'A. ', 'B. ', 'C. ', or 'D. '), "
    "'answer' (the exact string of the correct option as it appears in the options array), "
    "'explanation' (a one-sentence explanation of why it is correct)."
)

errors = 0
for i in range(5):
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        text = response.choices[0].message.content.strip()
        import re
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            text = json_match.group(0)
        
        parsed = json.loads(text)
        questions = parsed.get("questions", [])
        if len(questions) != 5:
            print(f"Run {i}: NOT 5 QUESTIONS! Got {len(questions)}")
        
        for idx, q in enumerate(questions):
            keys = list(q.keys())
            if 'options' not in keys:
                print(f"Run {i}, Q{idx}: NO OPTIONS KEY! Keys are: {keys}")
                errors += 1
            elif not isinstance(q['options'], list):
                print(f"Run {i}, Q{idx}: OPTIONS IS NOT LIST! Type: {type(q['options'])}")
                errors += 1
            if 'question' not in keys:
                print(f"Run {i}, Q{idx}: NO QUESTION KEY!")
    except Exception as e:
        print(f"Run {i} failed:", e)

if errors == 0:
    print("All 5 runs produced correct schema.")
