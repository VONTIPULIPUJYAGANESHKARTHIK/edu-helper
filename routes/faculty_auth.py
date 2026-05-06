from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, Faculty

faculty_auth_bp = Blueprint('faculty_auth', __name__)

@faculty_auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if isinstance(current_user._get_current_object(), Faculty):
            return redirect(url_for('faculty.dashboard'))
        # If logged in as student, don't auto-redirect to faculty dashboard
        pass

    if request.method == 'POST':
        email = request.form.get('email').strip().lower() if request.form.get('email') else ''
        password = request.form.get('password')
        faculty = Faculty.query.filter_by(email=email).first()

        if faculty and faculty.password_hash and check_password_hash(faculty.password_hash, password):
            login_user(faculty, remember=True)
            return redirect(url_for('faculty.dashboard'))
        flash('Invalid credentials', 'error')
    return render_template('faculty/login.html')

@faculty_auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email').strip().lower() if request.form.get('email') else ''
        phone = request.form.get('phone')
        password = request.form.get('password')
        specialization = request.form.get('specialization', 'General')

        if Faculty.query.filter_by(email=email).first():
            flash('Email already registered')
            return redirect(url_for('faculty_auth.register'))

        hashed_pw = generate_password_hash(password, method='pbkdf2:sha256')
        new_faculty = Faculty(name=name, email=email, phone=phone, password_hash=hashed_pw, specialization=specialization)
        db.session.add(new_faculty)
        db.session.commit()
        login_user(new_faculty, remember=True)
        return redirect(url_for('faculty.dashboard'))

    return render_template('faculty/register.html')

@faculty_auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))
