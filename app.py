import os
from flask import Flask, redirect, url_for, render_template
from flask_login import LoginManager, current_user, login_required
from datetime import datetime
from config import Config
from models import db, Student, Faculty, Notification

# Import Blueprints
from routes.auth import auth_bp
from routes.courses import courses_bp
from routes.ai_services import ai_bp
from routes.dashboard import dashboard_bp
from routes.faculty_auth import faculty_auth_bp
from routes.faculty import faculty_bp

app = Flask(__name__)
app.config.from_object(Config)

# Upload config
UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads')
try:
    os.makedirs(os.path.join(UPLOAD_FOLDER, 'videos'), exist_ok=True)
    os.makedirs(os.path.join(UPLOAD_FOLDER, 'submissions'), exist_ok=True)
except OSError:
    # App Engine Standard is a read-only filesystem except for /tmp
    UPLOAD_FOLDER = '/tmp/uploads'
    os.makedirs(os.path.join(UPLOAD_FOLDER, 'videos'), exist_ok=True)
    os.makedirs(os.path.join(UPLOAD_FOLDER, 'submissions'), exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024  # 200MB

# Initialize Extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    """Dual-role loader: IDs are prefixed with 's:' (student) or 'f:' (faculty)."""
    if ':' not in str(user_id):
        # Legacy fallback — old student sessions without prefix
        return Student.query.get(int(user_id))
    role, uid = str(user_id).split(':', 1)
    if role == 's':
        return Student.query.get(int(uid))
    elif role == 'f':
        return Faculty.query.get(int(uid))
    return None

# Register Blueprints
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(courses_bp, url_prefix='/courses')
app.register_blueprint(ai_bp, url_prefix='/api/ai')
app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
app.register_blueprint(faculty_auth_bp, url_prefix='/faculty')
app.register_blueprint(faculty_bp, url_prefix='/faculty')

# Lazy table creation — runs on first actual request, not at import time.
# This prevents gunicorn worker timeouts during App Engine cold starts.
_tables_created = False

@app.before_request
def ensure_tables():
    global _tables_created
    if not _tables_created:
        try:
            with app.app_context():
                db.create_all()
                # Auto-migrate database schema for file persistence
                try:
                    db.session.execute(db.text("ALTER TABLE SUBMISSION ADD COLUMN file_data LONGBLOB;"))
                    db.session.execute(db.text("ALTER TABLE SUBMISSION ADD COLUMN file_mime VARCHAR(100);"))
                    db.session.commit()
                except Exception:
                    db.session.rollback() # Ignore if already exists
            app.logger.info("Database tables verified/created successfully.")
        except Exception as e:
            app.logger.error(f"Error creating database tables: {e}")
        _tables_created = True

@app.context_processor
def inject_globals():
    def get_greeting():
        try:
            import pytz
            tz = pytz.timezone('Asia/Kolkata')
            hour = datetime.now(tz).hour
        except Exception:
            hour = datetime.utcnow().hour
        if hour < 12:
            return "morning"
        elif 12 <= hour < 17:
            return "afternoon"
        else:
            return "evening"
            
    notifications = []
    unread_count = 0
    try:
        if current_user.is_authenticated:
            role = 'faculty' if hasattr(current_user, 'faculty_id') else 'student'
            user_id = current_user.faculty_id if role == 'faculty' else current_user.student_id
            notifications = Notification.query.filter_by(
                user_id=user_id,
                user_role=role,
                is_read=False
            ).order_by(Notification.created_at.desc()).limit(10).all()
            unread_count = len(notifications)
    except Exception:
        # Table might not exist yet or DB connection issue — fail silently
        notifications = []
        unread_count = 0
        
    return dict(get_greeting=get_greeting, greeting=get_greeting(), notifications=notifications, unread_count=unread_count)

@app.route('/')
def index():
    if current_user.is_authenticated:
        if hasattr(current_user, 'faculty_id'):
            return redirect(url_for('faculty.dashboard'))
        else:
            return redirect(url_for('courses.catalog'))
    return render_template('landing.html')

@app.route('/api/notifications/<int:notif_id>/read', methods=['POST'])
@login_required
def mark_notification_read(notif_id):
    role = 'faculty' if hasattr(current_user, 'faculty_id') else 'student'
    user_id = current_user.faculty_id if role == 'faculty' else current_user.student_id
    notif = Notification.query.filter_by(id=notif_id, user_id=user_id, user_role=role).first()
    if notif:
        notif.is_read = True
        db.session.commit()
        return {"status": "success"}
    return {"status": "error", "message": "Notification not found"}, 404

@app.errorhandler(Exception)
def handle_exception(e):
    from werkzeug.exceptions import HTTPException
    if isinstance(e, HTTPException):
        return e
    import traceback
    app.logger.error(f"Unhandled Exception: {traceback.format_exc()}")
    # Returning 200 instead of 500 here temporarily so that Google App Engine's Nginx 
    # doesn't intercept the response and replace it with its generic "Internal Server Error" page.
    return f"<h1>App Error (Exception Caught)</h1><p>Developer details below:</p><pre style='background:#f4f4f4;padding:15px;overflow:auto;'>{traceback.format_exc()}</pre>", 200

@app.route('/uploads/<path:filename>')
def serve_uploads(filename):
    from models import Submission
    from flask import send_file, abort, send_from_directory
    import io
    
    # Check database first
    sub = Submission.query.filter(Submission.file_url.endswith(filename)).first()
    if sub and sub.file_data:
        return send_file(
            io.BytesIO(sub.file_data),
            mimetype=sub.file_mime or 'application/octet-stream',
            as_attachment=False,
            download_name=filename.split('/')[-1]
        )
        
    # Fallback to local files
    try:
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    except Exception:
        abort(404)

if __name__ == '__main__':
    app.run(debug=True, port=5001)