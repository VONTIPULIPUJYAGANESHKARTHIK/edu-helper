from app import app
from models import db, SavedQuiz
import json

with app.app_context():
    quizzes = SavedQuiz.query.all()
    invalid_count = 0
    for q in quizzes:
        try:
            json.loads(q.questions)
        except Exception as e:
            print(f"Invalid JSON in Quiz ID {q.id}: {str(e)}")
            invalid_count += 1
            db.session.delete(q)
    
    if invalid_count > 0:
        db.session.commit()
        print(f"Deleted {invalid_count} corrupted saved quizzes.")
    else:
        print("All saved quizzes have valid JSON.")
