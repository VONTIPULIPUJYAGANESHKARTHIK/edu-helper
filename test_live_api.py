import requests
import json
import time

url = "https://akshara-academy-495018.el.r.appspot.com/api/ai/quiz"
headers = {"Content-Type": "application/json"}
payload = {"topic": "Machine Learning"}

success = 0
fails = 0
for i in range(5):
    try:
        t0 = time.time()
        res = requests.post(url, json=payload, headers=headers, timeout=30)
        dur = time.time() - t0
        if res.status_code == 200:
            data = res.json()
            if "questions" in data and len(data["questions"]) > 0:
                print(f"[{i+1}/5] Success in {dur:.2f}s")
                success += 1
            else:
                print(f"[{i+1}/5] Success code but bad format: {res.text}")
                fails += 1
        else:
            print(f"[{i+1}/5] Failed code {res.status_code}: {res.text}")
            fails += 1
    except Exception as e:
        print(f"[{i+1}/5] Exception: {str(e)}")
        fails += 1
        
print(f"Results: {success} successes, {fails} failures.")
