from app import app
from models import db, SavedFlashcard, SavedMindmap
import json

with app.app_context():
    fcs = SavedFlashcard.query.all()
    for q in fcs:
        try:
            json.loads(q.cards)
        except Exception as e:
            print(f"Invalid JSON in Flashcard ID {q.id}: {str(e)}")
            db.session.delete(q)
            
    mms = SavedMindmap.query.all()
    for q in mms:
        try:
            json.loads(q.tree_data)
        except Exception as e:
            print(f"Invalid JSON in Mindmap ID {q.id}: {str(e)}")
            db.session.delete(q)
            
    db.session.commit()
    print("Checked flashcards and mindmaps.")
