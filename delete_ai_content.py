from app import app
from models import db, SavedQuiz, SavedFlashcard, SavedMindmap

with app.app_context():
    quizzes = SavedQuiz.query.all()
    q_count = len(quizzes)
    for q in quizzes:
        db.session.delete(q)
        
    flashcards = SavedFlashcard.query.all()
    f_count = len(flashcards)
    for f in flashcards:
        db.session.delete(f)
        
    mindmaps = SavedMindmap.query.all()
    m_count = len(mindmaps)
    for m in mindmaps:
        db.session.delete(m)
        
    db.session.commit()
    print(f"Successfully deleted {q_count} Quizzes, {f_count} Flashcards, and {m_count} Mindmaps.")
