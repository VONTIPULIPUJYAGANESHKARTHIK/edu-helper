import requests
import json
from app import app
from models import db, Student

# 1. Create a dummy student to test with
with app.app_context():
    s = Student.query.filter_by(email='test_ai@example.com').first()
    if not s:
        s = Student(name='Test AI', email='test_ai@example.com', password_hash='hash')
        db.session.add(s)
        db.session.commit()
    s_id = s.student_id

# 2. Use requests to login as this student (if needed, but wait, login requires password check)
# Actually, I can just use app.test_client() in Flask to simulate a logged-in user!
with app.test_client() as client:
    with client.session_transaction() as sess:
        sess['_user_id'] = f"s:{s_id}"
        sess['_fresh'] = True

    # Test Quiz endpoint
    res = client.post('/api/ai/quiz', json={"topic": "Testing AI Database Save", "module_id": None})
    print("Quiz Status:", res.status_code)
    try:
        print("Quiz JSON:", res.get_json() if res.status_code == 200 else res.text)
    except:
        print("Quiz Output:", res.text)
        
    # Check if saved to DB
    with app.app_context():
        from models import SavedQuiz
        q = SavedQuiz.query.filter_by(student_id=s_id).first()
        if q:
            print(f"Success! SavedQuiz in DB: {q.topic}")
        else:
            print("Failed! SavedQuiz NOT in DB")
