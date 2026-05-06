# REUSABLE PROMPT — Paste this into a NEW chat to generate COMPLETE_BEGINNER_GUIDE.md

---

## TASK

Generate a MASSIVE, EXHAUSTIVE `COMPLETE_BEGINNER_GUIDE.md` file (minimum 5000 lines) for my project **Akshara Academy** — an AI-powered e-learning platform. The guide must cover EVERYTHING: project overview, theory, architecture, pipeline, every file and directory, how the frontend/backend/database/server/cloud/API/Python files work, explanation of each mechanism in the frontend, each part of the frontend, how APIs are connected, how GCP is connected, etc.

Write it in multiple parts if needed — first generate Part 1 (lines 1–1500), then I'll ask for Part 2, Part 3, etc.

Place the output at: `/Volumes/PUJYA/DBMS_UID_ETP/COMPLETE_BEGINNER_GUIDE.md`

---

## COMPLETE PROJECT CONTEXT

### 1. Project Name & Purpose
- **Akshara Academy** — An AI-powered e-learning platform
- Dual-role system: **Students** and **Faculty**
- Deployed on **Google App Engine** (GCP)
- Uses **Groq AI (Llama 3.3 70B)** for AI features
- Uses **MySQL (Cloud SQL)** for production database, **SQLite** for local dev
- Uses **Periskope API** for WhatsApp notifications
- Built with **Flask** (Python 3.11)
- Frontend: **Vanilla CSS + JS + Jinja2 templates** with TailwindCSS CDN for some pages
- Design theme: "Akshara" — dark glassmorphism with green/orange accent colors

### 2. Directory Structure

```
DBMS_UID_ETP/
├── app.py                  # Main Flask application entry point
├── config.py               # Configuration (loads .env, sets DB URI)
├── models.py               # All SQLAlchemy ORM models (12 models)
├── requirements.txt        # Python dependencies
├── app.yaml                # GCP App Engine deployment config
├── cloudbuild.yaml         # GCP Cloud Build CI/CD config
├── .env                    # Local environment variables
├── .gcloudignore           # Files to exclude from GCP deploy
├── .gitignore              # Git ignore rules
├── test_app.py             # Basic test script
├── app.db                  # Local SQLite database
├── database/
│   ├── datasql.sql         # Legacy/early SQL schema (simple)
│   └── elearning_platform.sql  # Full production MySQL schema (186 lines)
├── scripts/
│   ├── init_db.py          # Database initialization + seeding script
│   └── add_new_courses.py  # Script to add HTML/Java/DBMS courses
├── routes/
│   ├── __init__.py         # Empty package init
│   ├── auth.py             # Student authentication (login/register/logout)
│   ├── faculty_auth.py     # Faculty authentication (login/register/logout)
│   ├── courses.py          # Course catalog + module view + progress tracking
│   ├── dashboard.py        # Student dashboard, tools, assignments, profile, schedule
│   ├── ai_services.py      # AI API endpoints (summarize, chatbot, notes, quiz, flashcards, mindmap, schedule)
│   └── faculty.py          # Faculty portal (dashboard, courses CRUD, assignments, meetings, students analytics, announcements, AI assistant)
├── services/
│   ├── __init__.py         # Package init
│   └── notifications.py   # NotificationService (Email via SMTP, SMS via Twilio, WhatsApp via Periskope)
├── static/
│   ├── css/
│   │   └── akshara.css     # Main stylesheet (347 lines, CSS custom properties, dark/light themes)
│   ├── js/
│   │   └── akshara.js      # Main JS (toast system, custom cursor, notifications, theme toggle — 129 lines)
│   ├── img/                # Empty
│   └── uploads/            # Runtime uploads (videos, submissions)
├── templates/
│   ├── base.html           # Student base layout (sidebar + topbar + notifications)
│   ├── landing.html        # Public landing/hero page
│   ├── auth/
│   │   ├── login.html      # Student login form
│   │   └── register.html   # Student registration form
│   ├── courses/
│   │   ├── catalog.html    # Course catalog grid (grouped by category)
│   │   └── module_view.html # Video player + AI summary + AI notes + chatbot
│   ├── dashboard/
│   │   ├── student_dashboard.html  # Student home (stats + quick actions + announcements)
│   │   ├── tools.html              # AI Tools (quiz, flashcards, mindmap, saved content — 452 lines)
│   │   ├── schedule.html           # Progress heatmap + calendar + AI schedule + live classes
│   │   ├── course_plan.html        # Learning path / recommended modules
│   │   ├── assignments.html        # Student assignments view + file submission
│   │   ├── announcements.html      # Student announcements feed
│   │   └── profile.html            # Student profile editor
│   └── faculty/
│       ├── base_faculty.html       # Faculty base layout (different sidebar)
│       ├── dashboard.html          # Faculty home (stats + quick actions + meetings + announcements)
│       ├── courses.html            # Faculty course list
│       ├── course_form.html        # Create/edit module form
│       ├── assignments.html        # Faculty assignments list
│       ├── assignment_form.html    # Create assignment form
│       ├── submissions.html        # View + grade student submissions
│       ├── meetings.html           # Schedule/manage live classes
│       ├── students.html           # Student analytics (Chart.js doughnut + bar charts)
│       ├── announcements.html      # Post announcements
│       ├── assistant.html          # AI chat assistant (marked.js for markdown)
│       ├── login.html              # Faculty login
│       ├── register.html           # Faculty register
│       └── profile.html            # Faculty profile editor
```

### 3. Database Models (models.py — 12 Models)

1. **Student** — student_id, name, email, phone, password_hash, created_at. Has `get_id()` returning `s:{id}`.
2. **Faculty** — faculty_id, name, email, phone, password_hash, specialization, created_at. Has `get_id()` returning `f:{id}`.
3. **Module** — module_id, faculty_id (FK), title, category, difficulty, duration_minutes, youtube_url, transcript, created_at.
4. **Progress** — progress_id, student_id (FK), module_id (FK), status (started/completed), started_on, completed_on.
5. **Assignment** — assignment_id, module_id (FK), faculty_id (FK), title, description, due_date, created_at.
6. **Submission** — submission_id, assignment_id (FK), student_id (FK), file_url, submitted_at, grade, feedback.
7. **Meeting** — meeting_id, faculty_id (FK), module_id (FK), topic, meeting_link, schedule, created_at.
8. **Announcement** — announcement_id, module_id (FK), faculty_id (FK), title, message, created_at.
9. **SavedQuiz** — id, student_id (FK), module_id (FK), topic, questions (JSON text), created_at.
10. **SavedFlashcard** — id, student_id (FK), module_id (FK), topic, cards (JSON text), created_at.
11. **SavedMindmap** — id, student_id (FK), module_id (FK), topic, tree_data (JSON text), created_at.
12. **Notification** — id, user_id, user_role, title, message, link, is_read, created_at.
13. **FacultyChatHistory** — id, faculty_id (FK), role (user/assistant), content, created_at.

### 4. Key Technical Details

**app.py:**
- Creates Flask app, configures uploads (static/uploads or /tmp on App Engine)
- Initializes SQLAlchemy + Flask-Login
- Dual-role user loader: IDs prefixed with `s:` (student) or `f:` (faculty)
- Registers 6 Blueprints: auth, courses, ai, dashboard, faculty_auth, faculty
- Lazy table creation on first request (avoids gunicorn cold-start timeouts)
- Context processor injects: greeting (IST-based), notifications, unread_count
- Global error handler returns developer-friendly HTML
- Notification mark-as-read API endpoint

**config.py:**
- Loads .env via python-dotenv
- Falls back to SQLite if no DATABASE_URL set
- SECRET_KEY from env or fallback

**Authentication:**
- Uses werkzeug `pbkdf2:sha256` password hashing
- Flask-Login with `remember=True`
- Separate login/register for students and faculty
- Dual-role `get_id()` system: `s:1` for students, `f:1` for faculty

**AI Services (routes/ai_services.py):**
- Uses Groq SDK with `llama-3.3-70b-versatile` model
- 7 AI endpoints under `/api/ai/`:
  - POST `/summarize` — Summarizes YouTube video using transcript
  - POST `/chatbot` — Course tutor chatbot
  - POST `/notes` — Generates structured study notes (HTML output)
  - GET `/schedule` — AI-generated 3-day study plan
  - POST `/quiz` — 5 MCQ questions (JSON), saved to DB
  - POST `/flashcards` — 8 flashcards (JSON), saved to DB
  - POST `/mindmap` — Mind map tree (JSON), saved to DB
- Uses `youtube_transcript_api` to fetch video transcripts
- Friendly error handling for rate limits (429), auth errors (403)

**Faculty Portal (routes/faculty.py):**
- Custom `@faculty_required` decorator
- Full CRUD for modules, assignments
- Meeting scheduling with student notifications
- Student analytics with grade distribution + module completion data
- AI Assistant with chat history (FacultyChatHistory model)
- Announcements with WhatsApp/Email/In-App notifications

**Notification Service (services/notifications.py):**
- Email via Gmail SMTP (SMTP_SSL port 465)
- SMS via Twilio API
- WhatsApp via Periskope API (REST, Bearer token, chat_id format: `91XXXXXXXXXX@c.us`)
- Safe fallback logging when credentials are missing
- 3 notification methods: notify_new_assignment, notify_new_announcement, notify_new_meeting

**Frontend Architecture:**
- CSS custom properties for theming (dark default + light-theme class toggle)
- Fonts: Cormorant Garamond (serif headings), Syne (body), JetBrains Mono (labels/code)
- Custom cursor with animated ring
- Toast notification system
- Chart.js for analytics (doughnut + bar charts)
- Canvas-based mind map renderer
- Flashcard flip animation (CSS 3D transforms)
- Quiz system with auto-grading
- Marked.js for markdown parsing in AI assistant
- Calendar widget with meeting indicators
- Learning heatmap (randomized for demo)

**GCP Deployment:**
- Runtime: Python 3.11
- Entrypoint: `gunicorn -b :$PORT --timeout 120 --workers 2 app:app`
- Cloud SQL instance: `akshara-academy-495018:us-central1:aksharaacademy`
- DB connection via Unix socket: `mysql+pymysql://root@/elearning_platform?unix_socket=/cloudsql/...`
- Cloud Build CI/CD with `gcloud app deploy`
- Environment variables set in app.yaml

**Dependencies (requirements.txt):**
- flask>=2.3, flask-sqlalchemy>=3.0, flask-login>=0.6
- pymysql>=1.1 (MySQL driver)
- requests>=2.31 (HTTP client for Periskope)
- pytz>=2023.3 (IST timezone)
- groq>=0.4 (AI API SDK)
- youtube_transcript_api>=0.6
- twilio>=8.0 (SMS)
- gunicorn>=21.0 (WSGI server)
- python-dotenv>=1.0
- cryptography>=41.0 (MySQL SSL)

**SQL Schema (elearning_platform.sql):**
- 11 tables with proper foreign keys, ON DELETE CASCADE/SET NULL
- Performance indexes on email and category columns
- Seed data: 12 modules across DBMS, HTML, Java categories

### 5. REQUIRED GUIDE SECTIONS

The guide MUST include ALL of these sections with deep, exhaustive explanations:

1. **Title Page & Table of Contents**
2. **Project Overview** — What is Akshara Academy, who it's for, problems it solves
3. **Technology Stack Deep Dive** — Each technology explained (Flask, SQLAlchemy, Jinja2, etc.)
4. **Architecture & Design Patterns** — MVC, Blueprint pattern, ORM pattern, service layer
5. **Directory & File Structure** — Every file explained with its purpose
6. **Environment Setup** — Step-by-step local dev setup, .env configuration, MySQL setup
7. **Database Layer** — Complete ER diagram description, every table, every column, every relationship, every FK, SQL theory (normalization, ACID, indexes)
8. **Backend Deep Dive** — app.py line-by-line, config.py, each route file explained function-by-function
9. **Authentication System** — Password hashing theory, Flask-Login, dual-role system, session management
10. **AI Services** — Groq API integration, each AI endpoint, prompt engineering, YouTube transcript extraction
11. **Notification System** — Email/SMS/WhatsApp pipeline, Periskope API, Twilio, SMTP theory
12. **Frontend Deep Dive** — CSS architecture, theme system, every template explained, Jinja2 templating
13. **JavaScript Mechanics** — Toast system, cursor, theme toggle, notification dropdown, quiz/flashcard/mindmap JS
14. **Student Portal** — Every page, every feature, every UI component
15. **Faculty Portal** — Every page, every feature, analytics, AI assistant
16. **GCP Deployment** — App Engine, Cloud SQL, Cloud Build, app.yaml, deployment pipeline
17. **API Reference** — Every endpoint, request/response format, error handling
18. **Database Queries** — How SQLAlchemy queries work, relationship loading, common patterns
19. **Security** — Password hashing, CSRF, input validation, environment variables
20. **Testing** — How to test the application
21. **Troubleshooting** — Common errors and fixes
22. **Glossary** — All technical terms explained

Write Part 1 first (approximately lines 1-1500) covering sections 1-7, then I'll ask for more parts.
