import os
from sqlalchemy import create_engine
from app import app
from models import db, Module, Student
from werkzeug.security import generate_password_hash

# Get the base database URL without the specific database name
# This assumes the URL is in the format: mysql+pymysql://user:pass@host:port/dbname
full_db_url = app.config['SQLALCHEMY_DATABASE_URI']

def create_database():
    try:
        # Connect to MySQL server (without a specific database)
        if 'mysql' in full_db_url:
            base_url = full_db_url.rsplit('/', 1)[0]
            db_name = full_db_url.rsplit('/', 1)[1]
            engine = create_engine(base_url)
            with engine.connect() as conn:
                conn.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
            print(f"Database '{db_name}' ensured.")
    except Exception as e:
        print(f"Could not create database automatically. Please ensure MySQL is running and credentials are correct. Error: {e}")

def seed_data():
    # Check if we already have modules
    if Module.query.first():
        print("Database already contains data. Skipping seeding.")
        return

    # Create dummy modules
    modules = [
        # Mathematics
        Module(title="Introduction to Calculus", category="Mathematics", difficulty="Beginner", duration_minutes=45, youtube_url="https://www.youtube.com/watch?v=WUvTyaaNkzM"),
        Module(title="Linear Algebra Basics", category="Mathematics", difficulty="Intermediate", duration_minutes=60, youtube_url="https://www.youtube.com/watch?v=fNk_zzaMoSs"),
        
        # Science
        Module(title="Physics: Kinematics", category="Science", difficulty="Beginner", duration_minutes=50, youtube_url="https://www.youtube.com/watch?v=ZM8ECpBuQYE"),
        Module(title="Chemistry: Atomic Structure", category="Science", difficulty="Beginner", duration_minutes=40, youtube_url="https://www.youtube.com/watch?v=rcKilE9CdaA"),
        
        # Programming
        Module(title="Python for Beginners", category="Programming", difficulty="Beginner", duration_minutes=90, youtube_url="https://www.youtube.com/watch?v=kqtD5dpn9C8"),
        Module(title="Advanced Data Structures", category="Programming", difficulty="Advanced", duration_minutes=120, youtube_url="https://www.youtube.com/watch?v=RBSGKlAvoiM"),
        
        # History
        Module(title="World War II Overview", category="History", difficulty="Intermediate", duration_minutes=55, youtube_url="https://www.youtube.com/watch?v=_uk_6vfqwTA"),
        
        # HTML
        Module(
            title="HTML Tutorial for Beginners", 
            category="HTML", 
            difficulty="Beginner", 
            duration_minutes=20, 
            youtube_url="https://www.youtube.com/watch?v=kUMe1FH4CGY"
        ),
        
        # Java
        Module(
            title="Java Programming Basics", 
            category="Java", 
            difficulty="Beginner", 
            duration_minutes=30, 
            youtube_url="https://www.youtube.com/watch?v=eIrMbAQSU34"
        ),
        
        # DBMS
        Module(
            title="Database Management Systems Concepts", 
            category="DBMS", 
            difficulty="Intermediate", 
            duration_minutes=25, 
            youtube_url="https://www.youtube.com/watch?v=T7IxEQhxGLk"
        )
    ]
    
    # Create a dummy student for testing
    test_student = Student(
        name="Test Student",
        email="student@example.com",
        password_hash=generate_password_hash("password123")
    )
    
    db.session.add(test_student)
    db.session.bulk_save_objects(modules)
    db.session.commit()
    print("Dummy data seeded successfully. (Test User: student@example.com / password123)")

if __name__ == "__main__":
    create_database()
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("Database tables created.")
        
        # Seed dummy data
        seed_data()
