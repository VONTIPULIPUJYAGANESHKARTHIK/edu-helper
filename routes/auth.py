from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, Student

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if isinstance(current_user._get_current_object(), Student):
            return redirect(url_for('dashboard.student_dashboard'))
        pass
        
    if request.method == 'POST':
        email = request.form.get('email').strip().lower() if request.form.get('email') else ''
        password = request.form.get('password')
        student = Student.query.filter_by(email=email).first()
        
        if student and student.password_hash and check_password_hash(student.password_hash, password):
            login_user(student, remember=True)
            return redirect(url_for('dashboard.student_dashboard'))
        flash('Invalid credentials', 'error')
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email').strip().lower() if request.form.get('email') else ''
        phone = request.form.get('phone')
        password = request.form.get('password')
        
        if Student.query.filter_by(email=email).first():
            flash('Email already exists')
            return redirect(url_for('auth.register'))
            
        hashed_pw = generate_password_hash(password, method='pbkdf2:sha256')
        new_student = Student(name=name, email=email, phone=phone, password_hash=hashed_pw)
        
        db.session.add(new_student)
        db.session.commit()
        login_user(new_student, remember=True)
        return redirect(url_for('courses.catalog'))
        
    return render_template('auth/register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))