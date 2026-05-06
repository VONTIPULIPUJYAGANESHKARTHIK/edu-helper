from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

# ─── Student ──────────────────────────────────────────────────────────────────
class Student(UserMixin, db.Model):
    __tablename__ = 'STUDENT'
    student_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    password_hash = db.Column(db.String(512), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    progress = db.relationship('Progress', backref='student', lazy='dynamic')
    submissions = db.relationship('Submission', backref='student', lazy='dynamic')

    def get_id(self):
        return f"s:{self.student_id}"

# ─── Faculty ─────────────────────────────────────────────────────────────────
class Faculty(UserMixin, db.Model):
    __tablename__ = 'FACULTY'
    faculty_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    password_hash = db.Column(db.String(512), nullable=False)
    specialization = db.Column(db.String(150))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    modules = db.relationship('Module', backref='faculty', lazy='dynamic')
    assignments = db.relationship('Assignment', backref='faculty', lazy='dynamic')
    meetings = db.relationship('Meeting', backref='faculty', lazy='dynamic')
    announcements = db.relationship('Announcement', backref='faculty', lazy='dynamic')

    def get_id(self):
        return f"f:{self.faculty_id}"

# ─── Module ──────────────────────────────────────────────────────────────────
class Module(db.Model):
    __tablename__ = 'MODULE'
    module_id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey('FACULTY.faculty_id', ondelete='SET NULL'), nullable=True)
    title = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    difficulty = db.Column(db.String(50))
    duration_minutes = db.Column(db.Integer)
    youtube_url = db.Column(db.String(500), nullable=False)
    transcript = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    progress = db.relationship('Progress', backref='module', lazy='dynamic')
    assignments = db.relationship('Assignment', backref='module', lazy='dynamic')
    meetings = db.relationship('Meeting', backref='module', lazy='dynamic')

# ─── Progress ────────────────────────────────────────────────────────────────
class Progress(db.Model):
    __tablename__ = 'PROGRESS'
    progress_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('STUDENT.student_id', ondelete='CASCADE'), nullable=False)
    module_id = db.Column(db.Integer, db.ForeignKey('MODULE.module_id', ondelete='CASCADE'), nullable=False)
    status = db.Column(db.String(50), default='started')
    started_on = db.Column(db.DateTime, default=datetime.utcnow)
    completed_on = db.Column(db.DateTime, nullable=True)

# ─── Assignment ──────────────────────────────────────────────────────────────
class Assignment(db.Model):
    __tablename__ = 'ASSIGNMENT'
    assignment_id = db.Column(db.Integer, primary_key=True)
    module_id = db.Column(db.Integer, db.ForeignKey('MODULE.module_id', ondelete='CASCADE'), nullable=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey('FACULTY.faculty_id', ondelete='SET NULL'), nullable=True)
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    due_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    submissions = db.relationship('Submission', backref='assignment', lazy='dynamic')

# ─── Submission ──────────────────────────────────────────────────────────────
class Submission(db.Model):
    __tablename__ = 'SUBMISSION'
    submission_id = db.Column(db.Integer, primary_key=True)
    assignment_id = db.Column(db.Integer, db.ForeignKey('ASSIGNMENT.assignment_id', ondelete='CASCADE'), nullable=True)
    student_id = db.Column(db.Integer, db.ForeignKey('STUDENT.student_id', ondelete='CASCADE'), nullable=True)
    file_url = db.Column(db.String(300))
    file_data = db.Column(db.LargeBinary(length=(2**32)-1), nullable=True) # LONGBLOB
    file_mime = db.Column(db.String(100), nullable=True)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    grade = db.Column(db.String(10), nullable=True)
    feedback = db.Column(db.Text, nullable=True)

# ─── Meeting ─────────────────────────────────────────────────────────────────
class Meeting(db.Model):
    __tablename__ = 'MEETING'
    meeting_id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey('FACULTY.faculty_id', ondelete='SET NULL'), nullable=True)
    module_id = db.Column(db.Integer, db.ForeignKey('MODULE.module_id', ondelete='CASCADE'), nullable=True)
    topic = db.Column(db.String(200))
    meeting_link = db.Column(db.String(300))
    schedule = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ─── Announcement ────────────────────────────────────────────────────────────
class Announcement(db.Model):
    __tablename__ = 'ANNOUNCEMENT'
    announcement_id = db.Column(db.Integer, primary_key=True)
    module_id = db.Column(db.Integer, db.ForeignKey('MODULE.module_id', ondelete='CASCADE'), nullable=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey('FACULTY.faculty_id', ondelete='SET NULL'), nullable=True)
    title = db.Column(db.String(200))
    message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ─── Saved AI Content ────────────────────────────────────────────────────────
class SavedQuiz(db.Model):
    __tablename__ = 'SAVED_QUIZ'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('STUDENT.student_id', ondelete='CASCADE'), nullable=False)
    module_id = db.Column(db.Integer, db.ForeignKey('MODULE.module_id', ondelete='CASCADE'), nullable=True)
    topic = db.Column(db.String(200), nullable=False)
    questions = db.Column(db.Text, nullable=False) # JSON text
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class SavedFlashcard(db.Model):
    __tablename__ = 'SAVED_FLASHCARD'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('STUDENT.student_id', ondelete='CASCADE'), nullable=False)
    module_id = db.Column(db.Integer, db.ForeignKey('MODULE.module_id', ondelete='CASCADE'), nullable=True)
    topic = db.Column(db.String(200), nullable=False)
    cards = db.Column(db.Text, nullable=False) # JSON text
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class SavedMindmap(db.Model):
    __tablename__ = 'SAVED_MINDMAP'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('STUDENT.student_id', ondelete='CASCADE'), nullable=False)
    module_id = db.Column(db.Integer, db.ForeignKey('MODULE.module_id', ondelete='CASCADE'), nullable=True)
    topic = db.Column(db.String(200), nullable=False)
    tree_data = db.Column(db.Text, nullable=False) # JSON text
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Notification(db.Model):
    __tablename__ = 'NOTIFICATION'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    user_role = db.Column(db.String(50), nullable=False, default='student')
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    link = db.Column(db.String(200), nullable=True)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class FacultyChatHistory(db.Model):
    __tablename__ = 'FACULTY_CHAT_HISTORY'
    id = db.Column(db.Integer, primary_key=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey('FACULTY.faculty_id', ondelete='CASCADE'), nullable=False)
    role = db.Column(db.String(50), nullable=False) # 'user' or 'assistant'
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)