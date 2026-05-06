import requests

try:
    res = requests.post('http://127.0.0.1:5001/api/ai/quiz', json={"topic": "Machine Learning"})
    print("Quiz Response:")
    print(res.status_code)
    print(res.text)
except Exception as e:
    print(e)
