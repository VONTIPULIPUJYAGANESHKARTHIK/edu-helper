from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import db, Progress, Module, SavedQuiz, SavedFlashcard, SavedMindmap, Meeting, Announcement, Assignment, Submission

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def student_dashboard():
    if not hasattr(current_user, 'student_id'):
        return redirect(url_for('faculty.dashboard'))
    completed = Progress.query.filter_by(student_id=current_user.student_id, status='completed').count()
    in_progress = Progress.query.filter_by(student_id=current_user.student_id, status='started').count()
    recent_announcements = Announcement.query.order_by(Announcement.created_at.desc()).limit(3).all()
    return render_template('dashboard/student_dashboard.html', completed=completed, in_progress=in_progress, recent_announcements=recent_announcements)

@dashboard_bp.route('/plan')
@login_required
def plan():
    if not hasattr(current_user, 'student_id'):
        return redirect(url_for('faculty.dashboard'))
    recommended_modules = Module.query.limit(4).all()
    
    my_progress = Progress.query.filter_by(student_id=current_user.student_id).all()
    prog_map = {p.module_id: p.status for p in my_progress}
    
    return render_template('dashboard/course_plan.html', recommended_modules=recommended_modules, progress=prog_map)

@dashboard_bp.route('/schedule')
@login_required
def schedule():
    if not hasattr(current_user, 'student_id'):
        return redirect(url_for('faculty.dashboard'))
    from datetime import datetime
    upcoming_meetings = Meeting.query.filter(Meeting.schedule >= datetime.utcnow()).order_by(Meeting.schedule.asc()).all()
    
    # Live Analytics
    total_modules = Module.query.count()
    completed_modules = Progress.query.filter_by(student_id=current_user.student_id, status='completed').count()
    avg_completion = int((completed_modules / total_modules * 100) if total_modules > 0 else 0)
    
    saved_items = SavedQuiz.query.filter_by(student_id=current_user.student_id).count() + \
                  SavedFlashcard.query.filter_by(student_id=current_user.student_id).count() + \
                  SavedMindmap.query.filter_by(student_id=current_user.student_id).count()
                  
    assignments_done = Submission.query.filter_by(student_id=current_user.student_id).count()
    
    completed_progresses = Progress.query.filter_by(student_id=current_user.student_id, status='completed').all()
    completed_module_ids = [p.module_id for p in completed_progresses]
    if completed_module_ids:
        modules = Module.query.filter(Module.module_id.in_(completed_module_ids)).all()
        total_minutes = sum([m.duration_minutes or 0 for m in modules])
        total_study_hours = total_minutes // 60
    else:
        total_study_hours = 0

    return render_template('dashboard/schedule.html', 
                           upcoming_meetings=upcoming_meetings,
                           avg_completion=avg_completion,
                           total_modules=total_modules,
                           completed_modules=completed_modules,
                           saved_items=saved_items,
                           assignments_done=assignments_done,
                           total_study_hours=total_study_hours)

@dashboard_bp.route('/tools')
@login_required
def tools():
    if not hasattr(current_user, 'student_id'):
        return redirect(url_for('faculty.dashboard'))
    modules = Module.query.all()
    saved_quizzes = SavedQuiz.query.filter_by(student_id=current_user.student_id).order_by(SavedQuiz.created_at.desc()).all()
    saved_flashcards = SavedFlashcard.query.filter_by(student_id=current_user.student_id).order_by(SavedFlashcard.created_at.desc()).all()
    saved_mindmaps = SavedMindmap.query.filter_by(student_id=current_user.student_id).order_by(SavedMindmap.created_at.desc()).all()
    
    return render_template('dashboard/tools.html', 
                           modules=modules,
                           saved_quizzes=saved_quizzes,
                           saved_flashcards=saved_flashcards,
                           saved_mindmaps=saved_mindmaps)

@dashboard_bp.route('/assignments')
@login_required
def assignments():
    if not hasattr(current_user, 'student_id'):
        return redirect(url_for('faculty.dashboard'))
    assignments = Assignment.query.order_by(Assignment.due_date.asc()).all()
    submissions = {sub.assignment_id: sub for sub in Submission.query.filter_by(student_id=current_user.student_id).all()}
    return render_template('dashboard/assignments.html', assignments=assignments, submissions=submissions)

@dashboard_bp.route('/announcements')
@login_required
def announcements():
    if not hasattr(current_user, 'student_id'):
        return redirect(url_for('faculty.dashboard'))
    announcements_list = Announcement.query.order_by(Announcement.created_at.desc()).all()
    return render_template('dashboard/announcements.html', announcements=announcements_list)

@dashboard_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if not hasattr(current_user, 'student_id'):
        return redirect(url_for('faculty.dashboard'))
    
    if request.method == 'POST':
        current_user.name = request.form.get('name')
        current_user.email = request.form.get('email')
        current_user.phone = request.form.get('phone')
        db.session.commit()
        flash('Profile updated successfully', 'success')
        return redirect(url_for('dashboard.profile'))
        
    return render_template('dashboard/profile.html')

@dashboard_bp.route('/submit_assignment', methods=['POST'])
@login_required
def submit_assignment():
    from flask import request, current_app, flash
    import os
    import werkzeug.utils

    if not hasattr(current_user, 'student_id'):
        return redirect(url_for('faculty.dashboard'))

    assignment_id = request.form.get('assignment_id')
    file = request.files.get('file')

    if not file or file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('dashboard.assignments'))

    filename = werkzeug.utils.secure_filename(f"sub_{current_user.student_id}_{assignment_id}_{file.filename}")
    file_bytes = file.read()
    file_mimetype = file.mimetype

    submission = Submission.query.filter_by(assignment_id=assignment_id, student_id=current_user.student_id).first()
    if submission:
        submission.file_url = f"uploads/submissions/{filename}"
        submission.file_data = file_bytes
        submission.file_mime = file_mimetype
        from datetime import datetime
        submission.submitted_at = datetime.utcnow()
    else:
        submission = Submission(
            assignment_id=assignment_id,
            student_id=current_user.student_id,
            file_url=f"uploads/submissions/{filename}",
            file_data=file_bytes,
            file_mime=file_mimetype
        )
        db.session.add(submission)
    
    db.session.commit()
    flash('Assignment submitted successfully', 'success')
    return redirect(url_for('dashboard.assignments'))
