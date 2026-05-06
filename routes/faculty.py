import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db, Faculty, Module, Student, Progress, Assignment, Submission, Meeting, Announcement, Notification, FacultyChatHistory
from datetime import datetime
from functools import wraps
from services.notifications import NotificationService

faculty_bp = Blueprint('faculty', __name__)

def faculty_required(f):
    """Decorator to ensure user is a logged-in Faculty member."""
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not isinstance(current_user._get_current_object(), Faculty):
            flash('Faculty access only.')
            return redirect(url_for('faculty_auth.login'))
        return f(*args, **kwargs)
    return decorated


# ─── Dashboard ────────────────────────────────────────────────────────────────
@faculty_bp.route('/dashboard')
@faculty_required
def dashboard():
    my_modules = Module.query.filter_by(faculty_id=current_user.faculty_id).all()
    module_ids = [m.module_id for m in my_modules]
    total_students = Student.query.count()
    pending_subs = Submission.query.join(Assignment).filter(
        Assignment.faculty_id == current_user.faculty_id,
        Submission.grade == None
    ).count()
    upcoming_meetings = Meeting.query.filter(
        Meeting.faculty_id == current_user.faculty_id,
        Meeting.schedule >= datetime.utcnow()
    ).order_by(Meeting.schedule).limit(5).all()
    recent_announcements = Announcement.query.filter_by(
        faculty_id=current_user.faculty_id
    ).order_by(Announcement.created_at.desc()).limit(3).all()

    return render_template('faculty/dashboard.html',
        modules=my_modules,
        total_students=total_students,
        pending_subs=pending_subs,
        upcoming_meetings=upcoming_meetings,
        recent_announcements=recent_announcements
    )


# ─── Courses (Modules) ───────────────────────────────────────────────────────
@faculty_bp.route('/courses')
@faculty_required
def courses():
    my_modules = Module.query.filter_by(faculty_id=current_user.faculty_id).all()
    return render_template('faculty/courses.html', modules=my_modules)

@faculty_bp.route('/courses/create', methods=['GET', 'POST'])
@faculty_required
def create_course():
    if request.method == 'POST':
        module = Module(
            title=request.form['title'],
            category=request.form['category'],
            difficulty=request.form.get('difficulty', 'Beginner'),
            duration_minutes=int(request.form.get('duration', 30)),
            youtube_url=request.form.get('youtube_url', ''),
            faculty_id=current_user.faculty_id
        )
        db.session.add(module)
        db.session.commit()
        flash('Module created successfully!')
        return redirect(url_for('faculty.courses'))
    return render_template('faculty/course_form.html', module=None)

@faculty_bp.route('/courses/<int:module_id>/edit', methods=['GET', 'POST'])
@faculty_required
def edit_course(module_id):
    module = Module.query.get_or_404(module_id)
    if module.faculty_id != current_user.faculty_id:
        flash('You can only edit your own modules.')
        return redirect(url_for('faculty.courses'))
    if request.method == 'POST':
        module.title = request.form['title']
        module.category = request.form['category']
        module.difficulty = request.form.get('difficulty', 'Beginner')
        module.duration_minutes = int(request.form.get('duration', 30))
        module.youtube_url = request.form.get('youtube_url', module.youtube_url)
        db.session.commit()
        flash('Module updated!')
        return redirect(url_for('faculty.courses'))
    return render_template('faculty/course_form.html', module=module)

@faculty_bp.route('/courses/<int:module_id>/delete', methods=['POST'])
@faculty_required
def delete_course(module_id):
    module = Module.query.get_or_404(module_id)
    if module.faculty_id != current_user.faculty_id:
        flash('You can only delete your own modules.')
        return redirect(url_for('faculty.courses'))
    db.session.delete(module)
    db.session.commit()
    flash('Module deleted.')
    return redirect(url_for('faculty.courses'))


# ─── Assignments ──────────────────────────────────────────────────────────────
@faculty_bp.route('/assignments')
@faculty_required
def assignments():
    my_assignments = Assignment.query.filter_by(faculty_id=current_user.faculty_id).order_by(Assignment.due_date.desc()).all()
    return render_template('faculty/assignments.html', assignments=my_assignments, now=datetime.utcnow())

@faculty_bp.route('/assignments/create', methods=['GET', 'POST'])
@faculty_required
def create_assignment():
    if request.method == 'POST':
        assignment = Assignment(
            title=request.form['title'],
            description=request.form.get('description', ''),
            due_date=datetime.strptime(request.form['deadline'], '%Y-%m-%dT%H:%M').date(),
            module_id=int(request.form['module_id']),
            faculty_id=current_user.faculty_id
        )
        db.session.add(assignment)
        db.session.commit()
        
        # Notify all students via Email and SMS
        all_students = Student.query.all()
        NotificationService.notify_new_assignment(
            students=all_students,
            assignment_title=assignment.title,
            due_date=assignment.due_date,
            faculty_name=current_user.name
        )
        
        flash('Assignment created and students notified!')
        return redirect(url_for('faculty.assignments'))
    my_modules = Module.query.filter_by(faculty_id=current_user.faculty_id).all()
    return render_template('faculty/assignment_form.html', assignment=None, modules=my_modules)

@faculty_bp.route('/assignments/<int:assignment_id>/submissions')
@faculty_required
def view_submissions(assignment_id):
    assignment = Assignment.query.get_or_404(assignment_id)
    if assignment.faculty_id != current_user.faculty_id:
        flash('Access denied.')
        return redirect(url_for('faculty.assignments'))
    subs = Submission.query.filter_by(assignment_id=assignment_id).all()
    return render_template('faculty/submissions.html', assignment=assignment, submissions=subs)

@faculty_bp.route('/assignments/<int:assignment_id>/grade', methods=['POST'])
@faculty_required
def grade_submission(assignment_id):
    sub_id = int(request.form['submission_id'])
    sub = Submission.query.get_or_404(sub_id)
    if sub.assignment.faculty_id != current_user.faculty_id:
        flash('Access denied.')
        return redirect(url_for('faculty.assignments'))
    sub.grade = request.form.get('marks', '')
    sub.feedback = request.form.get('feedback', '')
    db.session.commit()
    flash('Submission graded!')
    return redirect(url_for('faculty.view_submissions', assignment_id=assignment_id))


# ─── Meetings ────────────────────────────────────────────────────────────────
@faculty_bp.route('/meetings')
@faculty_required
def meetings():
    my_meetings = Meeting.query.filter_by(faculty_id=current_user.faculty_id).order_by(Meeting.schedule.desc()).all()
    my_modules = Module.query.filter_by(faculty_id=current_user.faculty_id).all()
    return render_template('faculty/meetings.html', meetings=my_meetings, modules=my_modules)

@faculty_bp.route('/meetings/create', methods=['POST'])
@faculty_required
def create_meeting():
    meeting = Meeting(
        topic=request.form['title'],
        meeting_link=request.form['meet_link'],
        schedule=datetime.strptime(request.form['scheduled_at'], '%Y-%m-%dT%H:%M'),
        module_id=int(request.form['module_id']) if request.form.get('module_id') else None,
        faculty_id=current_user.faculty_id
    )
    db.session.add(meeting)
    db.session.commit()
    
    # Notify students via WhatsApp/Email and In-App
    all_students = Student.query.all()
    for student in all_students:
        notif = Notification(
            user_id=student.student_id,
            user_role='student',
            title='New Live Class Scheduled',
            message=f'A new live class "{meeting.topic}" has been scheduled for {meeting.schedule.strftime("%b %d, %Y at %I:%M %p")}.',
            link=meeting.meeting_link
        )
        db.session.add(notif)
    db.session.commit()

    NotificationService.notify_new_meeting(
        students=all_students,
        meeting_topic=meeting.topic,
        meeting_time=meeting.schedule,
        faculty_name=current_user.name
    )
    
    flash('Meeting scheduled and students notified!')
    return redirect(url_for('faculty.meetings'))

@faculty_bp.route('/meetings/<int:meeting_id>/delete', methods=['POST'])
@faculty_required
def delete_meeting(meeting_id):
    meeting = Meeting.query.get_or_404(meeting_id)
    if meeting.faculty_id != current_user.faculty_id:
        flash('Access denied.')
        return redirect(url_for('faculty.meetings'))
    db.session.delete(meeting)
    db.session.commit()
    flash('Meeting deleted.')
    return redirect(url_for('faculty.meetings'))


# ─── Students & Analytics ───────────────────────────────────────────────────
@faculty_bp.route('/students')
@faculty_required
def students():
    all_students = Student.query.all()
    
    # 1. Total Metrics
    total_students = len(all_students)
    total_submissions = Submission.query.join(Assignment).filter(Assignment.faculty_id == current_user.faculty_id).count()
    total_modules = Module.query.filter_by(faculty_id=current_user.faculty_id).count()
    
    # 2. Grade Distribution
    grade_counts = {'A': 0, 'B': 0, 'C': 0, 'F': 0, 'Pending': 0}
    submissions = Submission.query.join(Assignment).filter(Assignment.faculty_id == current_user.faculty_id).all()
    for sub in submissions:
        if not sub.grade:
            grade_counts['Pending'] += 1
        else:
            g = sub.grade.upper().strip()
            if g.startswith('A') or (g.isdigit() and int(g) >= 90):
                grade_counts['A'] += 1
            elif g.startswith('B') or (g.isdigit() and int(g) >= 80):
                grade_counts['B'] += 1
            elif g.startswith('C') or (g.isdigit() and int(g) >= 70):
                grade_counts['C'] += 1
            else:
                grade_counts['F'] += 1

    # 3. Module Completion Rates
    # Find modules owned by faculty and count completions
    module_names = []
    module_completion_counts = []
    my_modules = Module.query.filter_by(faculty_id=current_user.faculty_id).all()
    for m in my_modules:
        module_names.append(m.title[:15] + '...' if len(m.title) > 15 else m.title)
        completions = Progress.query.filter_by(module_id=m.module_id, status='completed').count()
        module_completion_counts.append(completions)

    # 4. Student Data Table
    student_data = []
    for s in all_students:
        completed = Progress.query.filter_by(student_id=s.student_id, status='completed').count()
        in_progress = Progress.query.filter_by(student_id=s.student_id, status='started').count()
        subs_made = Submission.query.filter_by(student_id=s.student_id).count()
        student_data.append({
            'student': s,
            'completed': completed,
            'in_progress': in_progress,
            'submissions': subs_made
        })
        
    analytics = {
        'total_students': total_students,
        'total_submissions': total_submissions,
        'total_modules': total_modules,
        'grade_labels': list(grade_counts.keys()),
        'grade_data': list(grade_counts.values()),
        'module_names': module_names,
        'module_completions': module_completion_counts
    }
    
    return render_template('faculty/students.html', student_data=student_data, analytics=analytics)


# ─── Announcements ───────────────────────────────────────────────────────────
@faculty_bp.route('/announcements', methods=['GET', 'POST'])
@faculty_required
def announcements():
    if request.method == 'POST':
        ann = Announcement(
            title=request.form['title'],
            message=request.form['content'],
            module_id=int(request.form.get('module_id')) if request.form.get('module_id') else None,
            faculty_id=current_user.faculty_id
        )
        db.session.add(ann)
        db.session.commit()
        
        # Notify students via WhatsApp/Email and In-App
        all_students = Student.query.all()
        for student in all_students:
            notif = Notification(
                user_id=student.student_id,
                user_role='student',
                title='New Announcement',
                message=f'{current_user.name} posted: "{ann.title}"',
                link='#'
            )
            db.session.add(notif)
        db.session.commit()

        NotificationService.notify_new_announcement(
            students=all_students,
            announcement_title=ann.title,
            faculty_name=current_user.name
        )
        
        flash('Announcement posted and students notified!')
        return redirect(url_for('faculty.announcements'))
    all_ann = Announcement.query.filter_by(faculty_id=current_user.faculty_id).order_by(Announcement.created_at.desc()).all()
    return render_template('faculty/announcements.html', announcements=all_ann)

# ─── Profile ─────────────────────────────────────────────────────────────────
@faculty_bp.route('/profile', methods=['GET', 'POST'])
@faculty_required
def profile():
    if request.method == 'POST':
        current_user.name = request.form.get('name')
        current_user.email = request.form.get('email')
        current_user.phone = request.form.get('phone')
        current_user.specialization = request.form.get('specialization')
        db.session.commit()
        flash('Profile updated successfully!')
        return redirect(url_for('faculty.profile'))
    return render_template('faculty/profile.html')

# ─── AI Assistant ────────────────────────────────────────────────────────────
@faculty_bp.route('/assistant', methods=['GET', 'POST'])
@faculty_required
def assistant():
    from routes.ai_services import client, MODEL, friendly_error
    
    if request.method == 'POST':
        user_message = request.form.get('message', '')
        file_text = ""
        
        # Handle file upload (txt or simple text based extraction)
        uploaded_file = request.files.get('attachment')
        if uploaded_file and uploaded_file.filename != '':
            try:
                # Read as utf-8 text (works for txt, csv, etc.)
                file_text = uploaded_file.read().decode('utf-8')
                user_message += f"\n\n[Attached File Content:]\n{file_text}"
            except Exception as e:
                return jsonify({'error': 'Failed to read file. Only text-based files (.txt, .csv) are currently supported.'}), 400
                
        if not user_message.strip():
            return jsonify({'error': 'Message cannot be empty.'}), 400
            
        # Save user message
        user_msg_record = FacultyChatHistory(faculty_id=current_user.faculty_id, role='user', content=user_message)
        db.session.add(user_msg_record)
        db.session.commit()
        
        # Build context
        history = FacultyChatHistory.query.filter_by(faculty_id=current_user.faculty_id).order_by(FacultyChatHistory.created_at.asc()).limit(20).all()
        messages = [{"role": "system", "content": "You are Akshara Assistant, a helpful AI assistant for faculty. Help them plan courses, write assignments, and analyze student data. Be concise and professional."}]
        for msg in history:
            messages.append({"role": msg.role, "content": msg.content})
            
        try:
            if not client:
                raise RuntimeError("Groq API not configured.")
            response = client.chat.completions.create(
                messages=messages,
                model=MODEL,
                temperature=0.7
            )
            ai_text = response.choices[0].message.content
            
            # Save AI response
            ai_msg_record = FacultyChatHistory(faculty_id=current_user.faculty_id, role='assistant', content=ai_text)
            db.session.add(ai_msg_record)
            db.session.commit()
            
            return jsonify({'response': ai_text})
        except Exception as e:
            return jsonify({'error': friendly_error(e)}), 500
            
    # GET request - load history
    chat_history = FacultyChatHistory.query.filter_by(faculty_id=current_user.faculty_id).order_by(FacultyChatHistory.created_at.asc()).all()
    return render_template('faculty/assistant.html', history=chat_history)
