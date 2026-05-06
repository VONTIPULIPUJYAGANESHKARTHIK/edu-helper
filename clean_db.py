from app import app
from models import db, Student, Faculty, Module, Assignment, Submission, Meeting, Announcement, SavedQuiz, SavedFlashcard, SavedMindmap, Notification

with app.app_context():
    spam_string = "sex sex sex"
    
    # 1. Clean Students
    students = Student.query.filter(Student.name.ilike(f"%{spam_string}%") | Student.email.ilike(f"%{spam_string}%")).all()
    for s in students: db.session.delete(s)
    
    # 2. Clean Faculty
    faculty = Faculty.query.filter(Faculty.name.ilike(f"%{spam_string}%") | Faculty.email.ilike(f"%{spam_string}%")).all()
    for f in faculty: db.session.delete(f)
    
    # 3. Clean Modules
    modules = Module.query.filter(Module.title.ilike(f"%{spam_string}%") | Module.category.ilike(f"%{spam_string}%")).all()
    for m in modules: db.session.delete(m)
    
    # 4. Clean Assignments
    assignments = Assignment.query.filter(Assignment.title.ilike(f"%{spam_string}%") | Assignment.description.ilike(f"%{spam_string}%")).all()
    for a in assignments: db.session.delete(a)
    
    # 5. Specific Assignment "HTML basics"
    html_basics = Assignment.query.filter(Assignment.title.ilike("%HTML basics%")).all()
    for a in html_basics: db.session.delete(a)

    # 6. Clean Meetings
    meetings = Meeting.query.filter(Meeting.topic.ilike(f"%{spam_string}%")).all()
    for m in meetings: db.session.delete(m)

    # 7. Clean Announcements
    announcements = Announcement.query.filter(Announcement.title.ilike(f"%{spam_string}%") | Announcement.message.ilike(f"%{spam_string}%")).all()
    for a in announcements: db.session.delete(a)

    db.session.commit()
    print("Database cleaned.")
