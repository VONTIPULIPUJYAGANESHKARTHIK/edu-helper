import json
import requests
import time
import subprocess

# Start the flask app in the background
proc = subprocess.Popen([".venv/bin/python", "app.py"])
time.sleep(3)

try:
    res = requests.post("http://localhost:5001/api/ai/quiz", json={"topic": "Python programming"})
    print("STATUS:", res.status_code)
    print("RESPONSE:", res.text)
finally:
    proc.terminate()
