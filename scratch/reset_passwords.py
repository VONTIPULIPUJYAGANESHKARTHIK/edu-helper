import sys
import os

# Add parent directory to path to allow imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from models import db, Student, Faculty
from werkzeug.security import generate_password_hash

with app.app_context():
    hashed_pw = generate_password_hash("password123", method="pbkdf2:sha256")
    
    # Update students
    students = Student.query.all()
    for s in students:
        s.password_hash = hashed_pw
    
    # Update faculty
    faculty = Faculty.query.all()
    for f in faculty:
        f.password_hash = hashed_pw
        
    db.session.commit()
    print(f"Successfully reset passwords for {len(students)} students and {len(faculty)} faculty to 'password123'")
