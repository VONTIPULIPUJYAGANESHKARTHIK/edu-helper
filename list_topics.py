from app import app
from models import SavedQuiz

with app.app_context():
    quizzes = SavedQuiz.query.all()
    for q in quizzes:
        print(f"Quiz ID {q.id}: {q.topic}")
