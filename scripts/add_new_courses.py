from app import app
from models import db, Module

def seed_new_courses():
    new_modules = [
        # HTML
        Module(
            title="HTML Tutorial for Beginners", 
            category="HTML", 
            difficulty="Beginner", 
            duration_minutes=20, 
            youtube_url="https://www.youtube.com/watch?v=kUMe1FH4CGY" # HTML crash course type video
        ),
        # Java
        Module(
            title="Java Programming Basics", 
            category="Java", 
            difficulty="Beginner", 
            duration_minutes=30, 
            youtube_url="https://www.youtube.com/watch?v=eIrMbAQSU34" # Java programming basics
        ),
        # DBMS
        Module(
            title="Database Management Systems Concepts", 
            category="DBMS", 
            difficulty="Intermediate", 
            duration_minutes=25, 
            youtube_url="https://www.youtube.com/watch?v=T7IxEQhxGLk" # DBMS concepts
        )
    ]
    
    with app.app_context():
        # Only add if they don't already exist to prevent duplicates
        for mod in new_modules:
            existing = Module.query.filter_by(title=mod.title).first()
            if not existing:
                db.session.add(mod)
                print(f"Added course: {mod.title}")
            else:
                print(f"Course already exists: {mod.title}")
        
        db.session.commit()
        print("New courses seeded successfully.")

if __name__ == "__main__":
    seed_new_courses()
