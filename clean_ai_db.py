from app import app
from models import db, SavedQuiz, SavedFlashcard, SavedMindmap

with app.app_context():
    spam_string = "sex"
    
    # 1. Clean Saved Quizzes
    quizzes = SavedQuiz.query.filter(SavedQuiz.topic.ilike(f"%{spam_string}%") | SavedQuiz.questions.ilike(f"%{spam_string}%")).all()
    q_count = len(quizzes)
    for q in quizzes: db.session.delete(q)
    
    # 2. Clean Saved Flashcards
    flashcards = SavedFlashcard.query.filter(SavedFlashcard.topic.ilike(f"%{spam_string}%") | SavedFlashcard.cards.ilike(f"%{spam_string}%")).all()
    f_count = len(flashcards)
    for f in flashcards: db.session.delete(f)
    
    # 3. Clean Saved Mindmaps
    mindmaps = SavedMindmap.query.filter(SavedMindmap.topic.ilike(f"%{spam_string}%") | SavedMindmap.tree_data.ilike(f"%{spam_string}%")).all()
    m_count = len(mindmaps)
    for m in mindmaps: db.session.delete(m)

    db.session.commit()
    print(f"Cleaned {q_count} Quizzes, {f_count} Flashcards, and {m_count} Mindmaps.")
