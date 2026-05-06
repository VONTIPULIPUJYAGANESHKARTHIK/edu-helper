from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_login import login_required, current_user
from models import db, Module, Progress
from datetime import datetime
import re

courses_bp = Blueprint('courses', __name__)

def get_youtube_id(url):
    match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
    return match.group(1) if match else None

@courses_bp.route('/catalog')
@login_required
def catalog():
    if hasattr(current_user, 'faculty_id'):
        return redirect(url_for('faculty.dashboard'))
    
    modules = Module.query.all()
    
    # Group modules by category (subject)
    grouped_modules = {}
    for mod in modules:
        if mod.category not in grouped_modules:
            grouped_modules[mod.category] = []
        grouped_modules[mod.category].append(mod)
        
    progress = {}
    if hasattr(current_user, 'student_id'):
        progress = {p.module_id: p.status for p in Progress.query.filter_by(student_id=current_user.student_id).all()}
        
    return render_template('courses/catalog.html', grouped_modules=grouped_modules, progress=progress)

@courses_bp.route('/module/<int:module_id>')
@login_required
def view_module(module_id):
    if hasattr(current_user, 'faculty_id'):
        return redirect(url_for('faculty.dashboard'))
        
    module = Module.query.get_or_404(module_id)
    embed_id = get_youtube_id(module.youtube_url)
    return render_template('courses/module_view.html', module=module, youtube_embed_id=embed_id)

@courses_bp.route('/update_progress', methods=['POST'])
@login_required
def update_progress():
    if not hasattr(current_user, 'student_id'):
        return jsonify({"message": "Only students can track progress."}), 403
        
    data = request.json
    progress = Progress.query.filter_by(student_id=current_user.student_id, module_id=data['module_id']).first()
    
    if not progress:
        progress = Progress(student_id=current_user.student_id, module_id=data['module_id'], status=data['status'])
        db.session.add(progress)
    else:
        progress.status = data['status']
        if data['status'] == 'completed':
            progress.completed_on = datetime.utcnow()

    db.session.commit()
    return jsonify({"message": "Success"}), 200