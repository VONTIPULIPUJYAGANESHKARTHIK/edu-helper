# Akshara Academy Complete Beginner Guide

> A beginner-friendly, end-to-end reference for the Flask backend, SQLAlchemy database layer, Jinja2 templates, AI services, notification integrations, and GCP deployment pipeline.

| Item | Details |
| --- | --- |
| Project | Akshara Academy |
| Project path | `/Volumes/PUJYA/DBMS_UID_ETP` |
| Generated on | `2026-05-05` |
| Audience | Complete beginners learning the project from database theory through deployment |
| Scope | Backend, frontend, database, AI, notifications, setup, GCP, API reference, security, testing, troubleshooting, and glossary |

> **Security note:** this guide describes environment variable names but intentionally does not reproduce real secret values from `.env` or `app.yaml`.
>
> **Schema note:** the original prompt says 12 models, but the inspected `models.py` currently contains 13 SQLAlchemy model classes.
>
> **SQL note:** `database/elearning_platform.sql` defines 11 tables, while `models.py` defines 13 ORM tables because `NOTIFICATION` and `FACULTY_CHAT_HISTORY` are created by `db.create_all()`.

---

## 1. Title Page and Table of Contents

- Project name: Akshara Academy.
- Project type: AI-powered e-learning platform.
- Main users: students and faculty.
- Backend framework: Flask.
- Database layer: SQLAlchemy ORM with SQLite locally and MySQL or Cloud SQL in production.
- AI layer: Groq SDK using the llama-3.3-70b-versatile model.
- Notification layer: in-app Notification rows plus optional email, SMS, and WhatsApp integrations.
- Frontend layer: Jinja2 templates, Akshara CSS, vanilla JavaScript, Tailwind CDN on selected pages, Chart.js, Lucide, and marked.js.


### How to use this guide

- Read Sections 1 through 4 first if you are new to web applications.
- Read Sections 5 through 7 when you want to understand the project files and database design.
- Read Sections 8 through 15 when you want to trace how requests move through Python routes and templates.
- Read Sections 16 through 18 when you want deployment, API, and database query details.
- Read Sections 19 through 22 when you want production-readiness, testing, debugging, and vocabulary.
- Use the file-by-file section as a map before editing anything.
- Use the endpoint reference when connecting frontend fetch calls to backend routes.
- Use the database section when explaining DBMS concepts in an academic setting.
- Use the security section before deploying or sharing the repository.
- Use the troubleshooting section when a common local or cloud error appears.

### Table of contents

- [1. Title Page and Table of Contents](#1-title-page-and-table-of-contents)
- [2. Project Overview](#2-project-overview)
- [3. Technology Stack Deep Dive](#3-technology-stack-deep-dive)
- [4. Architecture and Design Patterns](#4-architecture-and-design-patterns)
- [5. Directory and File Structure](#5-directory-and-file-structure)
- [6. Environment Setup](#6-environment-setup)
- [7. Database Layer](#7-database-layer)
- [8. Backend Deep Dive](#8-backend-deep-dive)
- [9. Authentication System](#9-authentication-system)
- [10. AI Services](#10-ai-services)
- [11. Notification System](#11-notification-system)
- [12. Frontend Deep Dive](#12-frontend-deep-dive)
- [13. JavaScript Mechanics](#13-javascript-mechanics)
- [14. Student Portal](#14-student-portal)
- [15. Faculty Portal](#15-faculty-portal)
- [16. GCP Deployment](#16-gcp-deployment)
- [17. API Reference](#17-api-reference)
- [18. Database Queries](#18-database-queries)
- [19. Security](#19-security)
- [20. Testing](#20-testing)
- [21. Troubleshooting](#21-troubleshooting)
- [22. Glossary](#22-glossary)
- [Appendix A. Line-by-Line Learning Expansion](#appendix-a-line-by-line-learning-expansion)
- [Appendix B. Beginner Revision Notes](#appendix-b-beginner-revision-notes)
- [Appendix C. Complete Beginner Walkthrough Script](#appendix-c-complete-beginner-walkthrough-script)


---

## 2. Project Overview

- Akshara Academy is an AI-powered e-learning platform built around video modules, progress tracking, assignments, faculty management, AI study tools, and notifications.
- The project is designed as a dual-role system: students learn and submit work; faculty create modules, assignments, live classes, announcements, and analytics.
- The platform is also a useful DBMS project because it demonstrates entities, relationships, primary keys, foreign keys, indexes, cascading deletes, and application-level queries.


### Problems the platform solves

- Students need one place to browse modules, watch videos, mark progress, submit assignments, receive announcements, and generate study aids.
- Faculty need one place to create course modules, schedule live classes, post announcements, create assignments, grade submissions, and analyze student activity.
- Administrators and developers need a codebase that can run locally on SQLite and deploy to Google App Engine with Cloud SQL.
- Beginners need a readable architecture where each major concern lives in a predictable file or folder.
- AI features need consistent prompts, consistent JSON handling, and database persistence for generated study materials.
- Notification flows need safe fallback behavior so local development does not break when external credentials are missing.

### Core user roles

- Student: registers through /auth/register, logs in through /auth/login, receives a session ID prefixed with s:, and uses the student portal.
- Faculty: registers through /faculty/register, logs in through /faculty/login, receives a session ID prefixed with f:, and uses the faculty portal.
- Visitor: sees only the landing page until registering or logging in.
- Developer: configures environment variables, runs Flask locally, manages the database, and deploys through GCP.

### Main product workflows

- **Workflow:** Student registration to dashboard
  1. Student opens /auth/register.
  2. Browser posts name, email, phone, and password.
  3. routes/auth.py checks duplicate Student.email.
  4. Werkzeug hashes password with pbkdf2:sha256.
  5. SQLAlchemy inserts Student row.
  6. Flask-Login stores s:{id} in the session.
  7. Student is redirected to /courses/catalog.
  8. base.html renders student sidebar using current_user.
- **Workflow:** Student opens a module and asks AI
  1. Student opens /courses/module/<id>.
  2. courses.view_module loads Module by primary key.
  3. get_youtube_id extracts the YouTube video ID.
  4. module_view embeds YouTube in an iframe.
  5. Student clicks Generate Summary.
  6. Browser posts JSON {module_id} to /api/ai/summarize.
  7. ai_services fetches transcript when possible.
  8. Prompt is sent to Groq model llama-3.3-70b-versatile.
  9. JSON summary returns to browser.
  10. module_view inserts the summary HTML into the panel.
- **Workflow:** Student completes a module
  1. Student clicks Mark Completed.
  2. Browser fetches /courses/update_progress with module_id and status completed.
  3. routes/courses.py checks the current user is a student.
  4. It finds an existing Progress row or creates one.
  5. It sets status and completed_on.
  6. db.session.commit persists the row.
  7. The page shows a toast and reloads.
  8. Course catalog later reads Progress rows and displays 100 percent.
- **Workflow:** Faculty creates an assignment
  1. Faculty opens /faculty/assignments/create.
  2. faculty_required confirms current_user is Faculty.
  3. Form posts title, description, deadline, and module_id.
  4. routes/faculty.py creates an Assignment row.
  5. The route commits the assignment.
  6. All students are loaded.
  7. NotificationService.notify_new_assignment sends email when configured.
  8. NotificationService sends WhatsApp when Periskope is configured.
  9. Faculty returns to assignment list.
- **Workflow:** Student submits assignment
  1. Student opens /dashboard/assignments.
  2. Template lists assignments and existing submissions.
  3. Student selects a file and submits multipart form.
  4. dashboard.submit_assignment secures the filename.
  5. File is saved under static/uploads/submissions.
  6. Submission row is created or updated.
  7. Student is redirected with a success flash.
  8. Faculty can later grade from the submissions page.
- **Workflow:** Faculty posts announcement
  1. Faculty opens /faculty/announcements.
  2. Form posts title, content, and optional module_id.
  3. Announcement row is inserted.
  4. For each student, an in-app Notification row is inserted.
  5. NotificationService.notify_new_announcement sends external alerts when configured.
  6. Student base.html receives unread notifications through context processor.
  7. Student clicks notification and mark-as-read API updates it.
- **Workflow:** Faculty AI assistant
  1. Faculty opens /faculty/assistant.
  2. GET loads all FacultyChatHistory rows.
  3. POST sends message and optional .txt or .csv attachment.
  4. Route stores the user message.
  5. Last 20 messages are converted to Groq chat messages.
  6. Groq returns assistant text.
  7. Assistant text is stored as FacultyChatHistory.
  8. Browser renders Markdown with marked.js.
  9. Create Assignment button builds query params for assignment_form.
- **Workflow:** GCP deployment
  1. Developer pushes or triggers Cloud Build.
  2. cloudbuild.yaml runs gcloud app deploy app.yaml.
  3. App Engine starts Python 3.11 runtime.
  4. Gunicorn runs app:app on the provided PORT.
  5. app.yaml binds Cloud SQL instance.
  6. DATABASE_URL uses Unix socket path under /cloudsql.
  7. First real request triggers db.create_all.
  8. App serves dynamic Flask pages and static assets.

### What makes the project beginner-friendly

- The codebase uses clear folders: routes for web behavior, templates for HTML, static for CSS and JS, services for external integrations, scripts for setup, and database for SQL files.
- The backend uses simple function-based Flask routes rather than complex class-based views.
- The ORM models are all in one file, which makes the entity relationship map easy to inspect.
- The frontend uses mostly Jinja and vanilla JavaScript, so beginners can follow browser behavior without learning a large frontend framework.
- The AI features are written as ordinary JSON endpoints, so they can be tested with browser fetch, curl, or API clients.
- The notification service logs fallback messages when credentials are missing, so the application remains usable during local setup.


---

## 3. Technology Stack Deep Dive

- This section explains every major tool used by Akshara Academy.
- A beginner should read this as a dictionary of project technologies before reading the file-by-file code explanation.


### flask

- Web framework that receives HTTP requests, routes them to Python functions, and renders templates or JSON.
- flask matters because it solves one focused job instead of forcing the project to reinvent that job.
- In this project, flask is listed in requirements.txt so pip installs it into the virtual environment.
- Beginner mental model: when Python imports flask, it is using code installed from requirements.txt.
- Debugging tip: if flask import fails, reinstall dependencies after activating the same interpreter used to run Flask.

### flask-sqlalchemy

- Integration layer between Flask and SQLAlchemy ORM.
- flask-sqlalchemy matters because it solves one focused job instead of forcing the project to reinvent that job.
- In this project, flask-sqlalchemy is listed in requirements.txt so pip installs it into the virtual environment.
- Beginner mental model: when Python imports flask, it is using code installed from requirements.txt.
- Debugging tip: if flask-sqlalchemy import fails, reinstall dependencies after activating the same interpreter used to run Flask.

### flask-login

- Session management and current_user support.
- flask-login matters because it solves one focused job instead of forcing the project to reinvent that job.
- In this project, flask-login is listed in requirements.txt so pip installs it into the virtual environment.
- Beginner mental model: when Python imports flask, it is using code installed from requirements.txt.
- Debugging tip: if flask-login import fails, reinstall dependencies after activating the same interpreter used to run Flask.

### pymysql

- Pure Python MySQL driver used by SQLAlchemy for Cloud SQL and MySQL URLs.
- pymysql matters because it solves one focused job instead of forcing the project to reinvent that job.
- In this project, pymysql is listed in requirements.txt so pip installs it into the virtual environment.
- Beginner mental model: when Python imports pymysql, it is using code installed from requirements.txt.
- Debugging tip: if pymysql import fails, reinstall dependencies after activating the same interpreter used to run Flask.

### requests

- HTTP client used to call the Periskope REST API.
- requests matters because it solves one focused job instead of forcing the project to reinvent that job.
- In this project, requests is listed in requirements.txt so pip installs it into the virtual environment.
- Beginner mental model: when Python imports requests, it is using code installed from requirements.txt.
- Debugging tip: if requests import fails, reinstall dependencies after activating the same interpreter used to run Flask.

### pytz

- Timezone library used to calculate IST greetings.
- pytz matters because it solves one focused job instead of forcing the project to reinvent that job.
- In this project, pytz is listed in requirements.txt so pip installs it into the virtual environment.
- Beginner mental model: when Python imports pytz, it is using code installed from requirements.txt.
- Debugging tip: if pytz import fails, reinstall dependencies after activating the same interpreter used to run Flask.

### groq

- Groq SDK used to call Llama 3.3 70B.
- groq matters because it solves one focused job instead of forcing the project to reinvent that job.
- In this project, groq is listed in requirements.txt so pip installs it into the virtual environment.
- Beginner mental model: when Python imports groq, it is using code installed from requirements.txt.
- Debugging tip: if groq import fails, reinstall dependencies after activating the same interpreter used to run Flask.

### youtube_transcript_api

- Transcript extraction helper for YouTube videos.
- youtube_transcript_api matters because it solves one focused job instead of forcing the project to reinvent that job.
- In this project, youtube_transcript_api is listed in requirements.txt so pip installs it into the virtual environment.
- Beginner mental model: when Python imports youtube_transcript_api, it is using code installed from requirements.txt.
- Debugging tip: if youtube_transcript_api import fails, reinstall dependencies after activating the same interpreter used to run Flask.

### twilio

- SMS API client.
- twilio matters because it solves one focused job instead of forcing the project to reinvent that job.
- In this project, twilio is listed in requirements.txt so pip installs it into the virtual environment.
- Beginner mental model: when Python imports twilio, it is using code installed from requirements.txt.
- Debugging tip: if twilio import fails, reinstall dependencies after activating the same interpreter used to run Flask.

### gunicorn

- Production WSGI HTTP server used by App Engine.
- gunicorn matters because it solves one focused job instead of forcing the project to reinvent that job.
- In this project, gunicorn is listed in requirements.txt so pip installs it into the virtual environment.
- Beginner mental model: when Python imports gunicorn, it is using code installed from requirements.txt.
- Debugging tip: if gunicorn import fails, reinstall dependencies after activating the same interpreter used to run Flask.

### python-dotenv

- Loads .env files in local development.
- python-dotenv matters because it solves one focused job instead of forcing the project to reinvent that job.
- In this project, python-dotenv is listed in requirements.txt so pip installs it into the virtual environment.
- Beginner mental model: when Python imports python, it is using code installed from requirements.txt.
- Debugging tip: if python-dotenv import fails, reinstall dependencies after activating the same interpreter used to run Flask.

### cryptography

- Supports secure MySQL-related functionality in dependency stack.
- cryptography matters because it solves one focused job instead of forcing the project to reinvent that job.
- In this project, cryptography is listed in requirements.txt so pip installs it into the virtual environment.
- Beginner mental model: when Python imports cryptography, it is using code installed from requirements.txt.
- Debugging tip: if cryptography import fails, reinstall dependencies after activating the same interpreter used to run Flask.

### Frontend libraries and browser technologies

- Jinja2: Flask template engine. It lets HTML files use variables, loops, conditions, template inheritance, and url_for calls.
- Beginner checkpoint for Jinja2: find the template or script that loads or uses it, then follow the data it receives.
- Common failure for Jinja2: if CDN loading is blocked, related browser behavior may not work even when Flask is fine.
- Tailwind CDN: Utility CSS loaded directly from a CDN on base and landing pages. The project mostly uses custom CSS but Tailwind utilities appear in templates.
- Beginner checkpoint for Tailwind CDN: find the template or script that loads or uses it, then follow the data it receives.
- Common failure for Tailwind CDN: if CDN loading is blocked, related browser behavior may not work even when Flask is fine.
- Chart.js: Browser charting library used for faculty analytics. It draws doughnut and bar charts on canvas elements.
- Beginner checkpoint for Chart.js: find the template or script that loads or uses it, then follow the data it receives.
- Common failure for Chart.js: if CDN loading is blocked, related browser behavior may not work even when Flask is fine.
- Lucide: Icon library loaded in base.html, though many templates currently use text symbols and emoji-style labels.
- Beginner checkpoint for Lucide: find the template or script that loads or uses it, then follow the data it receives.
- Common failure for Lucide: if CDN loading is blocked, related browser behavior may not work even when Flask is fine.
- marked.js: Markdown parser used by the faculty AI assistant to display assistant responses as formatted HTML.
- Beginner checkpoint for marked.js: find the template or script that loads or uses it, then follow the data it receives.
- Common failure for marked.js: if CDN loading is blocked, related browser behavior may not work even when Flask is fine.
- Canvas API: Native browser drawing API used by the mind map tool and Chart.js.
- Beginner checkpoint for Canvas API: find the template or script that loads or uses it, then follow the data it receives.
- Common failure for Canvas API: if CDN loading is blocked, related browser behavior may not work even when Flask is fine.
- Fetch API: Native browser API used to call Flask JSON endpoints from module_view, tools, schedule, and notification dropdowns.
- Beginner checkpoint for Fetch API: find the template or script that loads or uses it, then follow the data it receives.
- Common failure for Fetch API: if CDN loading is blocked, related browser behavior may not work even when Flask is fine.
- localStorage: Browser storage used to remember whether the user selected light or dark theme.
- Beginner checkpoint for localStorage: find the template or script that loads or uses it, then follow the data it receives.
- Common failure for localStorage: if CDN loading is blocked, related browser behavior may not work even when Flask is fine.
- CSS custom properties: Variables such as --bg, --card, --green, and --orange that power the theme system.
- Beginner checkpoint for CSS custom properties: find the template or script that loads or uses it, then follow the data it receives.
- Common failure for CSS custom properties: if CDN loading is blocked, related browser behavior may not work even when Flask is fine.
- Jinja template inheritance: Child pages extend base.html or faculty/base_faculty.html and fill the content block.
- Beginner checkpoint for Jinja template inheritance: find the template or script that loads or uses it, then follow the data it receives.
- Common failure for Jinja template inheritance: if CDN loading is blocked, related browser behavior may not work even when Flask is fine.

### Backend concepts in plain English

- Flask receives a URL request and chooses the matching route function.
- The route function queries the database through SQLAlchemy models.
- The route function either renders an HTML template or returns JSON.
- The browser receives HTML for full pages and JSON for interactive fetch calls.
- SQLAlchemy translates Python queries into SQL queries.
- Flask-Login remembers the current user in the session cookie.
- Werkzeug hashes and checks passwords so raw passwords are not stored.
- Gunicorn runs the Flask app in production because the built-in Flask dev server is not meant for deployment.
- App Engine supplies the PORT environment variable and routes traffic to Gunicorn.
- Cloud SQL stores production MySQL data separate from the deployed source files.


---

## 4. Architecture and Design Patterns

- Akshara Academy follows a practical Flask architecture rather than a heavy enterprise architecture.
- The important architectural idea is separation of concerns: routes, models, templates, static assets, services, setup scripts, and deployment files each have a different responsibility.


### Request-response pipeline

1. Browser requests a URL such as /courses/catalog.
2. Flask matches the URL to a registered blueprint route.
3. Flask-Login makes current_user available if a session exists.
4. The route checks whether the user is allowed to access the page.
5. The route queries SQLAlchemy models.
6. The route builds a context dictionary for a template or a JSON object for an API response.
7. Jinja renders HTML when a template is used.
8. The browser displays the HTML and loads CSS and JavaScript.
9. Browser JavaScript may later call JSON endpoints through fetch.
10. JSON endpoints repeat the same Flask route and SQLAlchemy pattern but return JSON instead of HTML.

### MVC mapping in this project

- Model: models.py contains SQLAlchemy classes such as Student, Module, Progress, Assignment, and Notification.
- View: templates/ contains Jinja HTML files that produce the visible user interface.
- Controller: routes/*.py files contain route functions that receive requests, call models, and choose templates or JSON responses.
- Service layer: services/notifications.py contains external notification logic that route functions can call without knowing every API detail.
- Static layer: static/css and static/js contain shared browser assets.
- Configuration layer: config.py and app.yaml decide environment behavior.
- Setup layer: scripts/ and database/ prepare data or schema.

### Blueprint pattern

- auth_bp groups student authentication routes under /auth.
- faculty_auth_bp groups faculty authentication routes under /faculty.
- courses_bp groups course catalog and module progress routes under /courses.
- dashboard_bp groups student dashboard routes under /dashboard.
- ai_bp groups AI JSON endpoints under /api/ai.
- faculty_bp groups faculty portal routes under /faculty.
- The /faculty prefix is shared by faculty_auth_bp and faculty_bp, but the route paths do not collide.
- Blueprints keep app.py short because each feature area registers itself as a package of routes.

### ORM pattern

- Instead of writing SQL in route functions, the code uses Student.query, Module.query, and db.session.
- Each model class maps to one table through __tablename__.
- Each db.Column maps to a database column.
- Each db.ForeignKey defines a relationship to another table.
- Each db.relationship gives Python navigation across related rows.
- db.session.add stages inserts.
- db.session.delete stages deletes.
- db.session.commit persists changes.
- query.filter_by is used for simple equality filters.
- query.filter is used for more custom comparisons such as Meeting.schedule >= datetime.utcnow().

### Template inheritance pattern

- Student pages extend templates/base.html.
- Faculty pages extend templates/faculty/base_faculty.html.
- The base templates define repeated layout: sidebar, topbar, theme loading, notifications, and content area.
- Child templates fill only the content block.
- This prevents every page from duplicating the same navigation HTML.
- Jinja url_for keeps links synchronized with Flask endpoint names.
- Jinja conditions choose active nav items and empty states.
- Jinja loops render lists such as modules, assignments, submissions, announcements, and saved AI content.

### Service layer pattern

- NotificationService groups email, SMS, WhatsApp, and higher-level notification methods.
- Faculty routes call NotificationService.notify_new_assignment instead of manually sending every channel inline.
- The service checks credentials before making external calls.
- The service logs safe fallback messages so missing credentials do not break local demos.
- A future service layer could similarly isolate AI calls, file storage, analytics, or authorization policies.


---

## 5. Directory and File Structure

- This section explains every source file and important generated/runtime file in the inspected DBMS_UID_ETP directory.
- Line counts are from the current snapshot where files were readable.
- Secret files are described by purpose, not by value.


### Tree overview

```text
DBMS_UID_ETP/
  app.py
  config.py
  models.py
  requirements.txt
  app.yaml
  cloudbuild.yaml
  README.md
  GUIDE_GENERATION_PROMPT.md
  COMPLETE_BEGINNER_GUIDE.md
  test_app.py
  database/
    datasql.sql
    elearning_platform.sql
  scripts/
    init_db.py
    add_new_courses.py
  scratch/
    reset_passwords.py
  routes/
    __init__.py
    auth.py
    faculty_auth.py
    courses.py
    dashboard.py
    ai_services.py
    faculty.py
  services/
    __init__.py
    notifications.py
  static/
    css/akshara.css
    js/akshara.js
    img/
    uploads/videos/
    uploads/submissions/
  templates/
    base.html
    landing.html
    auth/
    courses/
    dashboard/
    faculty/
```

### File-by-file explanation

> Expand any file card to see its purpose, responsibilities, and editing risk.

<details>
<summary><strong><code>app.py</code></strong> - Main Flask entry point</summary>

- **Source snapshot line count:** 140
- **What it does:**
  - creates the Flask application object.
  - loads Config.
  - configures upload folders.
  - initializes SQLAlchemy and Flask-Login.
  - registers all blueprints.
  - creates tables lazily before the first request.
  - injects greetings and notifications into templates.
  - routes the public home page.
  - marks notifications as read.
  - returns developer traceback HTML for unhandled exceptions.
- **Beginner reading advice:** open app.py only after you know which workflow needs it.
- **Change risk:** edits to app.py should be tested through the route, template, or command that uses it.
- **Connection point:** app.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>config.py</code></strong> - Configuration module</summary>

- **Source snapshot line count:** 14
- **What it does:**
  - loads .env from the project root.
  - defines SECRET_KEY.
  - chooses DATABASE_URL when present.
  - falls back to local SQLite app.db.
  - disables SQLAlchemy modification tracking.
- **Beginner reading advice:** open config.py only after you know which workflow needs it.
- **Change risk:** edits to config.py should be tested through the route, template, or command that uses it.
- **Connection point:** config.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>models.py</code></strong> - SQLAlchemy ORM model definitions</summary>

- **Source snapshot line count:** 162
- **What it does:**
  - declares the shared db object.
  - maps Python classes to database tables.
  - defines student and faculty user objects.
  - defines learning content tables.
  - defines assignment and submission tables.
  - defines live meeting and announcement tables.
  - stores saved AI outputs as JSON text.
  - stores in-app notifications.
  - stores faculty assistant chat history.
- **Beginner reading advice:** open models.py only after you know which workflow needs it.
- **Change risk:** edits to models.py should be tested through the route, template, or command that uses it.
- **Connection point:** models.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>requirements.txt</code></strong> - Python dependency list</summary>

- **Source snapshot line count:** 12
- **What it does:**
  - pins Flask family packages.
  - adds MySQL support through PyMySQL.
  - adds HTTP requests support.
  - adds timezone support through pytz.
  - adds Groq SDK.
  - adds YouTube transcript extraction.
  - adds Twilio SMS support.
  - adds Gunicorn for App Engine.
  - adds dotenv for local configuration.
  - adds cryptography needed by some MySQL setups.
- **Beginner reading advice:** open requirements.txt only after you know which workflow needs it.
- **Change risk:** edits to requirements.txt should be tested through the route, template, or command that uses it.
- **Connection point:** requirements.txt is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>app.yaml</code></strong> - Google App Engine deployment descriptor</summary>

- **Source snapshot line count:** 16
- **What it does:**
  - declares Python 3.11 runtime.
  - starts Gunicorn with two workers.
  - sets timeout to 120 seconds.
  - declares environment variables for production.
  - configures a Cloud SQL instance binding.
  - currently contains literal secret-like values that should be moved to a safer secret store.
- **Beginner reading advice:** open app.yaml only after you know which workflow needs it.
- **Change risk:** edits to app.yaml should be tested through the route, template, or command that uses it.
- **Connection point:** app.yaml is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>cloudbuild.yaml</code></strong> - Cloud Build deploy pipeline</summary>

- **Source snapshot line count:** 9
- **What it does:**
  - runs the Google Cloud SDK builder.
  - executes gcloud app deploy app.yaml.
  - sets a generous build timeout.
  - sends logs to Cloud Logging only.
- **Beginner reading advice:** open cloudbuild.yaml only after you know which workflow needs it.
- **Change risk:** edits to cloudbuild.yaml should be tested through the route, template, or command that uses it.
- **Connection point:** cloudbuild.yaml is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>README.md</code></strong> - Short project landing document</summary>

- **Source snapshot line count:** 72
- **What it does:**
  - summarizes the platform.
  - lists production-ready features.
  - describes the high-level architecture.
  - points developers toward setup and deployment.
  - links to this complete beginner guide.
- **Beginner reading advice:** open README.md only after you know which workflow needs it.
- **Change risk:** edits to README.md should be tested through the route, template, or command that uses it.
- **Connection point:** README.md is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>GUIDE_GENERATION_PROMPT.md</code></strong> - Generation instruction file</summary>

- **Source snapshot line count:** 234
- **What it does:**
  - contains the requested guide scope.
  - defines the expected sections.
  - lists project context.
  - requests beginner-friendly exhaustive documentation.
  - asks the guide to be written to COMPLETE_BEGINNER_GUIDE.md.
- **Beginner reading advice:** open GUIDE_GENERATION_PROMPT.md only after you know which workflow needs it.
- **Change risk:** edits to GUIDE_GENERATION_PROMPT.md should be tested through the route, template, or command that uses it.
- **Connection point:** GUIDE_GENERATION_PROMPT.md is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>COMPLETE_BEGINNER_GUIDE.md</code></strong> - Generated beginner guide</summary>

- **Source snapshot line count after polish:** 7041
- **What it does:**
  - this file.
  - contains the long-form explanation.
  - should be regenerated when the app changes significantly.
  - is not application runtime code.
- **Beginner reading advice:** open COMPLETE_BEGINNER_GUIDE.md only after you know which workflow needs it.
- **Change risk:** edits to COMPLETE_BEGINNER_GUIDE.md should be tested through the route, template, or command that uses it.
- **Connection point:** COMPLETE_BEGINNER_GUIDE.md is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>.env</code></strong> - Local environment file</summary>

- **What it does:**
  - stores local secrets and connection strings.
  - is loaded by config.py and ai_services.py.
  - is ignored by git.
  - must never be pasted into public documentation.
  - contains keys such as SECRET_KEY, GROQ_API_KEY, DATABASE_URL, and Periskope fields.
- **Beginner reading advice:** open .env only after you know which workflow needs it.
- **Change risk:** edits to .env should be tested through the route, template, or command that uses it.
- **Connection point:** .env is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>.gitignore</code></strong> - Git ignore rules</summary>

- **What it does:**
  - ignores virtual environments.
  - ignores Python cache files.
  - ignores operating system files.
  - ignores SQLite database files.
  - ignores runtime uploads.
  - ignores .env.
- **Beginner reading advice:** open .gitignore only after you know which workflow needs it.
- **Change risk:** edits to .gitignore should be tested through the route, template, or command that uses it.
- **Connection point:** .gitignore is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>.gcloudignore</code></strong> - Google Cloud deployment ignore rules</summary>

- **What it does:**
  - excludes .git metadata.
  - excludes .gitignore.
  - excludes Python cache folders.
  - prevents selected local-only files from being uploaded by gcloud.
- **Beginner reading advice:** open .gcloudignore only after you know which workflow needs it.
- **Change risk:** edits to .gcloudignore should be tested through the route, template, or command that uses it.
- **Connection point:** .gcloudignore is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>app.db</code></strong> - Local SQLite database file</summary>

- **What it does:**
  - created for local development when DATABASE_URL is absent.
  - stores the same ORM tables locally.
  - is ignored by git.
  - is useful for quick demos.
  - is not the production Cloud SQL database.
- **Beginner reading advice:** open app.db only after you know which workflow needs it.
- **Change risk:** edits to app.db should be tested through the route, template, or command that uses it.
- **Connection point:** app.db is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>instance/app.db</code></strong> - Alternate local SQLite database location</summary>

- **What it does:**
  - may appear when Flask or SQLAlchemy resolves instance-relative storage.
  - is local runtime state.
  - should not be deployed as source code.
  - can be deleted and recreated if local data can be lost.
- **Beginner reading advice:** open instance/app.db only after you know which workflow needs it.
- **Change risk:** edits to instance/app.db should be tested through the route, template, or command that uses it.
- **Connection point:** instance/app.db is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>test_app.py</code></strong> - Early test scaffold</summary>

- **Source snapshot line count:** 15
- **What it does:**
  - imports the Flask app and models.
  - tries to locate or create a test student.
  - opens an app context.
  - contains comments about Flask test client login.
  - is not yet a complete automated test suite.
- **Beginner reading advice:** open test_app.py only after you know which workflow needs it.
- **Change risk:** edits to test_app.py should be tested through the route, template, or command that uses it.
- **Connection point:** test_app.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>database/datasql.sql</code></strong> - Legacy simple SQL schema</summary>

- **Source snapshot line count:** 46
- **What it does:**
  - creates an older elearning database.
  - defines users, courses, lessons, and enrollments.
  - seeds two sample courses.
  - does not match the current SQLAlchemy ORM.
  - is useful as a historical beginner schema example.
- **Beginner reading advice:** open database/datasql.sql only after you know which workflow needs it.
- **Change risk:** edits to database/datasql.sql should be tested through the route, template, or command that uses it.
- **Connection point:** database/datasql.sql is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>database/elearning_platform.sql</code></strong> - Production-style MySQL schema and seed data</summary>

- **Source snapshot line count:** 186
- **What it does:**
  - creates elearning_platform database.
  - defines core student, faculty, module, progress, assignment, submission, meeting, announcement, and saved AI tables.
  - adds indexes on student email, faculty email, and module category.
  - seeds DBMS, HTML, and Java modules.
  - does not include the later ORM-only Notification and FacultyChatHistory tables.
- **Beginner reading advice:** open database/elearning_platform.sql only after you know which workflow needs it.
- **Change risk:** edits to database/elearning_platform.sql should be tested through the route, template, or command that uses it.
- **Connection point:** database/elearning_platform.sql is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>scripts/init_db.py</code></strong> - Database initialization and seed script</summary>

- **Source snapshot line count:** 97
- **What it does:**
  - imports the configured app.
  - can create a MySQL database if the URL is MySQL-like.
  - calls db.create_all inside app context.
  - seeds dummy modules.
  - creates a test student.
  - skips seeding when modules already exist.
- **Beginner reading advice:** open scripts/init_db.py only after you know which workflow needs it.
- **Change risk:** edits to scripts/init_db.py should be tested through the route, template, or command that uses it.
- **Connection point:** scripts/init_db.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>scripts/add_new_courses.py</code></strong> - Additional course seed script</summary>

- **Source snapshot line count:** 47
- **What it does:**
  - adds HTML, Java, and DBMS modules.
  - uses app context.
  - checks by title to avoid duplicates.
  - commits new modules to the configured database.
- **Beginner reading advice:** open scripts/add_new_courses.py only after you know which workflow needs it.
- **Change risk:** edits to scripts/add_new_courses.py should be tested through the route, template, or command that uses it.
- **Connection point:** scripts/add_new_courses.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>scratch/reset_passwords.py</code></strong> - Administrative scratch script</summary>

- **Source snapshot line count:** 26
- **What it does:**
  - adds the project root to sys.path.
  - imports app, db, Student, and Faculty.
  - sets every student and faculty password to password123.
  - is useful only for local demos or emergency resets.
  - must be handled carefully because it changes all account credentials.
- **Beginner reading advice:** open scratch/reset_passwords.py only after you know which workflow needs it.
- **Change risk:** edits to scratch/reset_passwords.py should be tested through the route, template, or command that uses it.
- **Connection point:** scratch/reset_passwords.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>routes/__init__.py</code></strong> - Routes package marker</summary>

- **What it does:**
  - makes routes a Python package.
  - contains no runtime logic.
  - allows imports such as routes.auth.
- **Beginner reading advice:** open routes/__init__.py only after you know which workflow needs it.
- **Change risk:** edits to routes/__init__.py should be tested through the route, template, or command that uses it.
- **Connection point:** routes/__init__.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>routes/auth.py</code></strong> - Student authentication blueprint</summary>

- **Source snapshot line count:** 52
- **What it does:**
  - defines auth_bp.
  - serves student login.
  - serves student registration.
  - hashes passwords with pbkdf2 sha256.
  - checks passwords on login.
  - logs students in with remember=True.
  - logs users out.
- **Beginner reading advice:** open routes/auth.py only after you know which workflow needs it.
- **Change risk:** edits to routes/auth.py should be tested through the route, template, or command that uses it.
- **Connection point:** routes/auth.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>routes/faculty_auth.py</code></strong> - Faculty authentication blueprint</summary>

- **Source snapshot line count:** 54
- **What it does:**
  - defines faculty_auth_bp.
  - serves faculty login.
  - serves faculty registration.
  - stores faculty specialization.
  - hashes faculty passwords.
  - logs faculty users in and out.
- **Beginner reading advice:** open routes/faculty_auth.py only after you know which workflow needs it.
- **Change risk:** edits to routes/faculty_auth.py should be tested through the route, template, or command that uses it.
- **Connection point:** routes/faculty_auth.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>routes/courses.py</code></strong> - Student course catalog and module progress blueprint</summary>

- **Source snapshot line count:** 62
- **What it does:**
  - extracts YouTube IDs from URLs.
  - groups modules by category.
  - loads student progress.
  - renders the course catalog.
  - renders a single module view.
  - updates progress from browser fetch calls.
- **Beginner reading advice:** open routes/courses.py only after you know which workflow needs it.
- **Change risk:** edits to routes/courses.py should be tested through the route, template, or command that uses it.
- **Connection point:** routes/courses.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>routes/dashboard.py</code></strong> - Student dashboard blueprint</summary>

- **Source snapshot line count:** 124
- **What it does:**
  - renders student dashboard metrics.
  - renders a learning plan.
  - renders schedule and meetings.
  - renders AI tools with saved AI content.
  - renders assignments and submissions.
  - renders announcements.
  - edits student profile.
  - handles assignment file upload.
- **Beginner reading advice:** open routes/dashboard.py only after you know which workflow needs it.
- **Change risk:** edits to routes/dashboard.py should be tested through the route, template, or command that uses it.
- **Connection point:** routes/dashboard.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>routes/ai_services.py</code></strong> - AI API blueprint</summary>

- **Source snapshot line count:** 324
- **What it does:**
  - loads Groq API key.
  - initializes Groq client.
  - loads YouTubeTranscriptApi when installed.
  - wraps model calls in ai_generate.
  - formats friendly API errors.
  - summarizes lectures.
  - answers course chatbot questions.
  - generates notes.
  - generates schedules.
  - generates and saves quizzes, flashcards, and mind maps.
- **Beginner reading advice:** open routes/ai_services.py only after you know which workflow needs it.
- **Change risk:** edits to routes/ai_services.py should be tested through the route, template, or command that uses it.
- **Connection point:** routes/ai_services.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>routes/faculty.py</code></strong> - Faculty portal blueprint</summary>

- **Source snapshot line count:** 395
- **What it does:**
  - defines faculty_required decorator.
  - renders faculty dashboard.
  - implements module CRUD.
  - creates assignments and notifies students.
  - views and grades submissions.
  - creates and deletes live meetings.
  - builds student analytics.
  - posts announcements.
  - edits faculty profiles.
  - implements the faculty AI assistant with chat history.
- **Beginner reading advice:** open routes/faculty.py only after you know which workflow needs it.
- **Change risk:** edits to routes/faculty.py should be tested through the route, template, or command that uses it.
- **Connection point:** routes/faculty.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>services/__init__.py</code></strong> - Services package marker</summary>

- **Source snapshot line count:** 2
- **What it does:**
  - makes services a Python package.
  - contains no application logic.
  - supports importing services.notifications.
- **Beginner reading advice:** open services/__init__.py only after you know which workflow needs it.
- **Change risk:** edits to services/__init__.py should be tested through the route, template, or command that uses it.
- **Connection point:** services/__init__.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>services/notifications.py</code></strong> - Notification integration service</summary>

- **Source snapshot line count:** 150
- **What it does:**
  - sets up a logging fallback.
  - sends email through Gmail SMTP.
  - sends SMS through Twilio.
  - sends WhatsApp through Periskope.
  - normalizes Indian phone numbers.
  - logs safe fallback messages when credentials are missing.
  - bundles assignment, announcement, and meeting notification flows.
- **Beginner reading advice:** open services/notifications.py only after you know which workflow needs it.
- **Change risk:** edits to services/notifications.py should be tested through the route, template, or command that uses it.
- **Connection point:** services/notifications.py is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>static/css/akshara.css</code></strong> - Main Akshara visual system stylesheet</summary>

- **Source snapshot line count:** 347
- **What it does:**
  - defines dark and light theme CSS variables.
  - sets fonts and base layout.
  - styles sidebar, topbar, cards, buttons, course cards, toast messages, auth pages, notification dropdown, and utility classes.
  - uses green and orange brand accents.
  - supports responsive grids.
- **Beginner reading advice:** open static/css/akshara.css only after you know which workflow needs it.
- **Change risk:** edits to static/css/akshara.css should be tested through the route, template, or command that uses it.
- **Connection point:** static/css/akshara.css is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>static/js/akshara.js</code></strong> - Shared browser behavior script</summary>

- **Source snapshot line count:** 129
- **What it does:**
  - creates toast notifications.
  - animates custom cursor and cursor ring.
  - observes DOM changes to attach cursor events.
  - toggles notification dropdown.
  - marks notifications as read through fetch.
  - toggles light and dark theme through localStorage.
- **Beginner reading advice:** open static/js/akshara.js only after you know which workflow needs it.
- **Change risk:** edits to static/js/akshara.js should be tested through the route, template, or command that uses it.
- **Connection point:** static/js/akshara.js is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>static/img/</code></strong> - Static image directory</summary>

- **What it does:**
  - currently empty.
  - reserved for future images or icons.
  - served by Flask through the static folder.
- **Beginner reading advice:** open static/img/ only after you know which workflow needs it.
- **Change risk:** edits to static/img/ should be tested through the route, template, or command that uses it.
- **Connection point:** static/img/ is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>static/uploads/</code></strong> - Runtime upload directory</summary>

- **What it does:**
  - contains videos and submissions subdirectories.
  - is ignored by git.
  - is used by assignment file submission.
  - may fall back to /tmp/uploads on App Engine because source filesystem can be read-only.
- **Beginner reading advice:** open static/uploads/ only after you know which workflow needs it.
- **Change risk:** edits to static/uploads/ should be tested through the route, template, or command that uses it.
- **Connection point:** static/uploads/ is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/base.html</code></strong> - Student base template</summary>

- **Source snapshot line count:** 155
- **What it does:**
  - loads Tailwind CDN, Lucide, Chart.js, Google fonts, Akshara CSS, and shared JS.
  - applies saved light theme early.
  - renders student sidebar.
  - renders topbar greeting and notification dropdown.
  - contains the main Jinja content block.
- **Beginner reading advice:** open templates/base.html only after you know which workflow needs it.
- **Change risk:** edits to templates/base.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/base.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/landing.html</code></strong> - Public landing page</summary>

- **Source snapshot line count:** 181
- **What it does:**
  - renders public navigation.
  - offers student and faculty login/register dropdowns.
  - shows a hero section.
  - shows feature cards for AI, dashboard, assistant, and learning paths.
- **Beginner reading advice:** open templates/landing.html only after you know which workflow needs it.
- **Change risk:** edits to templates/landing.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/landing.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/auth/login.html</code></strong> - Student login template</summary>

- **Source snapshot line count:** 58
- **What it does:**
  - posts credentials to auth.login.
  - shows flash errors.
  - links to registration and faculty login.
  - uses shared Akshara auth styling.
- **Beginner reading advice:** open templates/auth/login.html only after you know which workflow needs it.
- **Change risk:** edits to templates/auth/login.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/auth/login.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/auth/register.html</code></strong> - Student registration template</summary>

- **Source snapshot line count:** 65
- **What it does:**
  - posts name, email, phone, and password to auth.register.
  - links back to student login.
  - uses shared Akshara auth styling.
- **Beginner reading advice:** open templates/auth/register.html only after you know which workflow needs it.
- **Change risk:** edits to templates/auth/register.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/auth/register.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/courses/catalog.html</code></strong> - Student course catalog template</summary>

- **Source snapshot line count:** 87
- **What it does:**
  - loops through grouped modules.
  - renders course cards by category.
  - shows progress status based on Progress rows.
  - animates progress fills.
  - links to module_view.
- **Beginner reading advice:** open templates/courses/catalog.html only after you know which workflow needs it.
- **Change risk:** edits to templates/courses/catalog.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/courses/catalog.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/courses/module_view.html</code></strong> - Student module learning template</summary>

- **Source snapshot line count:** 279
- **What it does:**
  - embeds YouTube video.
  - shows module metadata.
  - marks started or completed via fetch.
  - calls AI summary endpoint.
  - calls AI notes endpoint.
  - implements course tutor chatbot UI.
  - uses module-specific CSS and JS.
- **Beginner reading advice:** open templates/courses/module_view.html only after you know which workflow needs it.
- **Change risk:** edits to templates/courses/module_view.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/courses/module_view.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/dashboard/student_dashboard.html</code></strong> - Student dashboard template</summary>

- **Source snapshot line count:** 149
- **What it does:**
  - shows real progress metrics.
  - shows quick action cards.
  - links to catalog, plan, schedule, and tools.
  - shows recent announcements.
- **Beginner reading advice:** open templates/dashboard/student_dashboard.html only after you know which workflow needs it.
- **Change risk:** edits to templates/dashboard/student_dashboard.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/dashboard/student_dashboard.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/dashboard/course_plan.html</code></strong> - Student learning path template</summary>

- **Source snapshot line count:** 55
- **What it does:**
  - shows recommended modules.
  - displays progress state.
  - links students into modules.
  - uses fallback empty state.
- **Beginner reading advice:** open templates/dashboard/course_plan.html only after you know which workflow needs it.
- **Change risk:** edits to templates/dashboard/course_plan.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/dashboard/course_plan.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/dashboard/schedule.html</code></strong> - Student progress and schedule template</summary>

- **Source snapshot line count:** 219
- **What it does:**
  - shows demo stats.
  - renders a randomized learning heatmap.
  - renders a browser calendar.
  - marks upcoming meeting days.
  - calls the AI schedule endpoint.
  - lists upcoming live classes.
- **Beginner reading advice:** open templates/dashboard/schedule.html only after you know which workflow needs it.
- **Change risk:** edits to templates/dashboard/schedule.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/dashboard/schedule.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/dashboard/tools.html</code></strong> - Student AI tools template</summary>

- **Source snapshot line count:** 452
- **What it does:**
  - implements tabs for quiz, flashcards, mind map, and saved content.
  - calls AI quiz endpoint.
  - auto-grades multiple choice answers.
  - calls AI flashcard endpoint.
  - renders flip cards.
  - calls AI mindmap endpoint.
  - draws mind map on canvas.
  - loads saved generated materials.
- **Beginner reading advice:** open templates/dashboard/tools.html only after you know which workflow needs it.
- **Change risk:** edits to templates/dashboard/tools.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/dashboard/tools.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/dashboard/assignments.html</code></strong> - Student assignments template</summary>

- **Source snapshot line count:** 80
- **What it does:**
  - lists all assignments.
  - shows due dates and status.
  - links submitted files.
  - shows grade and feedback.
  - posts multipart file uploads to submit_assignment.
- **Beginner reading advice:** open templates/dashboard/assignments.html only after you know which workflow needs it.
- **Change risk:** edits to templates/dashboard/assignments.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/dashboard/assignments.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/dashboard/announcements.html</code></strong> - Student announcements template</summary>

- **Source snapshot line count:** 36
- **What it does:**
  - lists announcements newest first.
  - shows faculty or platform author.
  - formats announcement dates and message text.
- **Beginner reading advice:** open templates/dashboard/announcements.html only after you know which workflow needs it.
- **Change risk:** edits to templates/dashboard/announcements.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/dashboard/announcements.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/dashboard/profile.html</code></strong> - Student profile template</summary>

- **Source snapshot line count:** 50
- **What it does:**
  - shows current name, email, and phone.
  - posts profile changes to dashboard.profile.
  - uses shared form controls.
- **Beginner reading advice:** open templates/dashboard/profile.html only after you know which workflow needs it.
- **Change risk:** edits to templates/dashboard/profile.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/dashboard/profile.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/faculty/base_faculty.html</code></strong> - Faculty base template</summary>

- **Source snapshot line count:** 132
- **What it does:**
  - loads faculty layout CSS and JS.
  - renders faculty sidebar.
  - sets active navigation based on endpoint.
  - shows faculty identity and specialization.
  - renders topbar and notifications.
  - contains faculty content block.
- **Beginner reading advice:** open templates/faculty/base_faculty.html only after you know which workflow needs it.
- **Change risk:** edits to templates/faculty/base_faculty.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/faculty/base_faculty.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/faculty/login.html</code></strong> - Faculty login template</summary>

- **Source snapshot line count:** 44
- **What it does:**
  - posts credentials to faculty_auth.login.
  - links to faculty registration.
  - links back to student login.
- **Beginner reading advice:** open templates/faculty/login.html only after you know which workflow needs it.
- **Change risk:** edits to templates/faculty/login.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/faculty/login.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/faculty/register.html</code></strong> - Faculty registration template</summary>

- **Source snapshot line count:** 55
- **What it does:**
  - posts name, email, phone, password, and specialization.
  - creates faculty accounts.
  - links back to faculty login.
- **Beginner reading advice:** open templates/faculty/register.html only after you know which workflow needs it.
- **Change risk:** edits to templates/faculty/register.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/faculty/register.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/faculty/dashboard.html</code></strong> - Faculty dashboard template</summary>

- **Source snapshot line count:** 108
- **What it does:**
  - shows faculty stats.
  - shows modules, students, pending submissions, meetings, announcements.
  - links to create course, assignment, and meetings.
- **Beginner reading advice:** open templates/faculty/dashboard.html only after you know which workflow needs it.
- **Change risk:** edits to templates/faculty/dashboard.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/faculty/dashboard.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/faculty/courses.html</code></strong> - Faculty course list template</summary>

- **Source snapshot line count:** 40
- **What it does:**
  - lists modules owned by current faculty.
  - links to create and edit modules.
  - posts delete forms with confirm prompts.
- **Beginner reading advice:** open templates/faculty/courses.html only after you know which workflow needs it.
- **Change risk:** edits to templates/faculty/courses.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/faculty/courses.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/faculty/course_form.html</code></strong> - Faculty module form template</summary>

- **Source snapshot line count:** 43
- **What it does:**
  - serves both create and edit flows.
  - posts title, category, difficulty, duration, and YouTube URL.
  - uses Jinja conditional action URL.
- **Beginner reading advice:** open templates/faculty/course_form.html only after you know which workflow needs it.
- **Change risk:** edits to templates/faculty/course_form.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/faculty/course_form.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/faculty/assignments.html</code></strong> - Faculty assignment list template</summary>

- **Source snapshot line count:** 37
- **What it does:**
  - lists assignments owned by faculty.
  - shows due dates.
  - links to submissions per assignment.
  - links to create new assignment.
- **Beginner reading advice:** open templates/faculty/assignments.html only after you know which workflow needs it.
- **Change risk:** edits to templates/faculty/assignments.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/faculty/assignments.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/faculty/assignment_form.html</code></strong> - Faculty assignment creation template</summary>

- **Source snapshot line count:** 38
- **What it does:**
  - posts title, description, deadline, and module.
  - can be prefilled by assistant query parameters.
  - returns to assignment list on cancel.
- **Beginner reading advice:** open templates/faculty/assignment_form.html only after you know which workflow needs it.
- **Change risk:** edits to templates/faculty/assignment_form.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/faculty/assignment_form.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/faculty/submissions.html</code></strong> - Faculty submission grading template</summary>

- **Source snapshot line count:** 56
- **What it does:**
  - lists student submissions for one assignment.
  - links submitted files.
  - posts grade and feedback.
  - protects route through faculty_required.
- **Beginner reading advice:** open templates/faculty/submissions.html only after you know which workflow needs it.
- **Change risk:** edits to templates/faculty/submissions.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/faculty/submissions.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/faculty/meetings.html</code></strong> - Faculty live class template</summary>

- **Source snapshot line count:** 69
- **What it does:**
  - posts live meeting title, link, and schedule.
  - lists existing meetings.
  - links to join meetings.
  - posts deletion forms.
- **Beginner reading advice:** open templates/faculty/meetings.html only after you know which workflow needs it.
- **Change risk:** edits to templates/faculty/meetings.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/faculty/meetings.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/faculty/students.html</code></strong> - Faculty student analytics template</summary>

- **Source snapshot line count:** 147
- **What it does:**
  - shows KPI cards.
  - renders Chart.js doughnut chart for grade distribution.
  - renders Chart.js bar chart for module completions.
  - lists each student with progress and submissions.
- **Beginner reading advice:** open templates/faculty/students.html only after you know which workflow needs it.
- **Change risk:** edits to templates/faculty/students.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/faculty/students.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/faculty/announcements.html</code></strong> - Faculty announcements template</summary>

- **Source snapshot line count:** 47
- **What it does:**
  - posts announcement title and content.
  - optionally links announcements to modules.
  - lists previous announcements.
  - triggers notification flow in faculty route.
- **Beginner reading advice:** open templates/faculty/announcements.html only after you know which workflow needs it.
- **Change risk:** edits to templates/faculty/announcements.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/faculty/announcements.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/faculty/assistant.html</code></strong> - Faculty AI assistant template</summary>

- **Source snapshot line count:** 213
- **What it does:**
  - renders chat history.
  - loads marked.js for Markdown.
  - supports txt and csv attachment upload.
  - posts FormData to faculty.assistant.
  - renders assistant response.
  - can create an assignment from AI output.
- **Beginner reading advice:** open templates/faculty/assistant.html only after you know which workflow needs it.
- **Change risk:** edits to templates/faculty/assistant.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/faculty/assistant.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>templates/faculty/profile.html</code></strong> - Faculty profile template</summary>

- **Source snapshot line count:** 54
- **What it does:**
  - edits faculty name, email, phone, and specialization.
  - posts updates to faculty.profile.
  - uses shared form controls.
- **Beginner reading advice:** open templates/faculty/profile.html only after you know which workflow needs it.
- **Change risk:** edits to templates/faculty/profile.html should be tested through the route, template, or command that uses it.
- **Connection point:** templates/faculty/profile.html is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>.DS_Store files</code></strong> - macOS metadata files</summary>

- **What it does:**
  - not part of application behavior.
  - safe to ignore.
  - already covered by .gitignore.
  - should not be documented as source logic.
- **Beginner reading advice:** open .DS_Store files only after you know which workflow needs it.
- **Change risk:** edits to .DS_Store files should be tested through the route, template, or command that uses it.
- **Connection point:** .DS_Store files is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>__pycache__ directories</code></strong> - Python bytecode cache directories</summary>

- **What it does:**
  - created by Python imports.
  - not source code.
  - safe to delete.
  - ignored by git.
- **Beginner reading advice:** open __pycache__ directories only after you know which workflow needs it.
- **Change risk:** edits to __pycache__ directories should be tested through the route, template, or command that uses it.
- **Connection point:** __pycache__ directories is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>.venv/</code></strong> - Local virtual environment</summary>

- **What it does:**
  - contains installed packages for local development.
  - large local dependency folder.
  - not part of source code.
  - ignored by git and not deployed.
- **Beginner reading advice:** open .venv/ only after you know which workflow needs it.
- **Change risk:** edits to .venv/ should be tested through the route, template, or command that uses it.
- **Connection point:** .venv/ is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

<details>
<summary><strong><code>.git/</code></strong> - Git metadata directory</summary>

- **What it does:**
  - stores repository history.
  - not deployed to GCP.
  - do not edit manually for application behavior.
- **Beginner reading advice:** open .git/ only after you know which workflow needs it.
- **Change risk:** edits to .git/ should be tested through the route, template, or command that uses it.
- **Connection point:** .git/ is part of the full app because Flask, imports, templates, static serving, scripts, or deployment configuration reference it.

</details>

### Files that beginners should not treat as source logic

- .DS_Store is macOS Finder metadata.
- __pycache__ contains Python bytecode cache.
- .venv contains installed dependencies and should not be edited as app code.
- .git contains version-control internals.
- app.db and instance/app.db contain local data, not reusable source code.
- static/uploads contains runtime user files, not handwritten application code.


---

## 6. Environment Setup

- This section gives a beginner-friendly setup path for local development and a separate path for MySQL-style development.
- The project can run with SQLite locally when DATABASE_URL is missing.


### Local setup with SQLite

1. Open a terminal in /Volumes/PUJYA/DBMS_UID_ETP.
2. Create or activate a Python virtual environment.
3. Install dependencies with pip install -r requirements.txt.
4. Create a .env file if one does not exist.
5. Add SECRET_KEY and GROQ_API_KEY to .env if AI features should work.
6. Leave DATABASE_URL unset to use sqlite:///app.db.
7. Run python3 app.py for the Flask development server on port 5001.
8. Open http://127.0.0.1:5001/.
9. Register a student or faculty account.
10. Run scripts/init_db.py if you want seeded modules and a test student.

### Example local .env template without real values

```dotenv
SECRET_KEY=replace-with-long-random-string
GROQ_API_KEY=replace-with-groq-key
# Optional local MySQL or Cloud SQL-style URL:
# DATABASE_URL=mysql+pymysql://user:password@localhost:3306/elearning_platform
PERISKOPE_API_KEY=replace-if-using-whatsapp
PERISKOPE_SENDER_PHONE=replace-if-using-whatsapp
MAIL_USERNAME=replace-if-using-email
MAIL_PASSWORD=replace-if-using-email
TWILIO_ACCOUNT_SID=replace-if-using-sms
TWILIO_AUTH_TOKEN=replace-if-using-sms
TWILIO_PHONE_NUMBER=replace-if-using-sms
```

### Environment variables explained

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Flask session signing key. Use a long random value. |
| `DATABASE_URL` | SQLAlchemy database connection string. Missing value means local SQLite app.db. |
| `GROQ_API_KEY` | API key used by the Groq SDK. |
| `PERISKOPE_API_KEY` | Bearer token for Periskope WhatsApp messages. |
| `PERISKOPE_SENDER_PHONE` | Phone number used in the Periskope x-phone header. |
| `MAIL_USERNAME` | Optional Gmail SMTP username for email notifications. |
| `MAIL_PASSWORD` | Optional Gmail app password for email notifications. |
| `TWILIO_ACCOUNT_SID` | Optional Twilio account SID for SMS. |
| `TWILIO_AUTH_TOKEN` | Optional Twilio auth token for SMS. |
| `TWILIO_PHONE_NUMBER` | Optional sender phone number for Twilio SMS. |
| `GCP_PROJECT_ID` | Present in local .env as a future or alternative GCP AI config. |
| `GCP_REGION` | Present in local .env as a future or alternative GCP AI config. |
| `GCP_MODEL_NAME` | Present in local .env as a future or alternative GCP AI config. |

> Keep real values in local `.env` or secure production configuration. Do not commit real keys, tokens, passwords, or connection strings.

### MySQL setup path

1. Install and start MySQL locally or create a Cloud SQL MySQL instance.
2. Create a database named elearning_platform or let scripts/init_db.py try to create it for a simple MySQL URL.
3. Put a MySQL SQLAlchemy URL in DATABASE_URL.
4. Run python3 scripts/init_db.py to call db.create_all and seed sample modules.
5. Alternatively import database/elearning_platform.sql manually into MySQL.
6. Remember that elearning_platform.sql does not include Notification or FacultyChatHistory, so db.create_all is still useful for ORM parity.
7. Verify tables with a SQL client or by opening the app and checking pages.
8. Use the same DATABASE_URL for the app and scripts so they point to the same database.

### Common commands

```bash
cd /Volumes/PUJYA/DBMS_UID_ETP
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/init_db.py
python3 app.py
```

### Setup concepts

- A virtual environment isolates dependencies for this project.
- requirements.txt is the list of dependencies pip installs.
- .env is local configuration and should not be committed.
- SQLite is a single database file and easiest for beginners.
- MySQL is a server-based database and closer to production.
- Cloud SQL is managed MySQL on Google Cloud.
- App Engine expects a production server such as Gunicorn, not the Flask debug server.
- The uploads folder is created automatically in app.py when possible.
- On App Engine, app.py falls back to /tmp/uploads because source directories can be read-only.
- A missing Groq key does not prevent the whole app from running, but AI endpoints return friendly errors.


---

## 7. Database Layer

- The database layer is the heart of the DBMS portion of Akshara Academy.
- The ORM model file is models.py.
- The production-style SQL file is database/elearning_platform.sql.
- The local fallback database is app.db or instance/app.db depending on configuration and runtime behavior.


### Entity relationship overview

```mermaid
erDiagram
  STUDENT ||--o{ PROGRESS : tracks
  STUDENT ||--o{ SUBMISSION : submits
  STUDENT ||--o{ SAVED_QUIZ : saves
  STUDENT ||--o{ SAVED_FLASHCARD : saves
  STUDENT ||--o{ SAVED_MINDMAP : saves
  FACULTY ||--o{ MODULE : creates
  FACULTY ||--o{ ASSIGNMENT : posts
  FACULTY ||--o{ MEETING : schedules
  FACULTY ||--o{ ANNOUNCEMENT : publishes
  FACULTY ||--o{ FACULTY_CHAT_HISTORY : owns
  MODULE ||--o{ PROGRESS : has
  MODULE ||--o{ ASSIGNMENT : contains
  MODULE ||--o{ MEETING : relates_to
  MODULE ||--o{ ANNOUNCEMENT : relates_to
  ASSIGNMENT ||--o{ SUBMISSION : receives
  NOTIFICATION }o--|| STUDENT : logical_user
  NOTIFICATION }o--|| FACULTY : logical_user
```

### Model-by-model database explanation

> Each model card maps one Python class to its database table and beginner mental model.

<details>
<summary><strong><code>Student</code></strong> -> <code>STUDENT</code></summary>

| Field | Value |
| --- | --- |
| Table | `STUDENT` |
| Primary key | `student_id` |

**Columns**

- student_id integer primary key.
- name string required.
- email unique string required.
- phone optional string.
- password_hash required string.
- created_at datetime default utcnow.

**Relationships**

- progress dynamic one-to-many to Progress.
- submissions dynamic one-to-many to Submission.

**Behavior notes**

- inherits UserMixin.
- get_id returns s:{student_id}.
- represents a learner account.
- used by student login and student dashboard routes.

**Beginner checkpoints**

- Beginner SQL idea: one row in STUDENT becomes one Student Python object when loaded by SQLAlchemy.
- Beginner ORM idea: Student.query starts a query against STUDENT.
- Beginner safety idea: validate user input before assigning values to Student fields.
- Testing idea: create, read, update, and delete at least one Student row in a local database before relying on production behavior.

</details>

<details>
<summary><strong><code>Faculty</code></strong> -> <code>FACULTY</code></summary>

| Field | Value |
| --- | --- |
| Table | `FACULTY` |
| Primary key | `faculty_id` |

**Columns**

- faculty_id integer primary key.
- name string required.
- email unique string required.
- phone optional string.
- password_hash required string.
- specialization optional string.
- created_at datetime default utcnow.

**Relationships**

- modules dynamic one-to-many to Module.
- assignments dynamic one-to-many to Assignment.
- meetings dynamic one-to-many to Meeting.
- announcements dynamic one-to-many to Announcement.

**Behavior notes**

- inherits UserMixin.
- get_id returns f:{faculty_id}.
- represents a teacher account.
- used by faculty portal routes.

**Beginner checkpoints**

- Beginner SQL idea: one row in FACULTY becomes one Faculty Python object when loaded by SQLAlchemy.
- Beginner ORM idea: Faculty.query starts a query against FACULTY.
- Beginner safety idea: validate user input before assigning values to Faculty fields.
- Testing idea: create, read, update, and delete at least one Faculty row in a local database before relying on production behavior.

</details>

<details>
<summary><strong><code>Module</code></strong> -> <code>MODULE</code></summary>

| Field | Value |
| --- | --- |
| Table | `MODULE` |
| Primary key | `module_id` |

**Columns**

- module_id integer primary key.
- faculty_id foreign key to FACULTY with SET NULL.
- title string required.
- category string required.
- difficulty string.
- duration_minutes integer.
- youtube_url string required.
- transcript text optional.
- created_at datetime default utcnow.

**Relationships**

- progress dynamic one-to-many to Progress.
- assignments dynamic one-to-many to Assignment.
- meetings dynamic one-to-many to Meeting.
- faculty backref from Faculty.

**Behavior notes**

- core learning unit.
- catalog groups modules by category.
- module_view embeds YouTube URL.
- AI services use module title and category for prompts.

**Beginner checkpoints**

- Beginner SQL idea: one row in MODULE becomes one Module Python object when loaded by SQLAlchemy.
- Beginner ORM idea: Module.query starts a query against MODULE.
- Beginner safety idea: validate user input before assigning values to Module fields.
- Testing idea: create, read, update, and delete at least one Module row in a local database before relying on production behavior.

</details>

<details>
<summary><strong><code>Progress</code></strong> -> <code>PROGRESS</code></summary>

| Field | Value |
| --- | --- |
| Table | `PROGRESS` |
| Primary key | `progress_id` |

**Columns**

- progress_id integer primary key.
- student_id foreign key to STUDENT with CASCADE.
- module_id foreign key to MODULE with CASCADE.
- status string default started.
- started_on datetime default utcnow.
- completed_on nullable datetime.

**Relationships**

- student backref.
- module backref.

**Behavior notes**

- tracks per-student module progress.
- status is currently started or completed.
- catalog converts rows to a module_id to status dictionary.
- completed_on is set when status becomes completed.

**Beginner checkpoints**

- Beginner SQL idea: one row in PROGRESS becomes one Progress Python object when loaded by SQLAlchemy.
- Beginner ORM idea: Progress.query starts a query against PROGRESS.
- Beginner safety idea: validate user input before assigning values to Progress fields.
- Testing idea: create, read, update, and delete at least one Progress row in a local database before relying on production behavior.

</details>

<details>
<summary><strong><code>Assignment</code></strong> -> <code>ASSIGNMENT</code></summary>

| Field | Value |
| --- | --- |
| Table | `ASSIGNMENT` |
| Primary key | `assignment_id` |

**Columns**

- assignment_id integer primary key.
- module_id foreign key to MODULE with CASCADE.
- faculty_id foreign key to FACULTY with SET NULL.
- title string.
- description text.
- due_date date.
- created_at datetime default utcnow.

**Relationships**

- submissions dynamic one-to-many to Submission.
- module backref.
- faculty backref.

**Behavior notes**

- created by faculty.
- visible to all students in current implementation.
- notifications are sent after creation.
- due_date stores only date even though form accepts datetime-local.

**Beginner checkpoints**

- Beginner SQL idea: one row in ASSIGNMENT becomes one Assignment Python object when loaded by SQLAlchemy.
- Beginner ORM idea: Assignment.query starts a query against ASSIGNMENT.
- Beginner safety idea: validate user input before assigning values to Assignment fields.
- Testing idea: create, read, update, and delete at least one Assignment row in a local database before relying on production behavior.

</details>

<details>
<summary><strong><code>Submission</code></strong> -> <code>SUBMISSION</code></summary>

| Field | Value |
| --- | --- |
| Table | `SUBMISSION` |
| Primary key | `submission_id` |

**Columns**

- submission_id integer primary key.
- assignment_id foreign key to ASSIGNMENT with CASCADE.
- student_id foreign key to STUDENT with CASCADE.
- file_url string.
- submitted_at datetime default utcnow.
- grade optional string.
- feedback optional text.

**Relationships**

- assignment backref.
- student backref.

**Behavior notes**

- created or updated when a student uploads work.
- file path points into static/uploads/submissions.
- faculty can grade and add feedback.
- student view shows submitted file and grade status.

**Beginner checkpoints**

- Beginner SQL idea: one row in SUBMISSION becomes one Submission Python object when loaded by SQLAlchemy.
- Beginner ORM idea: Submission.query starts a query against SUBMISSION.
- Beginner safety idea: validate user input before assigning values to Submission fields.
- Testing idea: create, read, update, and delete at least one Submission row in a local database before relying on production behavior.

</details>

<details>
<summary><strong><code>Meeting</code></strong> -> <code>MEETING</code></summary>

| Field | Value |
| --- | --- |
| Table | `MEETING` |
| Primary key | `meeting_id` |

**Columns**

- meeting_id integer primary key.
- faculty_id foreign key to FACULTY with SET NULL.
- module_id foreign key to MODULE with CASCADE.
- topic string.
- meeting_link string.
- schedule datetime.
- created_at datetime default utcnow.

**Relationships**

- faculty backref.
- module backref.

**Behavior notes**

- represents a live class.
- faculty can create and delete.
- students see upcoming meetings.
- notifications are created and external alerts are sent.

**Beginner checkpoints**

- Beginner SQL idea: one row in MEETING becomes one Meeting Python object when loaded by SQLAlchemy.
- Beginner ORM idea: Meeting.query starts a query against MEETING.
- Beginner safety idea: validate user input before assigning values to Meeting fields.
- Testing idea: create, read, update, and delete at least one Meeting row in a local database before relying on production behavior.

</details>

<details>
<summary><strong><code>Announcement</code></strong> -> <code>ANNOUNCEMENT</code></summary>

| Field | Value |
| --- | --- |
| Table | `ANNOUNCEMENT` |
| Primary key | `announcement_id` |

**Columns**

- announcement_id integer primary key.
- module_id foreign key to MODULE with CASCADE.
- faculty_id foreign key to FACULTY with SET NULL.
- title string.
- message text.
- created_at datetime default utcnow.

**Relationships**

- faculty backref.
- module foreign key.

**Behavior notes**

- faculty posts announcements.
- students see announcement feed.
- student dashboard shows recent announcements.
- in-app and external notifications are sent.

**Beginner checkpoints**

- Beginner SQL idea: one row in ANNOUNCEMENT becomes one Announcement Python object when loaded by SQLAlchemy.
- Beginner ORM idea: Announcement.query starts a query against ANNOUNCEMENT.
- Beginner safety idea: validate user input before assigning values to Announcement fields.
- Testing idea: create, read, update, and delete at least one Announcement row in a local database before relying on production behavior.

</details>

<details>
<summary><strong><code>SavedQuiz</code></strong> -> <code>SAVED_QUIZ</code></summary>

| Field | Value |
| --- | --- |
| Table | `SAVED_QUIZ` |
| Primary key | `id` |

**Columns**

- id integer primary key.
- student_id foreign key to STUDENT with CASCADE.
- module_id foreign key to MODULE with CASCADE nullable.
- topic string required.
- questions text required JSON.
- created_at datetime default utcnow.

**Relationships**

- student foreign key.
- module foreign key.

**Behavior notes**

- stores generated quiz JSON as text.
- created by AI quiz endpoint.
- loaded by tools page saved content tab.
- not normalized into individual question rows for simplicity.

**Beginner checkpoints**

- Beginner SQL idea: one row in SAVED_QUIZ becomes one SavedQuiz Python object when loaded by SQLAlchemy.
- Beginner ORM idea: SavedQuiz.query starts a query against SAVED_QUIZ.
- Beginner safety idea: validate user input before assigning values to SavedQuiz fields.
- Testing idea: create, read, update, and delete at least one SavedQuiz row in a local database before relying on production behavior.

</details>

<details>
<summary><strong><code>SavedFlashcard</code></strong> -> <code>SAVED_FLASHCARD</code></summary>

| Field | Value |
| --- | --- |
| Table | `SAVED_FLASHCARD` |
| Primary key | `id` |

**Columns**

- id integer primary key.
- student_id foreign key to STUDENT with CASCADE.
- module_id foreign key to MODULE with CASCADE nullable.
- topic string required.
- cards text required JSON.
- created_at datetime default utcnow.

**Relationships**

- student foreign key.
- module foreign key.

**Behavior notes**

- stores generated flashcard JSON as text.
- created by AI flashcards endpoint.
- loaded by tools page saved content tab.
- simple storage trades queryability for speed.

**Beginner checkpoints**

- Beginner SQL idea: one row in SAVED_FLASHCARD becomes one SavedFlashcard Python object when loaded by SQLAlchemy.
- Beginner ORM idea: SavedFlashcard.query starts a query against SAVED_FLASHCARD.
- Beginner safety idea: validate user input before assigning values to SavedFlashcard fields.
- Testing idea: create, read, update, and delete at least one SavedFlashcard row in a local database before relying on production behavior.

</details>

<details>
<summary><strong><code>SavedMindmap</code></strong> -> <code>SAVED_MINDMAP</code></summary>

| Field | Value |
| --- | --- |
| Table | `SAVED_MINDMAP` |
| Primary key | `id` |

**Columns**

- id integer primary key.
- student_id foreign key to STUDENT with CASCADE.
- module_id foreign key to MODULE with CASCADE nullable.
- topic string required.
- tree_data text required JSON.
- created_at datetime default utcnow.

**Relationships**

- student foreign key.
- module foreign key.

**Behavior notes**

- stores generated tree JSON as text.
- created by AI mindmap endpoint.
- rendered on canvas when loaded.
- tree is limited by prompt to two levels.

**Beginner checkpoints**

- Beginner SQL idea: one row in SAVED_MINDMAP becomes one SavedMindmap Python object when loaded by SQLAlchemy.
- Beginner ORM idea: SavedMindmap.query starts a query against SAVED_MINDMAP.
- Beginner safety idea: validate user input before assigning values to SavedMindmap fields.
- Testing idea: create, read, update, and delete at least one SavedMindmap row in a local database before relying on production behavior.

</details>

<details>
<summary><strong><code>Notification</code></strong> -> <code>NOTIFICATION</code></summary>

| Field | Value |
| --- | --- |
| Table | `NOTIFICATION` |
| Primary key | `id` |

**Columns**

- id integer primary key.
- user_id integer required.
- user_role string default student.
- title string required.
- message text required.
- link optional string.
- is_read boolean default false.
- created_at datetime default utcnow.

**Relationships**

- logical relationship to Student or Faculty through user_id and user_role.

**Behavior notes**

- not present in elearning_platform.sql but created by db.create_all.
- used by context processor.
- displayed in notification dropdown.
- mark-as-read endpoint updates is_read.

**Beginner checkpoints**

- Beginner SQL idea: one row in NOTIFICATION becomes one Notification Python object when loaded by SQLAlchemy.
- Beginner ORM idea: Notification.query starts a query against NOTIFICATION.
- Beginner safety idea: validate user input before assigning values to Notification fields.
- Testing idea: create, read, update, and delete at least one Notification row in a local database before relying on production behavior.

</details>

<details>
<summary><strong><code>FacultyChatHistory</code></strong> -> <code>FACULTY_CHAT_HISTORY</code></summary>

| Field | Value |
| --- | --- |
| Table | `FACULTY_CHAT_HISTORY` |
| Primary key | `id` |

**Columns**

- id integer primary key.
- faculty_id foreign key to FACULTY with CASCADE.
- role string user or assistant.
- content text required.
- created_at datetime default utcnow.

**Relationships**

- faculty foreign key.

**Behavior notes**

- not present in elearning_platform.sql but created by db.create_all.
- stores conversation history for assistant.
- last 20 messages become Groq context.
- full history renders on GET assistant page.

**Beginner checkpoints**

- Beginner SQL idea: one row in FACULTY_CHAT_HISTORY becomes one FacultyChatHistory Python object when loaded by SQLAlchemy.
- Beginner ORM idea: FacultyChatHistory.query starts a query against FACULTY_CHAT_HISTORY.
- Beginner safety idea: validate user input before assigning values to FacultyChatHistory fields.
- Testing idea: create, read, update, and delete at least one FacultyChatHistory row in a local database before relying on production behavior.

</details>

### SQL file versus ORM file

- database/elearning_platform.sql creates the database and 11 tables for the main learning platform.
- models.py defines 13 SQLAlchemy classes.
- The extra ORM classes are Notification and FacultyChatHistory.
- app.py calls db.create_all lazily on first request, so ORM-defined missing tables can be created without manually editing SQL.
- For a production migration workflow, use a migration tool such as Flask-Migrate or Alembic instead of relying only on db.create_all.
- The SQL file also seeds 12 modules across DBMS, HTML, and Java.
- scripts/init_db.py seeds a different set of modules including Mathematics, Science, Programming, History, HTML, Java, and DBMS.
- Beginners should not assume every seed file inserts the same data.

### Database theory: keys

- A primary key uniquely identifies a row in a table.
- A foreign key points from one table to another table primary key.
- STUDENT.student_id is a primary key.
- PROGRESS.student_id is a foreign key to STUDENT.student_id.
- MODULE.module_id is a primary key.
- ASSIGNMENT.module_id is a foreign key to MODULE.module_id.
- Foreign keys preserve referential integrity.
- Referential integrity means the database should not point to rows that do not exist.
- ON DELETE CASCADE means delete child rows when the parent row is deleted.
- ON DELETE SET NULL means keep the child row but erase the parent reference.
- CASCADE is used where child data makes no sense without the parent, such as progress for a deleted student.
- SET NULL is used where historical content can still exist after a faculty account is removed.

### Database theory: normalization

- Normalization is the process of organizing data to reduce duplication and improve consistency.
- Student account details live in STUDENT, not copied into every progress row.
- Faculty details live in FACULTY, not copied into every module row.
- Progress connects students and modules instead of storing module names inside student rows.
- Submissions connect assignments and students instead of storing all submission details inside assignment rows.
- Announcements and meetings link back to faculty and optionally modules.
- Saved AI content stores JSON text because its internal structure is flexible and not queried deeply by SQL.
- A fully normalized quiz system could store each question and option in separate tables, but this project keeps generated AI output simple.
- The current design balances DBMS clarity with beginner implementation speed.
- If analytics on every quiz question became important, the saved quiz JSON could be normalized later.

### Database theory: ACID

- Atomicity means a transaction fully completes or fully rolls back.
- Consistency means committed data should obey rules such as unique emails and foreign keys.
- Isolation means concurrent transactions should not corrupt each other.
- Durability means committed data should remain stored even after process restart.
- db.session.commit is the point where pending ORM changes become a database transaction.
- If an error happens before commit, changes may never become durable.
- If a commit fails, the app should roll back the session in production-quality code.
- The current code commits directly in route functions, which is easy to understand but should be wrapped carefully for complex transactions.
- External API calls and DB commits should be ordered thoughtfully because an email cannot be rolled back like a database row.
- For example, create_assignment commits the assignment before sending notifications, so the assignment exists even if notification delivery fails.

### Database theory: indexes

- An index helps the database find rows faster.
- database/elearning_platform.sql creates idx_student_email on STUDENT(email).
- database/elearning_platform.sql creates idx_faculty_email on FACULTY(email).
- database/elearning_platform.sql creates idx_module_category on MODULE(category).
- Email indexes speed up login lookups.
- Category indexes speed up course catalog grouping or filtering.
- Indexes improve read speed but add cost to inserts and updates.
- A future index on PROGRESS(student_id, module_id) would help update_progress find one student-module row quickly.
- A future unique constraint on PROGRESS(student_id, module_id) would prevent duplicate progress rows.
- A future index on NOTIFICATION(user_id, user_role, is_read) would speed the topbar notification query.


---

## 8. Backend Deep Dive

- This section follows the Python backend file by file and function by function.
- The simplest beginner rule is: app.py wires the app together, models.py defines data, routes/*.py defines behavior, and services/*.py integrates outside services.


### app.py deep dive

- app.py imports Flask, redirect, url_for, render_template, Flask-Login helpers, datetime, Config, models, and blueprints.
- app = Flask(__name__) creates the application object.
- app.config.from_object(Config) loads values such as SECRET_KEY and SQLALCHEMY_DATABASE_URI.
- UPLOAD_FOLDER starts as static/uploads under the project root.
- The code tries to create videos and submissions upload subfolders.
- If local folder creation fails, the code switches UPLOAD_FOLDER to /tmp/uploads for App Engine compatibility.
- MAX_CONTENT_LENGTH is set to 200 MB.
- db.init_app(app) connects SQLAlchemy to this Flask app.
- LoginManager is created and initialized.
- login_manager.login_view is set to auth.login, so unauthenticated protected pages go to student login by default.
- load_user reads session IDs and decides whether to query Student or Faculty.
- Session IDs without a colon are treated as legacy student IDs.
- Six blueprints are registered with URL prefixes.
- ensure_tables calls db.create_all on the first real request.
- The lazy table creation avoids doing database work during Gunicorn import cold start.
- inject_globals calculates the greeting in Asia/Kolkata when pytz is available.
- inject_globals loads up to 10 unread notifications for the current user.
- index redirects authenticated faculty to faculty.dashboard.
- index redirects authenticated students to courses.catalog.
- index renders landing.html for visitors.
- mark_notification_read updates only notifications owned by the current user role.
- handle_exception logs tracebacks and returns developer-friendly HTML.
- The if __name__ == __main__ block runs the development server on port 5001.

### config.py deep dive

- basedir stores the absolute directory containing config.py.
- load_dotenv(os.path.join(basedir, .env)) explicitly loads local environment variables.
- Config.SECRET_KEY reads SECRET_KEY or falls back to you-will-never-guess.
- Config.SQLALCHEMY_DATABASE_URI reads DATABASE_URL or falls back to sqlite:///app.db.
- Config.SQLALCHEMY_TRACK_MODIFICATIONS = False disables an expensive event system most apps do not need.
- The configuration is intentionally small and beginner-readable.
- The fallback secret is convenient locally but should not be used in production.
- The fallback SQLite path makes the project work without MySQL.

### models.py deep dive

- Student: maps Python data and behavior to the STUDENT table.
- Student: primary key is student_id.
- Student: important columns include student_id, name, email, phone, password_hash, created_at.
- Student: relationship summary is progress dynamic one-to-many to Progress; submissions dynamic one-to-many to Submission.
- Student: beginner should find where route files call Student.query.
- Faculty: maps Python data and behavior to the FACULTY table.
- Faculty: primary key is faculty_id.
- Faculty: important columns include faculty_id, name, email, phone, password_hash, specialization, created_at.
- Faculty: relationship summary is modules dynamic one-to-many to Module; assignments dynamic one-to-many to Assignment; meetings dynamic one-to-many to Meeting; announcements dynamic one-to-many to Announcement.
- Faculty: beginner should find where route files call Faculty.query.
- Module: maps Python data and behavior to the MODULE table.
- Module: primary key is module_id.
- Module: important columns include module_id, faculty_id, title, category, difficulty, duration_minutes, youtube_url, transcript, created_at.
- Module: relationship summary is progress dynamic one-to-many to Progress; assignments dynamic one-to-many to Assignment; meetings dynamic one-to-many to Meeting; faculty backref from Faculty.
- Module: beginner should find where route files call Module.query.
- Progress: maps Python data and behavior to the PROGRESS table.
- Progress: primary key is progress_id.
- Progress: important columns include progress_id, student_id, module_id, status, started_on, completed_on.
- Progress: relationship summary is student backref; module backref.
- Progress: beginner should find where route files call Progress.query.
- Assignment: maps Python data and behavior to the ASSIGNMENT table.
- Assignment: primary key is assignment_id.
- Assignment: important columns include assignment_id, module_id, faculty_id, title, description, due_date, created_at.
- Assignment: relationship summary is submissions dynamic one-to-many to Submission; module backref; faculty backref.
- Assignment: beginner should find where route files call Assignment.query.
- Submission: maps Python data and behavior to the SUBMISSION table.
- Submission: primary key is submission_id.
- Submission: important columns include submission_id, assignment_id, student_id, file_url, submitted_at, grade, feedback.
- Submission: relationship summary is assignment backref; student backref.
- Submission: beginner should find where route files call Submission.query.
- Meeting: maps Python data and behavior to the MEETING table.
- Meeting: primary key is meeting_id.
- Meeting: important columns include meeting_id, faculty_id, module_id, topic, meeting_link, schedule, created_at.
- Meeting: relationship summary is faculty backref; module backref.
- Meeting: beginner should find where route files call Meeting.query.
- Announcement: maps Python data and behavior to the ANNOUNCEMENT table.
- Announcement: primary key is announcement_id.
- Announcement: important columns include announcement_id, module_id, faculty_id, title, message, created_at.
- Announcement: relationship summary is faculty backref; module foreign key.
- Announcement: beginner should find where route files call Announcement.query.
- SavedQuiz: maps Python data and behavior to the SAVED_QUIZ table.
- SavedQuiz: primary key is id.
- SavedQuiz: important columns include id, student_id, module_id, topic, questions, created_at.
- SavedQuiz: relationship summary is student foreign key; module foreign key.
- SavedQuiz: beginner should find where route files call SavedQuiz.query.
- SavedFlashcard: maps Python data and behavior to the SAVED_FLASHCARD table.
- SavedFlashcard: primary key is id.
- SavedFlashcard: important columns include id, student_id, module_id, topic, cards, created_at.
- SavedFlashcard: relationship summary is student foreign key; module foreign key.
- SavedFlashcard: beginner should find where route files call SavedFlashcard.query.
- SavedMindmap: maps Python data and behavior to the SAVED_MINDMAP table.
- SavedMindmap: primary key is id.
- SavedMindmap: important columns include id, student_id, module_id, topic, tree_data, created_at.
- SavedMindmap: relationship summary is student foreign key; module foreign key.
- SavedMindmap: beginner should find where route files call SavedMindmap.query.
- Notification: maps Python data and behavior to the NOTIFICATION table.
- Notification: primary key is id.
- Notification: important columns include id, user_id, user_role, title, message, link, is_read, created_at.
- Notification: relationship summary is logical relationship to Student or Faculty through user_id and user_role.
- Notification: beginner should find where route files call Notification.query.
- FacultyChatHistory: maps Python data and behavior to the FACULTY_CHAT_HISTORY table.
- FacultyChatHistory: primary key is id.
- FacultyChatHistory: important columns include id, faculty_id, role, content, created_at.
- FacultyChatHistory: relationship summary is faculty foreign key.
- FacultyChatHistory: beginner should find where route files call FacultyChatHistory.query.

### routes/auth.py function-by-function

- auth_bp = Blueprint(auth, __name__) creates the student auth route group.
- login handles GET by rendering auth/login.html.
- login handles POST by reading email and password from request.form.
- login searches Student by email.
- login checks password_hash with check_password_hash.
- login_user(student, remember=True) stores the student in the session.
- register handles GET by rendering auth/register.html.
- register handles POST by reading name, email, phone, and password.
- register prevents duplicate Student.email.
- register hashes the password with generate_password_hash.
- register adds and commits the new Student.
- logout calls logout_user and redirects to index.

### routes/faculty_auth.py function-by-function

- faculty_auth_bp = Blueprint(faculty_auth, __name__) creates the faculty auth route group.
- login handles GET by rendering faculty/login.html.
- login handles POST by reading email and password from request.form.
- login searches Faculty by email and checks password hash.
- login_user(faculty, remember=True) stores f:{id} in the session through Faculty.get_id.
- register reads specialization in addition to name, email, phone, and password.
- register checks duplicate Faculty.email.
- register hashes password and commits a Faculty row.
- logout clears the current session and redirects to index.

### routes/courses.py function-by-function

- get_youtube_id uses a regular expression to extract an 11-character YouTube ID.
- catalog blocks faculty users from the student catalog by redirecting them.
- catalog loads all Module rows.
- catalog groups modules into a Python dictionary by category.
- catalog loads current student Progress rows into a module_id to status dictionary.
- catalog renders courses/catalog.html.
- view_module blocks faculty users from student module view.
- view_module loads a Module or returns 404.
- view_module extracts the YouTube ID and renders courses/module_view.html.
- update_progress allows only student users.
- update_progress reads JSON module_id and status.
- update_progress creates a Progress row if missing.
- update_progress updates status if the row exists.
- update_progress sets completed_on when status is completed.
- update_progress commits and returns JSON success.

### routes/dashboard.py function-by-function

- student_dashboard counts completed and in-progress modules for the current student.
- student_dashboard loads the three most recent announcements.
- plan loads up to four recommended modules and maps current progress.
- schedule loads upcoming meetings where schedule is in the future.
- tools loads modules and all saved quiz, flashcard, and mindmap rows for the current student.
- assignments loads all assignments by due date and maps current student submissions by assignment_id.
- announcements loads all announcements newest first.
- profile GET renders the student profile page.
- profile POST updates current_user name, email, and phone.
- submit_assignment validates that a file was uploaded.
- submit_assignment creates a secure filename with student and assignment IDs.
- submit_assignment saves the file under uploads/submissions.
- submit_assignment updates an existing Submission or creates a new one.
- submit_assignment commits and redirects with a flash message.

### routes/ai_services.py function-by-function

- load_dotenv loads local AI and service credentials.
- Groq is imported inside a try block so the app can still import when the package is missing.
- client is created only when GROQ_API_KEY exists.
- YouTubeTranscriptApi is imported inside a try block so missing dependency does not crash import.
- friendly_error turns API exceptions into clean user-facing messages.
- get_youtube_id extracts an 11-character video ID from a URL.
- ai_generate sends one user message to Groq and returns response text.
- fmt is a light formatting helper but fmt_bold is the main helper used by endpoints.
- summarize_video loads module, attempts transcript fetch, builds a beginner summary prompt, calls AI, and returns summary HTML.
- chatbot validates query, builds a tutor prompt, calls AI, and returns answer HTML.
- generate_notes loads module, attempts transcript fetch, asks AI for HTML notes, and returns notes.
- generate_schedule reads current student progress, picks pending topics, asks AI for HTML schedule cards, and returns schedule_html.
- generate_quiz asks AI for exactly five MCQ JSON objects, parses JSON, saves it for authenticated students, and returns questions.
- generate_flashcards asks AI for exactly eight card JSON objects, parses JSON, saves it, and returns cards.
- generate_mindmap asks AI for a two-level JSON tree, parses JSON, saves it, and returns tree.

### routes/faculty.py function-by-function

- faculty_required wraps route functions with login_required and then checks current_user is a Faculty instance.
- dashboard loads modules owned by faculty, total student count, pending submissions, upcoming meetings, and recent announcements.
- courses lists the current faculty modules.
- create_course GET renders a blank course form.
- create_course POST creates a Module with faculty_id set to current faculty.
- edit_course loads a Module and checks ownership before allowing edits.
- delete_course checks ownership before deleting a Module.
- assignments lists assignments owned by current faculty.
- create_assignment creates an Assignment and calls NotificationService.notify_new_assignment for all students.
- view_submissions ensures the assignment belongs to the faculty before listing submissions.
- grade_submission checks ownership through sub.assignment.faculty_id before setting grade and feedback.
- meetings lists faculty meetings and faculty modules.
- create_meeting creates a Meeting, creates in-app Notification rows for all students, and calls NotificationService.notify_new_meeting.
- delete_meeting checks ownership before deleting.
- students computes KPI counts, grade distribution, module completion counts, and per-student rows.
- announcements GET lists current faculty announcements.
- announcements POST creates an Announcement, creates in-app Notification rows, and calls NotificationService.notify_new_announcement.
- profile GET renders faculty profile.
- profile POST updates faculty identity fields.
- assistant GET loads full faculty chat history.
- assistant POST reads message and optional text attachment, stores user message, sends history to Groq, stores assistant reply, and returns JSON.

### services/notifications.py deep dive

- The module creates a logger named Notifications.
- send_email checks MAIL_USERNAME and MAIL_PASSWORD.
- send_email logs fallback details when credentials are missing.
- send_email uses EmailMessage and smtplib.SMTP_SSL to send through smtp.gmail.com:465.
- send_sms checks Twilio credentials and sender phone number.
- send_sms imports Twilio Client only when needed.
- send_sms sends a message through client.messages.create.
- send_whatsapp normalizes phone numbers to digits.
- send_whatsapp prefixes Indian 10-digit numbers with 91.
- send_whatsapp reads Periskope API key and sender phone.
- send_whatsapp sends POST to https://api.periskope.app/v1/messages/send.
- send_whatsapp sends Authorization Bearer token, Content-Type, and x-phone headers.
- notify_new_assignment builds email body and WhatsApp message for each student.
- notify_new_announcement builds announcement body and WhatsApp message for each student.
- notify_new_meeting builds live class body and WhatsApp message for each student.
- The service does not create in-app notifications for assignments; the faculty route currently creates in-app notifications for meetings and announcements.


---

## 9. Authentication System

- Authentication is how the app knows who a user is.
- Authorization is how the app decides what that user can access.
- Akshara Academy has two user types and uses a prefix system to keep their sessions distinct.

- Student IDs in sessions look like s:1.
- Faculty IDs in sessions look like f:1.
- Student.get_id returns s:{student_id}.
- Faculty.get_id returns f:{faculty_id}.
- app.py load_user splits the prefix and queries the right table.
- A legacy fallback treats unprefixed IDs as student IDs.
- Flask-Login provides current_user in routes and templates.
- login_required blocks access when no user is logged in.
- faculty_required adds an extra faculty-only check.
- Student routes often use hasattr(current_user, student_id) to ensure the role is student.
- Faculty routes use isinstance(current_user._get_current_object(), Faculty) inside faculty_required.
- Passwords are never stored as raw text during normal registration.
- generate_password_hash creates a hash string that includes method and salt information.
- check_password_hash compares a user-entered password to the stored hash safely.
- remember=True creates persistent login behavior across browser sessions.
- Logout calls logout_user to clear the login state.
- Duplicate email checks happen before registration commits.
- Database unique constraints also protect email uniqueness.
- Profile updates should add duplicate email checks in the future.
- CSRF tokens should be added before production use.

### Student auth flow

1. Student opens /auth/register.
2. Browser posts name, email, phone, and password.
3. routes/auth.py checks duplicate Student.email.
4. Werkzeug hashes password with pbkdf2:sha256.
5. SQLAlchemy inserts Student row.
6. Flask-Login stores s:{id} in the session.
7. Student is redirected to /courses/catalog.
8. base.html renders student sidebar using current_user.

### Faculty auth flow

- Faculty visits /faculty/register or /faculty/login.
- Faculty registration stores specialization in addition to basic identity.
- Faculty login stores f:{faculty_id} in the session.
- Faculty base template renders a faculty-specific sidebar.
- Faculty portal routes require faculty_required.
- A logged-in student cannot manage faculty pages because the decorator redirects them.

### Beginner security vocabulary for authentication

- Hash: one-way transformed password storage value.
- Salt: random data included so identical passwords do not produce identical stored values.
- Session: browser-backed login state.
- Cookie: browser storage sent with requests to identify a session.
- Remember me: persistent login beyond the current browser session.
- Role: category of user such as student or faculty.
- Access control: code that checks whether a role may perform an action.
- Credential: email and password pair used to prove identity.


---

## 10. AI Services

- AI services live in routes/ai_services.py and expose JSON endpoints under /api/ai.
- The central model constant is llama-3.3-70b-versatile.
- Student and faculty interfaces call AI differently: student tools use /api/ai endpoints, while faculty assistant uses Groq chat directly from routes/faculty.py.


### AI service setup

- The file loads .env so GROQ_API_KEY is available locally.
- The Groq SDK import is protected by try/except.
- If the key is missing, client becomes None.
- ai_generate raises RuntimeError when client is missing.
- friendly_error explains missing key, quota, and permission problems in user-friendly language.
- YouTubeTranscriptApi import is also protected by try/except.
- Transcript fetch failures are swallowed so the app can fall back to title-based prompts.
- The endpoints return JSON so the browser can update a panel without reloading the full page.

### AI endpoint behavior

- POST /api/ai/summarize: Generate short video summary for a module.
- Handler: ai_services.summarize_video.
- Input: JSON module_id.
- Output: JSON summary HTML.
- Error path: 404 module missing; 500 generation failure.
- Beginner note: the browser calls this endpoint with fetch and then inserts response data into the current page.
- POST /api/ai/chatbot: Answer a student course question.
- Handler: ai_services.chatbot.
- Input: JSON query and course_title.
- Output: JSON answer HTML.
- Error path: 400 missing query; 500 API failure with friendly error.
- Beginner note: the browser calls this endpoint with fetch and then inserts response data into the current page.
- POST /api/ai/notes: Generate structured study notes for a module.
- Handler: ai_services.generate_notes.
- Input: JSON module_id.
- Output: JSON notes HTML.
- Error path: 404 module missing; 500 API failure.
- Beginner note: the browser calls this endpoint with fetch and then inserts response data into the current page.
- GET /api/ai/schedule: Generate a 3-day study schedule from incomplete modules.
- Handler: ai_services.generate_schedule.
- Input: No body.
- Output: JSON schedule_html.
- Error path: 500 when no student context or AI failure.
- Beginner note: the browser calls this endpoint with fetch and then inserts response data into the current page.
- POST /api/ai/quiz: Generate exactly five MCQs and save them for students.
- Handler: ai_services.generate_quiz.
- Input: JSON topic and optional module_id.
- Output: JSON questions array.
- Error path: 400 no topic or module; 500 parse/API failure.
- Beginner note: the browser calls this endpoint with fetch and then inserts response data into the current page.
- POST /api/ai/flashcards: Generate eight flashcards and save them for students.
- Handler: ai_services.generate_flashcards.
- Input: JSON topic and optional module_id.
- Output: JSON cards array.
- Error path: 400 no topic or module; 500 parse/API failure.
- Beginner note: the browser calls this endpoint with fetch and then inserts response data into the current page.
- POST /api/ai/mindmap: Generate a two-level mind map tree and save it for students.
- Handler: ai_services.generate_mindmap.
- Input: JSON topic and optional module_id.
- Output: JSON tree object.
- Error path: 400 no topic or module; 500 parse/API failure.
- Beginner note: the browser calls this endpoint with fetch and then inserts response data into the current page.

### Prompt engineering patterns

- Prompts identify the AI role, such as friendly AI tutor or academic advisor.
- Prompts include the course or topic for context.
- Prompts specify output shape, such as HTML snippet or JSON array.
- Quiz, flashcard, and mindmap prompts say return ONLY valid JSON to make parsing easier.
- Schedule prompt says no extra text outside the HTML snippet.
- Summary prompt asks for simple beginner English and short bullet points.
- Notes prompt asks for specific HTML tags such as h3, ul, li, and strong.
- Chatbot prompt asks for short sentences and numbered lists when steps are needed.
- Prompt specificity matters because browser code expects a specific response structure.
- Model output can still be imperfect, so production code should validate and retry when JSON parsing fails.

### AI persistence

- Quizzes are saved to SAVED_QUIZ only when current_user is authenticated and has student_id.
- Flashcards are saved to SAVED_FLASHCARD only when current_user is authenticated and has student_id.
- Mind maps are saved to SAVED_MINDMAP only when current_user is authenticated and has student_id.
- Saved JSON is stored as text.
- dashboard.tools loads saved rows for the current student.
- templates/dashboard/tools.html uses the safe Jinja output of JSON text in onclick handlers.
- A future improvement would use tojson instead of safe when injecting JSON into JavaScript contexts.
- Faculty assistant history is saved separately in FACULTY_CHAT_HISTORY.
- Faculty assistant sends the last 20 saved messages back to Groq as context.
- Storing history makes the assistant conversational across requests.


---

## 11. Notification System

- Akshara Academy has in-app notifications and optional external notifications.
- In-app notifications are database rows displayed in the topbar dropdown.
- External notifications go through email, SMS, or WhatsApp depending on configured credentials.


### In-app notifications

- The Notification model stores id, user_id, user_role, title, message, link, is_read, and created_at.
- app.py inject_globals loads unread notifications for the current user.
- base.html and faculty/base_faculty.html render notification dropdowns.
- static/js/akshara.js toggles the dropdown with toggleNotifications.
- markAsRead calls /api/notifications/<id>/read with POST.
- mark_notification_read checks that the notification belongs to the current user and role.
- After marking read, the browser navigates to the notification link or reloads.
- Faculty meeting creation inserts in-app notifications for all students.
- Faculty announcement creation inserts in-app notifications for all students.
- Assignment creation currently calls external NotificationService but does not create Notification rows in the route.

### Email pipeline

- notify_new_assignment builds an assignment email subject and body.
- notify_new_announcement builds an announcement email subject and body.
- notify_new_meeting builds a live class email subject and body.
- send_email checks MAIL_USERNAME and MAIL_PASSWORD.
- If credentials are missing, it logs what it would have sent.
- If credentials exist, it creates an EmailMessage.
- It connects to smtp.gmail.com on port 465 through SMTP_SSL.
- It logs in with the configured Gmail credentials.
- It sends the message and closes the server connection.
- Errors are logged rather than thrown to the user.

### SMS pipeline

- send_sms exits if no phone number exists.
- send_sms reads TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, and TWILIO_PHONE_NUMBER.
- Missing Twilio credentials trigger safe fallback logging.
- When configured, Twilio Client is imported and used.
- client.messages.create sends the SMS body from the sender to the student phone.
- The code logs the Twilio SID on success.
- The higher-level notify methods currently call email and WhatsApp, not send_sms.
- send_sms is ready for future use if SMS should be enabled in those flows.

### WhatsApp pipeline through Periskope

- send_whatsapp exits if no destination phone exists.
- Destination phone numbers are stripped to digits.
- Ten-digit destination numbers are prefixed with 91 for India.
- PERISKOPE_API_KEY becomes the Bearer token.
- PERISKOPE_SENDER_PHONE becomes the x-phone header after digit normalization.
- Missing Periskope credentials trigger safe fallback logging.
- The URL is https://api.periskope.app/v1/messages/send.
- The payload contains chat_id in the format phone@c.us.
- The payload contains the message text.
- HTTP 200, 201, and 202 are treated as success.
- Other HTTP statuses are logged with status code and response text.
- Network or API exceptions are caught and logged.


---

## 12. Frontend Deep Dive

- The frontend is built from Jinja templates, shared CSS, and shared plus page-specific JavaScript.
- The project does not use React, Vue, Angular, or a bundler.
- This makes the frontend easier for beginners to inspect directly.


### CSS architecture

- static/css/akshara.css starts with :root custom properties for dark theme colors.
- body.akshara-theme.light-theme overrides those properties for light mode.
- The body uses Syne as the main font.
- Headings often use Cormorant Garamond.
- Labels and metadata often use JetBrains Mono.
- The app layout uses a fixed sidebar and a main content area with margin-left 280px.
- The topbar is sticky and uses glass-like backdrop blur.
- Cards use var(--card), var(--border), rounded corners, and subtle hover movement.
- Buttons use shared btn-primary and btn-secondary classes.
- Course cards use .cc classes with thumbnail, badges, title, progress, and footer.
- Toast messages use .toast-container and .toast animations.
- Auth pages use .auth-page, .auth-card, .auth-field, .auth-label, and .auth-input.
- Notification dropdown uses .notification-wrapper, .notif-dropdown, .notif-item, and .notif-badge.
- Responsive media queries reduce grid column counts on smaller screens.
- Some page-specific CSS lives directly inside templates for module view, tools, assistant, and schedule pages.

### Template-by-template explanation

- Template: templates/base.html.
- Purpose: Student base template.
- Detail: loads Tailwind CDN, Lucide, Chart.js, Google fonts, Akshara CSS, and shared JS.
- Detail: applies saved light theme early.
- Detail: renders student sidebar.
- Detail: renders topbar greeting and notification dropdown.
- Detail: contains the main Jinja content block.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/base.html.

- Template: templates/landing.html.
- Purpose: Public landing page.
- Detail: renders public navigation.
- Detail: offers student and faculty login/register dropdowns.
- Detail: shows a hero section.
- Detail: shows feature cards for AI, dashboard, assistant, and learning paths.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/landing.html.

- Template: templates/auth/login.html.
- Purpose: Student login template.
- Detail: posts credentials to auth.login.
- Detail: shows flash errors.
- Detail: links to registration and faculty login.
- Detail: uses shared Akshara auth styling.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/auth/login.html.

- Template: templates/auth/register.html.
- Purpose: Student registration template.
- Detail: posts name, email, phone, and password to auth.register.
- Detail: links back to student login.
- Detail: uses shared Akshara auth styling.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/auth/register.html.

- Template: templates/courses/catalog.html.
- Purpose: Student course catalog template.
- Detail: loops through grouped modules.
- Detail: renders course cards by category.
- Detail: shows progress status based on Progress rows.
- Detail: animates progress fills.
- Detail: links to module_view.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/courses/catalog.html.

- Template: templates/courses/module_view.html.
- Purpose: Student module learning template.
- Detail: embeds YouTube video.
- Detail: shows module metadata.
- Detail: marks started or completed via fetch.
- Detail: calls AI summary endpoint.
- Detail: calls AI notes endpoint.
- Detail: implements course tutor chatbot UI.
- Detail: uses module-specific CSS and JS.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/courses/module_view.html.

- Template: templates/dashboard/student_dashboard.html.
- Purpose: Student dashboard template.
- Detail: shows real progress metrics.
- Detail: shows quick action cards.
- Detail: links to catalog, plan, schedule, and tools.
- Detail: shows recent announcements.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/dashboard/student_dashboard.html.

- Template: templates/dashboard/course_plan.html.
- Purpose: Student learning path template.
- Detail: shows recommended modules.
- Detail: displays progress state.
- Detail: links students into modules.
- Detail: uses fallback empty state.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/dashboard/course_plan.html.

- Template: templates/dashboard/schedule.html.
- Purpose: Student progress and schedule template.
- Detail: shows demo stats.
- Detail: renders a randomized learning heatmap.
- Detail: renders a browser calendar.
- Detail: marks upcoming meeting days.
- Detail: calls the AI schedule endpoint.
- Detail: lists upcoming live classes.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/dashboard/schedule.html.

- Template: templates/dashboard/tools.html.
- Purpose: Student AI tools template.
- Detail: implements tabs for quiz, flashcards, mind map, and saved content.
- Detail: calls AI quiz endpoint.
- Detail: auto-grades multiple choice answers.
- Detail: calls AI flashcard endpoint.
- Detail: renders flip cards.
- Detail: calls AI mindmap endpoint.
- Detail: draws mind map on canvas.
- Detail: loads saved generated materials.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/dashboard/tools.html.

- Template: templates/dashboard/assignments.html.
- Purpose: Student assignments template.
- Detail: lists all assignments.
- Detail: shows due dates and status.
- Detail: links submitted files.
- Detail: shows grade and feedback.
- Detail: posts multipart file uploads to submit_assignment.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/dashboard/assignments.html.

- Template: templates/dashboard/announcements.html.
- Purpose: Student announcements template.
- Detail: lists announcements newest first.
- Detail: shows faculty or platform author.
- Detail: formats announcement dates and message text.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/dashboard/announcements.html.

- Template: templates/dashboard/profile.html.
- Purpose: Student profile template.
- Detail: shows current name, email, and phone.
- Detail: posts profile changes to dashboard.profile.
- Detail: uses shared form controls.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/dashboard/profile.html.

- Template: templates/faculty/base_faculty.html.
- Purpose: Faculty base template.
- Detail: loads faculty layout CSS and JS.
- Detail: renders faculty sidebar.
- Detail: sets active navigation based on endpoint.
- Detail: shows faculty identity and specialization.
- Detail: renders topbar and notifications.
- Detail: contains faculty content block.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/faculty/base_faculty.html.

- Template: templates/faculty/login.html.
- Purpose: Faculty login template.
- Detail: posts credentials to faculty_auth.login.
- Detail: links to faculty registration.
- Detail: links back to student login.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/faculty/login.html.

- Template: templates/faculty/register.html.
- Purpose: Faculty registration template.
- Detail: posts name, email, phone, password, and specialization.
- Detail: creates faculty accounts.
- Detail: links back to faculty login.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/faculty/register.html.

- Template: templates/faculty/dashboard.html.
- Purpose: Faculty dashboard template.
- Detail: shows faculty stats.
- Detail: shows modules, students, pending submissions, meetings, announcements.
- Detail: links to create course, assignment, and meetings.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/faculty/dashboard.html.

- Template: templates/faculty/courses.html.
- Purpose: Faculty course list template.
- Detail: lists modules owned by current faculty.
- Detail: links to create and edit modules.
- Detail: posts delete forms with confirm prompts.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/faculty/courses.html.

- Template: templates/faculty/course_form.html.
- Purpose: Faculty module form template.
- Detail: serves both create and edit flows.
- Detail: posts title, category, difficulty, duration, and YouTube URL.
- Detail: uses Jinja conditional action URL.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/faculty/course_form.html.

- Template: templates/faculty/assignments.html.
- Purpose: Faculty assignment list template.
- Detail: lists assignments owned by faculty.
- Detail: shows due dates.
- Detail: links to submissions per assignment.
- Detail: links to create new assignment.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/faculty/assignments.html.

- Template: templates/faculty/assignment_form.html.
- Purpose: Faculty assignment creation template.
- Detail: posts title, description, deadline, and module.
- Detail: can be prefilled by assistant query parameters.
- Detail: returns to assignment list on cancel.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/faculty/assignment_form.html.

- Template: templates/faculty/submissions.html.
- Purpose: Faculty submission grading template.
- Detail: lists student submissions for one assignment.
- Detail: links submitted files.
- Detail: posts grade and feedback.
- Detail: protects route through faculty_required.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/faculty/submissions.html.

- Template: templates/faculty/meetings.html.
- Purpose: Faculty live class template.
- Detail: posts live meeting title, link, and schedule.
- Detail: lists existing meetings.
- Detail: links to join meetings.
- Detail: posts deletion forms.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/faculty/meetings.html.

- Template: templates/faculty/students.html.
- Purpose: Faculty student analytics template.
- Detail: shows KPI cards.
- Detail: renders Chart.js doughnut chart for grade distribution.
- Detail: renders Chart.js bar chart for module completions.
- Detail: lists each student with progress and submissions.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/faculty/students.html.

- Template: templates/faculty/announcements.html.
- Purpose: Faculty announcements template.
- Detail: posts announcement title and content.
- Detail: optionally links announcements to modules.
- Detail: lists previous announcements.
- Detail: triggers notification flow in faculty route.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/faculty/announcements.html.

- Template: templates/faculty/assistant.html.
- Purpose: Faculty AI assistant template.
- Detail: renders chat history.
- Detail: loads marked.js for Markdown.
- Detail: supports txt and csv attachment upload.
- Detail: posts FormData to faculty.assistant.
- Detail: renders assistant response.
- Detail: can create an assignment from AI output.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/faculty/assistant.html.

- Template: templates/faculty/profile.html.
- Purpose: Faculty profile template.
- Detail: edits faculty name, email, phone, and specialization.
- Detail: posts updates to faculty.profile.
- Detail: uses shared form controls.
- Beginner reading method: first read the extends statement if present, then find the content block, then find forms, loops, and scripts.
- Data source method: locate the Flask route that calls render_template for templates/faculty/profile.html.


### Jinja concepts used

- Variable interpolation: {{ current_user.name }} inserts a Python value into HTML.
- Conditionals: {% if notifications %} chooses what HTML appears.
- Loops: {% for module in modules %} repeats cards or rows.
- Template inheritance: {% extends "base.html" %} reuses a layout.
- Blocks: {% block content %} marks the page-specific area.
- Filters: |tojson converts Python data to JavaScript-safe JSON in charts.
- Filters: |safe tells Jinja not to escape content, which should be used carefully.
- url_for: builds URLs from Flask endpoint names instead of hardcoding every path.
- request.endpoint: used to highlight active sidebar links.
- get_flashed_messages: shows messages stored by Flask flash.

### Form mechanics

- Login and registration forms use method POST with normal form encoding.
- Assignment submission uses enctype multipart/form-data because it uploads files.
- Faculty assistant uses FormData in JavaScript so it can send text plus optional file.
- Course create and edit forms submit module fields to faculty routes.
- Meeting form submits date and time as datetime-local text parsed by datetime.strptime.
- Assignment form submits deadline as datetime-local but stores only date.
- Profile forms submit name, email, phone, and faculty specialization where relevant.
- Delete forms use POST and browser confirm prompts.
- Forms currently do not show CSRF tokens.
- Beginner rule: a form action should match a Flask route that accepts POST.


---

## 13. JavaScript Mechanics

- JavaScript makes the interface interactive without a full page reload.
- Shared JavaScript lives in static/js/akshara.js.
- Larger page-specific scripts live inside module_view.html, tools.html, schedule.html, assistant.html, and students.html.


### Shared script mechanics

- showToast creates a toast div with type, icon, title, subtitle, and optional value.
- showToast creates toastContainer if it does not already exist.
- Toast messages auto-remove after 4.5 seconds.
- removeToast plays an exit animation before removing the element.
- DOMContentLoaded creates custom cursor and cursor ring elements.
- mousemove updates the cursor dot immediately.
- requestAnimationFrame animates the cursor ring with trailing movement.
- attachCursorEvents scales cursor elements on hover over interactive elements.
- MutationObserver re-runs attachCursorEvents for dynamically added elements.
- toggleNotifications adds or removes show on the notification dropdown.
- markAsRead posts to the notification API then navigates or reloads.
- A document click listener closes the dropdown when clicking outside.
- toggleTheme toggles body.light-theme and stores light or dark in localStorage.
- DOMContentLoaded attaches toggleTheme to themeToggleBtn when present.

### Module view JavaScript

- currentModuleId is rendered from module.module_id.
- courseTitle is rendered from module.title.
- updateProgress posts module_id and status to /courses/update_progress.
- updateProgress shows a toast and reloads after success.
- The summary button calls /api/ai/summarize.
- The notes button calls /api/ai/notes.
- Both AI panels show loading skeletons while waiting.
- The chatbot send button appends a user bubble before calling the backend.
- The chatbot shows a loading bubble while waiting.
- The chatbot posts query and course_title to /api/ai/chatbot.
- The Enter key triggers the send button.
- Errors are displayed inside chat or AI panels instead of crashing the whole page.

### AI tools JavaScript

- switchTab hides all panels and activates the selected panel and tab button.
- getTopicAndModule reads manual topic text and selected module_id.
- setLoading disables a generate button and changes its label.
- showErr and hideErr control error boxes.
- generateQuiz posts to /api/ai/quiz.
- renderQuiz creates question cards and option buttons.
- answerQ locks a question after selection and marks correct or wrong.
- showScore calculates final score after all questions are answered.
- generateFlashcards posts to /api/ai/flashcards and renders flip cards.
- Flashcard flipping is done by toggling the flipped class.
- generateMindMap posts to /api/ai/mindmap.
- drawMindMap uses the canvas 2D context.
- drawLine draws branches between nodes.
- drawNode measures text and draws rounded nodes.
- loadSavedQuiz, loadSavedFlashcards, and loadSavedMindmap switch tabs and render saved JSON.

### Schedule page JavaScript

- The heatmap is generated client-side with random intensity values.
- The calendar reads upcoming meeting dates from Jinja-rendered strings.
- renderCalendar fills blank cells before the first day of month.
- renderCalendar highlights today.
- renderCalendar highlights the next three days as a simple planning window.
- renderCalendar shows a dot for dates with meetings.
- prevMonth and nextMonth buttons update currentDate and re-render.
- Generate AI Plan calls /api/ai/schedule.
- The button is disabled while the request is in progress.
- The returned schedule_html is inserted into scheduleContainer.
- A toast confirms schedule generation.
- Connection failures are displayed in the schedule panel.

### Faculty assistant JavaScript

- marked.js parses assistant Markdown into HTML.
- Existing assistant messages are parsed on DOMContentLoaded.
- updateFileLabel shows the selected file name.
- The chat form submit handler prevents normal page reload.
- The handler displays the user message immediately.
- The handler appends a loading state.
- FormData sends message and optional attachment to the same /faculty/assistant endpoint.
- Successful response is parsed with marked and displayed.
- Each assistant response gets a Create Assignment button.
- createAssignmentFromText extracts a heading to use as title.
- createAssignmentFromText redirects to assignment creation with query parameters.
- Network errors show a toast.

### Faculty analytics JavaScript

- students.html waits for DOMContentLoaded.
- It checks whether light theme is active to choose chart text colors.
- It creates a Chart.js doughnut chart for grade distribution.
- It creates a Chart.js bar chart for module completions.
- analytics.grade_labels and analytics.grade_data are passed through tojson.
- analytics.module_names and analytics.module_completions are passed through tojson.
- Charts maintain responsive sizing but keep fixed panel heights.
- Chart.js is loaded by faculty/base_faculty.html.


---

## 14. Student Portal

- The student portal is everything a logged-in Student sees through base.html.
- It includes dashboard, course catalog, module learning, assignments, announcements, course plan, schedule, tools, profile, and notifications.


### Student navigation

- Dashboard links to dashboard.student_dashboard.
- Course Catalog links to courses.catalog.
- Assignments links to dashboard.assignments.
- Announcements links to dashboard.announcements.
- Learning Paths links to dashboard.plan.
- Progress and Schedule links to dashboard.schedule.
- AI Tools links to dashboard.tools.
- My Profile links to dashboard.profile.
- Sign Out links to auth.logout.
- The active nav item is chosen by comparing request.endpoint.

### Student dashboard page

- Shows greeting using get_greeting and current_user name.
- Shows total modules as completed plus in_progress.
- Shows completed count.
- Shows in-progress count.
- Shows completion rate when at least one module has progress.
- Shows quick actions to catalog, plan, schedule, and tools.
- Shows recent announcements if available.
- Uses real Progress counts, but some schedule page stats are demo-like.
- Beginner data source: routes/dashboard.py student_dashboard.
- Beginner template: templates/dashboard/student_dashboard.html.

### Course catalog page

- Loads all Module rows.
- Groups modules by category in Python before rendering.
- Shows one section per category.
- Shows course cards with difficulty, duration, title, instructor text, progress state, and action button.
- Progress states are not started, started, and completed.
- Progress fill width is 0 percent, 50 percent, or 100 percent.
- Clicking a course card navigates to the module view.
- The bookmark star currently only shows a toast and does not save to database.
- Progress fills animate after page load.
- Beginner data source: routes/courses.py catalog.

### Module learning page

- Embeds the YouTube video using the extracted video ID.
- Shows module category, title, duration, and difficulty.
- Mark Started and Mark Completed update the Progress table.
- Detailed AI Notes creates a longer HTML note output.
- AI Quick Summary creates short summary content.
- Course Tutor AI lets students ask questions about the course.
- AI calls use JSON endpoints and update the page without reloading.
- The right column is sticky for summary and chat access.
- The notes panel is in the left column under the video.
- Beginner data source: routes/courses.py view_module.

### Assignments page

- Shows every Assignment row ordered by due date.
- Maps the current student Submission rows by assignment_id.
- Displays Pending when no submission exists.
- Displays Submitted when a submission exists without grade.
- Displays Graded when sub.grade exists.
- Allows upload when no submission exists or submission is not graded.
- Uses multipart form data.
- Saves under static/uploads/submissions.
- Shows faculty feedback when feedback exists.
- Beginner data source: routes/dashboard.py assignments and submit_assignment.

### AI tools page

- Quiz tab creates five MCQs.
- Quiz answers lock after selection.
- Quiz score appears after all questions are answered.
- Flashcards tab creates eight flip cards.
- Mind map tab draws a canvas graph.
- Saved Content tab lists saved quizzes, flashcards, and mind maps.
- Students can enter a manual topic or choose a module.
- Generated content is saved only for authenticated student users.
- The page uses both Jinja-rendered saved data and fetch-based generated data.
- Beginner data source: routes/dashboard.py tools plus routes/ai_services.py.

### Schedule page

- Shows learning heatmap.
- Shows calendar visualization.
- Shows AI study schedule generator.
- Shows upcoming live classes.
- Meeting data comes from Meeting rows with schedule in the future.
- AI schedule endpoint picks pending modules based on completed progress.
- Calendar meeting dots are rendered from Jinja meetingDates.
- Some stats such as average completion and streak are hardcoded/demo values.
- Beginner data source: routes/dashboard.py schedule.
- Beginner AI source: routes/ai_services.py generate_schedule.

### Profile page

- Shows editable student name.
- Shows editable student email.
- Shows editable student phone.
- Saves updates to the current_user row.
- Flashes success after commit.
- Should validate duplicate email before production use.
- Beginner data source: routes/dashboard.py profile.
- Beginner template: templates/dashboard/profile.html.


---

## 15. Faculty Portal

- The faculty portal is everything a logged-in Faculty sees through faculty/base_faculty.html.
- It includes dashboard, courses, assignments, submissions, live classes, students analytics, announcements, AI assistant, profile, and notifications.


### Faculty navigation

- Dashboard links to faculty.dashboard.
- My Courses links to faculty.courses.
- Assignments links to faculty.assignments.
- Live Classes links to faculty.meetings.
- Students links to faculty.students.
- Announcements links to faculty.announcements.
- AI Assistant links to faculty.assistant.
- My Profile links to faculty.profile.
- Sign Out links to faculty_auth.logout.
- The faculty sidebar shows specialization next to the user identity.

### Faculty dashboard

- Loads modules owned by current faculty.
- Counts all students in the platform.
- Counts pending submissions for current faculty assignments.
- Loads next five upcoming meetings for current faculty.
- Loads three most recent announcements by current faculty.
- Shows quick links to create module, create assignment, and manage meetings.
- Beginner data source: routes/faculty.py dashboard.
- Beginner template: templates/faculty/dashboard.html.

### Faculty courses

- Lists current faculty modules.
- Create form inserts title, category, difficulty, duration, YouTube URL, and faculty_id.
- Edit form checks the module belongs to the current faculty.
- Delete form checks ownership before deletion.
- The database uses ON DELETE SET NULL for module faculty_id if a faculty row is deleted.
- Deleting a module can cascade to progress, assignments, meetings, and announcements depending on foreign key behavior.
- Beginner data source: routes/faculty.py courses, create_course, edit_course, delete_course.
- Beginner templates: courses.html and course_form.html.

### Faculty assignments and grading

- Faculty assignments list shows only assignments with faculty_id matching current faculty.
- Assignment creation requires module_id and parses deadline from datetime-local.
- The model stores due_date as Date, so time part is discarded.
- After creating an assignment, the route calls NotificationService.notify_new_assignment.
- Submissions page checks assignment ownership before showing student submissions.
- Grading checks sub.assignment.faculty_id before changing grade and feedback.
- Grades are stored as strings, allowing letter grades or numeric text.
- Student analytics attempts to categorize numeric and letter grades.
- Beginner data source: routes/faculty.py assignment functions.
- Beginner templates: assignments.html, assignment_form.html, submissions.html.

### Live classes

- Faculty creates live class topic, meeting link, schedule, and optional module_id.
- The template currently shows title, meet link, scheduled_at, and duration inputs.
- The route accepts optional module_id even though the shown form does not include a module selector.
- After commit, the route creates in-app notifications for all students.
- Then NotificationService.notify_new_meeting sends external alerts where configured.
- Students see upcoming meetings on schedule page.
- Faculty can delete meetings they own.
- Beginner data source: routes/faculty.py meetings, create_meeting, delete_meeting.

### Student analytics

- Loads all students.
- Counts total students.
- Counts submissions linked to assignments owned by current faculty.
- Counts modules owned by current faculty.
- Builds grade distribution with A, B, C, F, and Pending buckets.
- Builds module completion counts for faculty modules.
- Builds student_data with completed, in_progress, and submissions counts per student.
- Passes analytics dictionary to template.
- Template renders KPI cards.
- Template renders Chart.js doughnut and bar charts.
- Beginner data source: routes/faculty.py students.
- Beginner template: templates/faculty/students.html.

### Announcements

- Faculty posts title and message content.
- Optional module_id can connect an announcement to a module.
- The route commits Announcement first.
- The route creates in-app Notification rows for every student.
- The route calls NotificationService.notify_new_announcement.
- Students see announcements on dashboard and announcements page.
- Notification dropdown shows unread announcement notifications.
- Beginner data source: routes/faculty.py announcements.

### Faculty AI assistant

- GET renders all previous chat history.
- POST reads message text.
- POST can read .txt or .csv attachment and append its text to the prompt.
- Empty message without file returns 400.
- User message is saved to FacultyChatHistory before AI call.
- The last 20 messages are loaded as AI context.
- A system prompt defines Akshara Assistant behavior.
- Groq model returns assistant response.
- Assistant response is saved to FacultyChatHistory.
- Browser displays response as Markdown.
- Create Assignment button converts AI text into assignment form query parameters.
- Beginner data source: routes/faculty.py assistant and templates/faculty/assistant.html.


---

## 16. GCP Deployment

- Deployment files are app.yaml and cloudbuild.yaml.
- The target platform is Google App Engine using Python 3.11.
- The production database is intended to be Google Cloud SQL MySQL.


### app.yaml explained

- runtime: python311 tells App Engine to run Python 3.11.
- entrypoint runs gunicorn -b :$PORT --timeout 120 --workers 2 app:app.
- Gunicorn binds to the PORT environment variable supplied by App Engine.
- app:app means import app.py and use the Flask variable named app.
- env_variables defines production environment variables.
- DATABASE_URL uses mysql+pymysql with a Unix socket path to /cloudsql.
- beta_settings.cloud_sql_instances binds the Cloud SQL instance to the App Engine service.
- Real secrets should be moved out of source-controlled app.yaml.
- If app.yaml values have ever been pushed publicly, rotate them.
- App Engine source filesystem can be read-only, so app.py falls back to /tmp/uploads.

### cloudbuild.yaml explained

- Cloud Build has one step.
- The step uses gcr.io/google.com/cloudsdktool/cloud-sdk.
- The entrypoint is gcloud.
- The args are app deploy app.yaml.
- timeout is 1600 seconds.
- logging is CLOUD_LOGGING_ONLY.
- A Cloud Build trigger can deploy automatically after pushes depending on GCP configuration.
- Build logs should be inspected in Cloud Logging when deploy fails.

### Cloud SQL connection

- The production DATABASE_URL uses mysql+pymysql.
- The username is root in the inspected configuration.
- The database name is elearning_platform.
- The connection uses unix_socket=/cloudsql/project:region:instance.
- beta_settings exposes the Cloud SQL Unix socket to the App Engine runtime.
- The database schema can be created through SQL import, scripts/init_db.py, or db.create_all.
- For repeatable production changes, prefer migrations over ad hoc db.create_all.
- Cloud SQL permissions and instance name must match app.yaml.
- Local SQLite app.db is not used by App Engine when DATABASE_URL is set.
- Uploads in /tmp are not durable, so production file storage should move to Cloud Storage.

### Deployment checklist

1. Ensure requirements.txt includes all imports used by the app.
2. Move real secrets out of source files.
3. Configure SECRET_KEY, DATABASE_URL, GROQ_API_KEY, and notification credentials securely.
4. Verify Cloud SQL instance exists and is reachable.
5. Verify database schema exists or first request can create missing tables.
6. Run local app before deployment.
7. Run any available tests before deployment.
8. Deploy with gcloud app deploy app.yaml or Cloud Build.
9. Inspect Cloud Logging after deployment.
10. Visit the production URL and test login, catalog, AI fallback, notifications, and faculty dashboard.


---

## 17. API Reference

- This API reference includes full-page routes and JSON endpoints because both are important in Flask.
- HTML routes return templates or redirects.
- JSON routes are used by fetch calls and AI interactions.


### Complete endpoint table

| Method | Path | Authentication | Purpose |
| --- | --- | --- | --- |
| `GET` | `/` | public | Landing page or role-based redirect |
| `POST` | `/api/notifications/<notif_id>/read` | logged-in user | Mark one in-app notification as read for the current student or faculty |
| `GET/POST` | `/auth/login` | public | Student login form and credential processing |
| `GET/POST` | `/auth/register` | public | Create a student account |
| `GET` | `/auth/logout` | logged-in user | End the current session |
| `GET/POST` | `/faculty/login` | public | Faculty login form and credential processing |
| `GET/POST` | `/faculty/register` | public | Create a faculty account |
| `GET` | `/faculty/logout` | logged-in user | End the current faculty or student session |
| `GET` | `/courses/catalog` | student login required | Show all modules grouped by category with student progress |
| `GET` | `/courses/module/<module_id>` | student login required | Show one video module with AI panels and tutor chat |
| `POST` | `/courses/update_progress` | student login required | Create or update progress row for a module |
| `GET` | `/dashboard/` | student login required | Student homepage with progress metrics and recent announcements |
| `GET` | `/dashboard/plan` | student login required | Simple recommended learning path |
| `GET` | `/dashboard/schedule` | student login required | Progress heatmap, calendar, AI study schedule, and upcoming meetings |
| `GET` | `/dashboard/tools` | student login required | AI quiz, flashcard, mindmap, and saved content UI |
| `GET` | `/dashboard/assignments` | student login required | List assignments and student submissions |
| `GET` | `/dashboard/announcements` | student login required | Show all announcements newest first |
| `GET/POST` | `/dashboard/profile` | student login required | View or update student profile |
| `POST` | `/dashboard/submit_assignment` | student login required | Upload or replace assignment submission file |
| `POST` | `/api/ai/summarize` | currently no explicit login_required | Generate short video summary for a module |
| `POST` | `/api/ai/chatbot` | currently no explicit login_required | Answer a student course question |
| `POST` | `/api/ai/notes` | currently no explicit login_required | Generate structured study notes for a module |
| `GET` | `/api/ai/schedule` | uses current_user but has no explicit login_required | Generate a 3-day study schedule from incomplete modules |
| `POST` | `/api/ai/quiz` | currently no explicit login_required, saves only if authenticated student | Generate exactly five MCQs and save them for students |
| `POST` | `/api/ai/flashcards` | currently no explicit login_required, saves only if authenticated student | Generate eight flashcards and save them for students |
| `POST` | `/api/ai/mindmap` | currently no explicit login_required, saves only if authenticated student | Generate a two-level mind map tree and save it for students |
| `GET` | `/faculty/dashboard` | faculty_required | Faculty homepage with owned modules, students, pending submissions, meetings, announcements |
| `GET` | `/faculty/courses` | faculty_required | List current faculty modules |
| `GET/POST` | `/faculty/courses/create` | faculty_required | Create a module |
| `GET/POST` | `/faculty/courses/<module_id>/edit` | faculty_required | Edit own module |
| `POST` | `/faculty/courses/<module_id>/delete` | faculty_required | Delete own module |
| `GET` | `/faculty/assignments` | faculty_required | List assignments owned by faculty |
| `GET/POST` | `/faculty/assignments/create` | faculty_required | Create assignment and notify students |
| `GET` | `/faculty/assignments/<assignment_id>/submissions` | faculty_required | View submissions for one assignment |
| `POST` | `/faculty/assignments/<assignment_id>/grade` | faculty_required | Grade a submission and add feedback |
| `GET` | `/faculty/meetings` | faculty_required | List and create-meeting UI for live classes |
| `POST` | `/faculty/meetings/create` | faculty_required | Create live class, in-app notifications, and external notifications |
| `POST` | `/faculty/meetings/<meeting_id>/delete` | faculty_required | Delete own meeting |
| `GET` | `/faculty/students` | faculty_required | Show student analytics and roster |
| `GET/POST` | `/faculty/announcements` | faculty_required | Post announcements and notify students |
| `GET/POST` | `/faculty/profile` | faculty_required | View or update faculty profile |
| `GET/POST` | `/faculty/assistant` | faculty_required | Faculty AI assistant chat with optional text attachment and persistent history |

#### Endpoint details

<details>
<summary><code>GET /</code></summary>

| Field | Value |
| --- | --- |
| Handler | `app.index` |
| Authentication | public |
| Purpose | Landing page or role-based redirect |
| Request | No body |
| Response | HTML landing page, faculty dashboard redirect, or course catalog redirect |
| Errors | Unhandled exceptions go through global handler |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>POST /api/notifications/&lt;notif_id&gt;/read</code></summary>

| Field | Value |
| --- | --- |
| Handler | `app.mark_notification_read` |
| Authentication | logged-in user |
| Purpose | Mark one in-app notification as read for the current student or faculty |
| Request | Path integer notif_id |
| Response | JSON {status: success} or 404 JSON |
| Errors | Notification not found, unauthorized access prevented by user_id and user_role filter |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET/POST /auth/login</code></summary>

| Field | Value |
| --- | --- |
| Handler | `auth.login` |
| Authentication | public |
| Purpose | Student login form and credential processing |
| Request | POST form email and password |
| Response | Student dashboard redirect on success or login HTML on failure |
| Errors | Flash Invalid credentials |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET/POST /auth/register</code></summary>

| Field | Value |
| --- | --- |
| Handler | `auth.register` |
| Authentication | public |
| Purpose | Create a student account |
| Request | POST form name, email, phone, password |
| Response | Course catalog redirect after account creation |
| Errors | Duplicate email flashes and redirects |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /auth/logout</code></summary>

| Field | Value |
| --- | --- |
| Handler | `auth.logout` |
| Authentication | logged-in user |
| Purpose | End the current session |
| Request | No body |
| Response | Redirect to index |
| Errors | Flask-Login redirects unauthenticated users |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET/POST /faculty/login</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty_auth.login` |
| Authentication | public |
| Purpose | Faculty login form and credential processing |
| Request | POST form email and password |
| Response | Faculty dashboard redirect on success or login HTML on failure |
| Errors | Flash Invalid credentials |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET/POST /faculty/register</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty_auth.register` |
| Authentication | public |
| Purpose | Create a faculty account |
| Request | POST form name, email, phone, password, specialization |
| Response | Faculty dashboard redirect after account creation |
| Errors | Duplicate email flashes and redirects |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /faculty/logout</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty_auth.logout` |
| Authentication | logged-in user |
| Purpose | End the current faculty or student session |
| Request | No body |
| Response | Redirect to index |
| Errors | Flask-Login redirects unauthenticated users |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /courses/catalog</code></summary>

| Field | Value |
| --- | --- |
| Handler | `courses.catalog` |
| Authentication | student login required |
| Purpose | Show all modules grouped by category with student progress |
| Request | No body |
| Response | courses/catalog.html |
| Errors | Faculty users are redirected to faculty dashboard |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /courses/module/&lt;module_id&gt;</code></summary>

| Field | Value |
| --- | --- |
| Handler | `courses.view_module` |
| Authentication | student login required |
| Purpose | Show one video module with AI panels and tutor chat |
| Request | Path integer module_id |
| Response | courses/module_view.html |
| Errors | 404 if module does not exist; faculty redirected |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>POST /courses/update_progress</code></summary>

| Field | Value |
| --- | --- |
| Handler | `courses.update_progress` |
| Authentication | student login required |
| Purpose | Create or update progress row for a module |
| Request | JSON module_id and status |
| Response | JSON success message |
| Errors | 403 for non-student users; malformed JSON can raise exception |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /dashboard/</code></summary>

| Field | Value |
| --- | --- |
| Handler | `dashboard.student_dashboard` |
| Authentication | student login required |
| Purpose | Student homepage with progress metrics and recent announcements |
| Request | No body |
| Response | dashboard/student_dashboard.html |
| Errors | Faculty redirected to faculty dashboard |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /dashboard/plan</code></summary>

| Field | Value |
| --- | --- |
| Handler | `dashboard.plan` |
| Authentication | student login required |
| Purpose | Simple recommended learning path |
| Request | No body |
| Response | dashboard/course_plan.html |
| Errors | Faculty redirected |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /dashboard/schedule</code></summary>

| Field | Value |
| --- | --- |
| Handler | `dashboard.schedule` |
| Authentication | student login required |
| Purpose | Progress heatmap, calendar, AI study schedule, and upcoming meetings |
| Request | No body |
| Response | dashboard/schedule.html |
| Errors | Faculty redirected |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /dashboard/tools</code></summary>

| Field | Value |
| --- | --- |
| Handler | `dashboard.tools` |
| Authentication | student login required |
| Purpose | AI quiz, flashcard, mindmap, and saved content UI |
| Request | No body |
| Response | dashboard/tools.html with modules and saved AI rows |
| Errors | Faculty redirected |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /dashboard/assignments</code></summary>

| Field | Value |
| --- | --- |
| Handler | `dashboard.assignments` |
| Authentication | student login required |
| Purpose | List assignments and student submissions |
| Request | No body |
| Response | dashboard/assignments.html |
| Errors | Faculty redirected |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /dashboard/announcements</code></summary>

| Field | Value |
| --- | --- |
| Handler | `dashboard.announcements` |
| Authentication | student login required |
| Purpose | Show all announcements newest first |
| Request | No body |
| Response | dashboard/announcements.html |
| Errors | Faculty redirected |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET/POST /dashboard/profile</code></summary>

| Field | Value |
| --- | --- |
| Handler | `dashboard.profile` |
| Authentication | student login required |
| Purpose | View or update student profile |
| Request | POST form name, email, phone |
| Response | Profile page or redirect after save |
| Errors | Faculty redirected |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>POST /dashboard/submit_assignment</code></summary>

| Field | Value |
| --- | --- |
| Handler | `dashboard.submit_assignment` |
| Authentication | student login required |
| Purpose | Upload or replace assignment submission file |
| Request | Multipart form assignment_id and file |
| Response | Redirect to assignments with flash |
| Errors | No file selected flash; filesystem issues handled by global exception handler |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>POST /api/ai/summarize</code></summary>

| Field | Value |
| --- | --- |
| Handler | `ai_services.summarize_video` |
| Authentication | currently no explicit login_required |
| Purpose | Generate short video summary for a module |
| Request | JSON module_id |
| Response | JSON summary HTML |
| Errors | 404 module missing; 500 generation failure |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>POST /api/ai/chatbot</code></summary>

| Field | Value |
| --- | --- |
| Handler | `ai_services.chatbot` |
| Authentication | currently no explicit login_required |
| Purpose | Answer a student course question |
| Request | JSON query and course_title |
| Response | JSON answer HTML |
| Errors | 400 missing query; 500 API failure with friendly error |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>POST /api/ai/notes</code></summary>

| Field | Value |
| --- | --- |
| Handler | `ai_services.generate_notes` |
| Authentication | currently no explicit login_required |
| Purpose | Generate structured study notes for a module |
| Request | JSON module_id |
| Response | JSON notes HTML |
| Errors | 404 module missing; 500 API failure |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /api/ai/schedule</code></summary>

| Field | Value |
| --- | --- |
| Handler | `ai_services.generate_schedule` |
| Authentication | uses current_user but has no explicit login_required |
| Purpose | Generate a 3-day study schedule from incomplete modules |
| Request | No body |
| Response | JSON schedule_html |
| Errors | 500 when no student context or AI failure |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>POST /api/ai/quiz</code></summary>

| Field | Value |
| --- | --- |
| Handler | `ai_services.generate_quiz` |
| Authentication | currently no explicit login_required, saves only if authenticated student |
| Purpose | Generate exactly five MCQs and save them for students |
| Request | JSON topic and optional module_id |
| Response | JSON questions array |
| Errors | 400 no topic or module; 500 parse/API failure |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>POST /api/ai/flashcards</code></summary>

| Field | Value |
| --- | --- |
| Handler | `ai_services.generate_flashcards` |
| Authentication | currently no explicit login_required, saves only if authenticated student |
| Purpose | Generate eight flashcards and save them for students |
| Request | JSON topic and optional module_id |
| Response | JSON cards array |
| Errors | 400 no topic or module; 500 parse/API failure |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>POST /api/ai/mindmap</code></summary>

| Field | Value |
| --- | --- |
| Handler | `ai_services.generate_mindmap` |
| Authentication | currently no explicit login_required, saves only if authenticated student |
| Purpose | Generate a two-level mind map tree and save it for students |
| Request | JSON topic and optional module_id |
| Response | JSON tree object |
| Errors | 400 no topic or module; 500 parse/API failure |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /faculty/dashboard</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.dashboard` |
| Authentication | faculty_required |
| Purpose | Faculty homepage with owned modules, students, pending submissions, meetings, announcements |
| Request | No body |
| Response | faculty/dashboard.html |
| Errors | Non-faculty redirected |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /faculty/courses</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.courses` |
| Authentication | faculty_required |
| Purpose | List current faculty modules |
| Request | No body |
| Response | faculty/courses.html |
| Errors | Non-faculty redirected |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET/POST /faculty/courses/create</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.create_course` |
| Authentication | faculty_required |
| Purpose | Create a module |
| Request | POST form title, category, difficulty, duration, youtube_url |
| Response | Redirect to course list after save |
| Errors | Invalid duration can raise exception |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET/POST /faculty/courses/&lt;module_id&gt;/edit</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.edit_course` |
| Authentication | faculty_required |
| Purpose | Edit own module |
| Request | Path module_id and POST form fields |
| Response | Edit form or course list redirect |
| Errors | 404 missing module; access denied if not owner |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>POST /faculty/courses/&lt;module_id&gt;/delete</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.delete_course` |
| Authentication | faculty_required |
| Purpose | Delete own module |
| Request | Path module_id |
| Response | Redirect to courses |
| Errors | 404 missing module; access denied if not owner |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /faculty/assignments</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.assignments` |
| Authentication | faculty_required |
| Purpose | List assignments owned by faculty |
| Request | No body |
| Response | faculty/assignments.html |
| Errors | Non-faculty redirected |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET/POST /faculty/assignments/create</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.create_assignment` |
| Authentication | faculty_required |
| Purpose | Create assignment and notify students |
| Request | POST form title, description, deadline, module_id |
| Response | Redirect to assignment list |
| Errors | Invalid deadline or module_id can raise exception |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /faculty/assignments/&lt;assignment_id&gt;/submissions</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.view_submissions` |
| Authentication | faculty_required |
| Purpose | View submissions for one assignment |
| Request | Path assignment_id |
| Response | faculty/submissions.html |
| Errors | 404 missing assignment; access denied if not owner |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>POST /faculty/assignments/&lt;assignment_id&gt;/grade</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.grade_submission` |
| Authentication | faculty_required |
| Purpose | Grade a submission and add feedback |
| Request | POST form submission_id, marks, feedback |
| Response | Redirect to submissions |
| Errors | 404 missing submission; access denied if assignment not owned |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /faculty/meetings</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.meetings` |
| Authentication | faculty_required |
| Purpose | List and create-meeting UI for live classes |
| Request | No body |
| Response | faculty/meetings.html |
| Errors | Non-faculty redirected |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>POST /faculty/meetings/create</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.create_meeting` |
| Authentication | faculty_required |
| Purpose | Create live class, in-app notifications, and external notifications |
| Request | POST form title, meet_link, scheduled_at, optional module_id |
| Response | Redirect to meetings |
| Errors | Invalid datetime can raise exception |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>POST /faculty/meetings/&lt;meeting_id&gt;/delete</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.delete_meeting` |
| Authentication | faculty_required |
| Purpose | Delete own meeting |
| Request | Path meeting_id |
| Response | Redirect to meetings |
| Errors | 404 missing meeting; access denied if not owner |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET /faculty/students</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.students` |
| Authentication | faculty_required |
| Purpose | Show student analytics and roster |
| Request | No body |
| Response | faculty/students.html |
| Errors | Grade parsing has edge cases if grade text is unexpected |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET/POST /faculty/announcements</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.announcements` |
| Authentication | faculty_required |
| Purpose | Post announcements and notify students |
| Request | POST form title, content, optional module_id |
| Response | Announcement list or redirect after posting |
| Errors | Invalid module_id can raise exception |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET/POST /faculty/profile</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.profile` |
| Authentication | faculty_required |
| Purpose | View or update faculty profile |
| Request | POST form name, email, phone, specialization |
| Response | Profile page or redirect after save |
| Errors | Duplicate email constraints can raise DB exception |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

<details>
<summary><code>GET/POST /faculty/assistant</code></summary>

| Field | Value |
| --- | --- |
| Handler | `faculty.assistant` |
| Authentication | faculty_required |
| Purpose | Faculty AI assistant chat with optional text attachment and persistent history |
| Request | GET no body; POST multipart message and optional .txt or .csv attachment |
| Response | HTML chat page or JSON assistant response |
| Errors | 400 empty message or unreadable file; 500 AI failure |
| Beginner test idea | request this route locally and verify the expected template, redirect, or JSON response |

</details>

### Common JSON request examples

```json
// /courses/update_progress
{"module_id": 1, "status": "completed"}

// /api/ai/summarize
{"module_id": 1}

// /api/ai/chatbot
{"course_title": "DBMS Introduction - Part 1", "query": "What is a database?"}

// /api/ai/quiz
{"topic": "SQL Joins", "module_id": null}

// /api/ai/flashcards
{"topic": "Normalization", "module_id": null}

// /api/ai/mindmap
{"topic": "ER Diagrams", "module_id": null}
```

### Status code patterns

- 200 means success for most JSON endpoints.
- 302 redirects are common after form submissions and protected route redirects.
- 400 means the request is missing required input such as an AI chatbot query.
- 403 means the current user role is not allowed, such as non-student progress tracking.
- 404 means the requested module, assignment, meeting, submission, or notification was not found.
- 500 means AI failure, parsing failure, database failure, or another exception.
- The global error handler currently turns unhandled exceptions into HTTP 200 with traceback HTML, which changes normal 500 behavior.
- Beginners should inspect response body as well as status code because redirects and the global error handler can hide the meaning of a response.


---

## 18. Database Queries

- SQLAlchemy queries appear throughout routes and scripts.
- This section translates common patterns into plain English.


### Query patterns from the app

- Query: Student.query.filter_by(email=email).first()
- Meaning: Find the first student row with this email. Used during login and registration duplicate checks.
- Beginner translation: start with the model class, add filters, decide ordering or limit, then choose first, all, count, get, or get_or_404.
- Query: Faculty.query.filter_by(email=email).first()
- Meaning: Find the first faculty row with this email. Used during faculty login and registration duplicate checks.
- Beginner translation: start with the model class, add filters, decide ordering or limit, then choose first, all, count, get, or get_or_404.
- Query: Module.query.all()
- Meaning: Load all modules. Used by catalog and tools page.
- Beginner translation: start with the model class, add filters, decide ordering or limit, then choose first, all, count, get, or get_or_404.
- Query: Module.query.get_or_404(module_id)
- Meaning: Load one module by primary key or return a 404 page.
- Beginner translation: start with the model class, add filters, decide ordering or limit, then choose first, all, count, get, or get_or_404.
- Query: Progress.query.filter_by(student_id=current_user.student_id).all()
- Meaning: Load all progress rows for the current student.
- Beginner translation: start with the model class, add filters, decide ordering or limit, then choose first, all, count, get, or get_or_404.
- Query: Progress.query.filter_by(student_id=..., module_id=...).first()
- Meaning: Find the one progress row connecting a student and module.
- Beginner translation: start with the model class, add filters, decide ordering or limit, then choose first, all, count, get, or get_or_404.
- Query: Progress.query.filter_by(student_id=..., status="completed").count()
- Meaning: Count completed modules for a student.
- Beginner translation: start with the model class, add filters, decide ordering or limit, then choose first, all, count, get, or get_or_404.
- Query: Announcement.query.order_by(Announcement.created_at.desc()).limit(3).all()
- Meaning: Load latest three announcements.
- Beginner translation: start with the model class, add filters, decide ordering or limit, then choose first, all, count, get, or get_or_404.
- Query: Meeting.query.filter(Meeting.schedule >= datetime.utcnow()).order_by(Meeting.schedule.asc()).all()
- Meaning: Load future meetings oldest first.
- Beginner translation: start with the model class, add filters, decide ordering or limit, then choose first, all, count, get, or get_or_404.
- Query: Submission.query.join(Assignment).filter(Assignment.faculty_id == current_user.faculty_id).count()
- Meaning: Count submissions for assignments owned by current faculty.
- Beginner translation: start with the model class, add filters, decide ordering or limit, then choose first, all, count, get, or get_or_404.
- Query: Notification.query.filter_by(user_id=user_id, user_role=role, is_read=False).order_by(...).limit(10).all()
- Meaning: Load topbar unread notifications.
- Beginner translation: start with the model class, add filters, decide ordering or limit, then choose first, all, count, get, or get_or_404.
- Query: FacultyChatHistory.query.filter_by(faculty_id=current_user.faculty_id).order_by(...).limit(20).all()
- Meaning: Load recent assistant chat messages for AI context.
- Beginner translation: start with the model class, add filters, decide ordering or limit, then choose first, all, count, get, or get_or_404.

### Session write patterns

- db.session.add(object) stages a new row for insert.
- db.session.delete(object) stages a row for deletion.
- Assigning object.field = value stages an update when the object is already loaded.
- db.session.commit() sends staged inserts, updates, and deletes to the database.
- If commit succeeds, the change is durable in the configured database.
- If commit fails, production code should call db.session.rollback().
- The current code usually commits directly and relies on the global error handler for unexpected exceptions.
- Bulk inserts in scripts/init_db.py use db.session.bulk_save_objects(modules).
- A common beginner mistake is forgetting commit and then wondering why a row disappeared after refresh.
- Another beginner mistake is querying the wrong database because DATABASE_URL changed between app and script runs.

### Relationship loading

- Student.progress is configured lazy=dynamic, so it returns a query-like object rather than a plain list.
- Faculty.modules is dynamic, so current_user.modules can be further filtered or counted in principle.
- Assignment.submissions is dynamic and templates call a.submissions.count().
- Backrefs let templates use a.faculty.name or sub.assignment.faculty_id.
- Dynamic relationships are useful for large child collections.
- For small collections, regular list-like relationships can be simpler for beginners.
- Lazy loading means related rows may be fetched when accessed, not necessarily in the original query.
- Too many lazy loads can cause N+1 query problems in larger apps.
- For larger analytics pages, eager loading could improve performance.
- For this beginner project size, dynamic relationships are understandable and acceptable.


---

## 19. Security

- Security is partly implemented and partly an area for improvement.
- This section separates what the app already does from what should be improved before real production use.


### Current protections and recommended improvements

- Secrets should live in .env locally and in a secret manager or secure App Engine environment configuration in production.
- The current app.yaml contains literal secret-like values; rotate any exposed values and move them out of the repository.
- Password hashes use pbkdf2:sha256 through Werkzeug, which is much safer than storing raw passwords.
- The reset_passwords scratch script intentionally sets all passwords to password123 and should not be run in production.
- Flask-Login protects many page routes, but the AI API routes currently do not all have explicit login_required decorators.
- CSRF protection is not currently visible in forms, so Flask-WTF or another CSRF layer would improve safety.
- File uploads use secure_filename, which helps avoid path traversal in filenames.
- File upload type and size validation should be tightened for real production beyond MAX_CONTENT_LENGTH.
- The global exception handler returns tracebacks to the browser with HTTP 200, which is useful for debugging but dangerous in production.
- AI-generated HTML is inserted into templates and should be sanitized if untrusted users can influence prompts.
- Notification mark-as-read filters by user_id and user_role, preventing users from marking someone else notification by ID alone.
- Faculty ownership checks protect editing and deleting modules, assignments, submissions, and meetings.
- Student/faculty role separation relies on get_id prefixes and hasattr checks.
- Email uniqueness is enforced at the ORM/database level.
- SQLAlchemy query methods protect against basic SQL injection by parameterizing queries.
- Environment variables should not be printed in logs.
- External API errors should not reveal full tokens or request headers.
- Remember-me sessions are convenient but require a strong SECRET_KEY.
- Use HTTPS in production so session cookies and forms are encrypted in transit.
- Consider adding secure cookie flags in production: SESSION_COOKIE_SECURE, SESSION_COOKIE_HTTPONLY, and SESSION_COOKIE_SAMESITE.

### Security checklist for this project

1. Rotate any keys that were stored in app.yaml or shared outside the local machine.
2. Move secrets to GCP Secret Manager or secure App Engine environment configuration.
3. Replace the global traceback handler with normal 500 behavior in production.
4. Add CSRF protection to every mutating form and POST endpoint.
5. Add login_required to AI endpoints or explicitly justify public access.
6. Validate and sanitize AI HTML before inserting it into pages.
7. Validate uploaded file type and scan or restrict file extensions.
8. Move durable uploads to Cloud Storage for production.
9. Add duplicate email checks in profile updates.
10. Add database uniqueness for Progress(student_id, module_id).
11. Add role-aware tests for student and faculty access boundaries.
12. Set secure cookie flags in production.
13. Avoid logging secrets or full external API errors containing credentials.
14. Rate-limit expensive AI endpoints.
15. Consider audit logs for faculty grading and account changes.

### Why secrets in source files are dangerous

- Anyone with repository access can copy secret values.
- Cloud logs, screenshots, or shared zips can leak source files.
- Keys in git history remain visible even after a later commit removes them.
- Rotating a leaked key means invalidating the old value and creating a new one.
- A safer pattern is to store only variable names in source code.
- Local .env should be ignored by git.
- Production secrets should be injected by the hosting platform.
- Documentation should show placeholders, never real keys.


---

## 20. Testing

- The current test_app.py is a scaffold, not a full test suite.
- Beginners should combine manual tests with automated tests as the app grows.


### Current test_app.py

- Imports app, db, Student, and Notification from app.py.
- Enters app.app_context.
- Tries to find the first student.
- Creates a simple Test student if missing.
- Comments mention Flask test_client user handling.
- The file ends with pass, so it does not currently assert behavior.
- It is better treated as an early experiment than a reliable test.

### Manual test plan

1. Start the local Flask server.
2. Visit the landing page.
3. Register a student.
4. Confirm redirect to course catalog.
5. Open a module.
6. Mark it started.
7. Mark it completed.
8. Return to catalog and confirm progress display.
9. Try AI summary with and without GROQ_API_KEY configured.
10. Generate quiz, flashcards, and mind map.
11. Confirm saved content appears after generation.
12. Log out.
13. Register or log in as faculty.
14. Create a module.
15. Create an assignment.
16. Create a meeting.
17. Post an announcement.
18. Check student notification dropdown.
19. Submit assignment as student.
20. Grade assignment as faculty.
21. Check student sees grade and feedback.
22. Check faculty analytics charts load.

### Automated tests to add

- Test student registration creates a Student and redirects.
- Test duplicate student registration flashes or redirects without duplicate row.
- Test faculty registration creates Faculty with specialization.
- Test student login accepts correct password and rejects wrong password.
- Test faculty_required blocks students from faculty dashboard.
- Test courses catalog redirects faculty users.
- Test update_progress creates a new Progress row.
- Test update_progress updates existing row without duplicate if uniqueness is added.
- Test dashboard assignments maps submissions correctly.
- Test file upload saves secure_filename path.
- Test faculty can create own module.
- Test faculty cannot edit another faculty module.
- Test assignment creation calls notification service with mocked methods.
- Test meeting creation creates Notification rows.
- Test announcement creation creates Notification rows.
- Test AI endpoints return friendly error when Groq key missing.
- Test quiz endpoint handles invalid JSON from mocked AI response.
- Test mark notification read only affects owner notification.
- Test profile update rejects duplicate email after validation is added.
- Test app index redirects based on current role.

### Example pytest direction

```python
# Example shape only. Add pytest and test database setup before using.
def test_index_public(client):
    response = client.get('/')
    assert response.status_code == 200

def test_student_register(client):
    response = client.post('/auth/register', data={
        'name': 'Ada Student',
        'email': 'ada@example.com',
        'phone': '9999999999',
        'password': 'password123',
    }, follow_redirects=False)
    assert response.status_code in (302, 303)
```

### Testing concepts

- A unit test checks one function or small behavior.
- An integration test checks multiple parts working together, such as route plus database.
- A fixture prepares reusable test data.
- A test client simulates browser requests without opening a browser.
- A mock replaces external systems such as Groq, Periskope, SMTP, or Twilio.
- A temporary database prevents tests from changing real local or production data.
- follow_redirects=True lets tests see the final page after a redirect.
- follow_redirects=False lets tests assert that a redirect happened.
- Assertions should check status code, database state, and important HTML or JSON content.
- Tests should not depend on real API keys.


---

## 21. Troubleshooting

- This section maps common symptoms to likely causes and fixes.
- Always check the terminal output, browser console, network tab, and Flask logs when debugging.

- Symptom: ModuleNotFoundError: flask.
- Likely fix: Activate the virtual environment and run pip install -r requirements.txt.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: Runtime starts but database tables missing.
- Likely fix: Open a page once so before_request calls db.create_all, or run scripts/init_db.py.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: Groq says no API key.
- Likely fix: Set GROQ_API_KEY in .env or production environment.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: Groq quota exceeded.
- Likely fix: Wait for quota reset or use a valid key with available credits.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: YouTube transcript unavailable.
- Likely fix: The AI endpoints fall back to topic-based prompts when transcript fetch fails.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: Faculty login redirects unexpectedly.
- Likely fix: Check whether current_user is a Student or Faculty and whether get_id prefixes are correct.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: Course catalog empty.
- Likely fix: Run scripts/init_db.py or database/elearning_platform.sql seed data.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: Assignment upload fails on App Engine.
- Likely fix: App Engine source filesystem is read-only; ensure fallback /tmp/uploads exists and remember /tmp is ephemeral.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: WhatsApp not sending.
- Likely fix: Check PERISKOPE_API_KEY, PERISKOPE_SENDER_PHONE, destination phone digits, and Periskope API response.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: Email not sending.
- Likely fix: Set MAIL_USERNAME and MAIL_PASSWORD, use a Gmail app password, and inspect notification logs.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: SMS not sending.
- Likely fix: Set Twilio credentials and verify phone format.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: Chart.js charts not visible.
- Likely fix: Check CDN connectivity and browser console errors.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: Light theme flashes dark first.
- Likely fix: The base templates include an early localStorage check to reduce FOUC.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: AI quiz JSON parse fails.
- Likely fix: The model may return markdown or invalid JSON; endpoint strips fences but still needs valid JSON.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: Cloud SQL connection fails.
- Likely fix: Verify cloud_sql_instances, Unix socket DATABASE_URL, database name, and App Engine service permissions.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: gcloud deploy timeout.
- Likely fix: Cloud Build timeout is 1600s; inspect Cloud Logging for dependency install or startup errors.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: Global error page returns HTTP 200.
- Likely fix: This is intentional in app.py for App Engine debugging but should be changed for production.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: Duplicate email crashes profile update.
- Likely fix: Add uniqueness validation before committing profile email changes.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: Saved content does not show.
- Likely fix: Generation saves only when current_user is authenticated and has student_id.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.

- Symptom: Notification dropdown empty.
- Likely fix: The context processor only loads unread notifications and limits them to 10.
- Beginner method: reproduce the issue, read the exact error message, find the route or file involved, and test one change at a time.


### Debugging by layer

- Browser layer: inspect console errors, failed fetch calls, missing CDN scripts, and HTML element IDs.
- Template layer: inspect Jinja variable names, loop data, conditions, and url_for endpoints.
- Route layer: print or log request.form, request.json, current_user role, and query results locally.
- Model layer: verify table exists, columns match models.py, and foreign keys are valid.
- Database layer: check DATABASE_URL, active database, seeded data, and unique constraints.
- AI layer: check GROQ_API_KEY, quota, JSON parsing, and prompt output shape.
- Notification layer: check credentials, phone formatting, safe fallback logs, and external API response bodies.
- Deployment layer: check app.yaml, Cloud SQL instance, Cloud Build logs, App Engine logs, and runtime imports.
- Filesystem layer: check upload folder exists and is writable for the current environment.
- Authentication layer: check session prefix, login route, get_id, and user_loader behavior.

### Common beginner mistakes

- Running scripts with a different Python interpreter than the server uses.
- Installing dependencies globally while the app uses a virtual environment.
- Editing .env but forgetting to restart the server.
- Using SQLite locally and MySQL in a script unintentionally because DATABASE_URL differs.
- Expecting app.db changes to appear in Cloud SQL.
- Forgetting that App Engine /tmp files are temporary.
- Assuming all AI endpoints require login when the decorators are not present.
- Assuming database/elearning_platform.sql defines every ORM table.
- Pasting real secrets into documentation or screenshots.
- Changing a Flask endpoint name without updating url_for references.
- Changing a template element ID without updating JavaScript getElementById calls.
- Changing a model column without updating SQL schema or migrations.
- Committing app.db or static/uploads by accident.
- Not checking browser network responses for JSON error messages.
- Trying to use Gmail SMTP with a normal password instead of an app password.


---

## 22. Glossary

- This glossary explains technical terms used throughout the project.
- Each term is written for beginners and tied back to Akshara Academy when possible.

- ACID: A set of database transaction guarantees: atomicity, consistency, isolation, durability.
- In Akshara Academy: look for ACID in the sections above or in the files that implement the related concept.
- Beginner memory hook: ACID is easier to remember when you connect it to a real route, model, template, or command.
- API: A structured way for one part of software to request service from another part.
- In Akshara Academy: look for API in the sections above or in the files that implement the related concept.
- Beginner memory hook: API is easier to remember when you connect it to a real route, model, template, or command.
- App Engine: Google Cloud platform service that runs web apps without managing servers directly.
- In Akshara Academy: look for App Engine in the sections above or in the files that implement the related concept.
- Beginner memory hook: App Engine is easier to remember when you connect it to a real route, model, template, or command.
- Blueprint: A Flask grouping mechanism for related routes.
- In Akshara Academy: look for Blueprint in the sections above or in the files that implement the related concept.
- Beginner memory hook: Blueprint is easier to remember when you connect it to a real route, model, template, or command.
- CDN: A network URL used to load libraries like Tailwind, Chart.js, Lucide, or marked.js.
- In Akshara Academy: look for CDN in the sections above or in the files that implement the related concept.
- Beginner memory hook: CDN is easier to remember when you connect it to a real route, model, template, or command.
- Cloud Build: Google Cloud CI/CD service used here to run gcloud app deploy.
- In Akshara Academy: look for Cloud Build in the sections above or in the files that implement the related concept.
- Beginner memory hook: Cloud Build is easier to remember when you connect it to a real route, model, template, or command.
- Cloud SQL: Managed relational database service on Google Cloud.
- In Akshara Academy: look for Cloud SQL in the sections above or in the files that implement the related concept.
- Beginner memory hook: Cloud SQL is easier to remember when you connect it to a real route, model, template, or command.
- Context processor: Flask hook that injects values into all templates.
- In Akshara Academy: look for Context processor in the sections above or in the files that implement the related concept.
- Beginner memory hook: Context processor is easier to remember when you connect it to a real route, model, template, or command.
- CRUD: Create, Read, Update, Delete operations.
- In Akshara Academy: look for CRUD in the sections above or in the files that implement the related concept.
- Beginner memory hook: CRUD is easier to remember when you connect it to a real route, model, template, or command.
- CSRF: Cross-site request forgery, an attack where a browser submits unwanted authenticated requests.
- In Akshara Academy: look for CSRF in the sections above or in the files that implement the related concept.
- Beginner memory hook: CSRF is easier to remember when you connect it to a real route, model, template, or command.
- Decorator: Python wrapper syntax used here for login_required and faculty_required.
- In Akshara Academy: look for Decorator in the sections above or in the files that implement the related concept.
- Beginner memory hook: Decorator is easier to remember when you connect it to a real route, model, template, or command.
- dotenv: A local file convention for storing environment variables during development.
- In Akshara Academy: look for dotenv in the sections above or in the files that implement the related concept.
- Beginner memory hook: dotenv is easier to remember when you connect it to a real route, model, template, or command.
- Endpoint: Named Flask route function used by url_for.
- In Akshara Academy: look for Endpoint in the sections above or in the files that implement the related concept.
- Beginner memory hook: Endpoint is easier to remember when you connect it to a real route, model, template, or command.
- Foreign key: Database column that points to a primary key in another table.
- In Akshara Academy: look for Foreign key in the sections above or in the files that implement the related concept.
- Beginner memory hook: Foreign key is easier to remember when you connect it to a real route, model, template, or command.
- Gunicorn: Production Python WSGI server.
- In Akshara Academy: look for Gunicorn in the sections above or in the files that implement the related concept.
- Beginner memory hook: Gunicorn is easier to remember when you connect it to a real route, model, template, or command.
- HTML: Markup language used by templates to structure pages.
- In Akshara Academy: look for HTML in the sections above or in the files that implement the related concept.
- Beginner memory hook: HTML is easier to remember when you connect it to a real route, model, template, or command.
- HTTP: Protocol used by browser requests and API responses.
- In Akshara Academy: look for HTTP in the sections above or in the files that implement the related concept.
- Beginner memory hook: HTTP is easier to remember when you connect it to a real route, model, template, or command.
- Jinja2: Template language used by Flask.
- In Akshara Academy: look for Jinja2 in the sections above or in the files that implement the related concept.
- Beginner memory hook: Jinja2 is easier to remember when you connect it to a real route, model, template, or command.
- JSON: Structured text format used by browser fetch calls and AI output.
- In Akshara Academy: look for JSON in the sections above or in the files that implement the related concept.
- Beginner memory hook: JSON is easier to remember when you connect it to a real route, model, template, or command.
- Lazy initialization: Delaying work until needed, such as creating tables on first request.
- In Akshara Academy: look for Lazy initialization in the sections above or in the files that implement the related concept.
- Beginner memory hook: Lazy initialization is easier to remember when you connect it to a real route, model, template, or command.
- Markdown: Lightweight text formatting parsed by marked.js in the faculty assistant.
- In Akshara Academy: look for Markdown in the sections above or in the files that implement the related concept.
- Beginner memory hook: Markdown is easier to remember when you connect it to a real route, model, template, or command.
- Model: ORM class representing a table.
- In Akshara Academy: look for Model in the sections above or in the files that implement the related concept.
- Beginner memory hook: Model is easier to remember when you connect it to a real route, model, template, or command.
- MVC: Model View Controller architectural idea.
- In Akshara Academy: look for MVC in the sections above or in the files that implement the related concept.
- Beginner memory hook: MVC is easier to remember when you connect it to a real route, model, template, or command.
- ORM: Object Relational Mapper, a way to use Python classes for database rows.
- In Akshara Academy: look for ORM in the sections above or in the files that implement the related concept.
- Beginner memory hook: ORM is easier to remember when you connect it to a real route, model, template, or command.
- Periskope: External service used for WhatsApp messages.
- In Akshara Academy: look for Periskope in the sections above or in the files that implement the related concept.
- Beginner memory hook: Periskope is easier to remember when you connect it to a real route, model, template, or command.
- Primary key: Unique identifier for a database row.
- In Akshara Academy: look for Primary key in the sections above or in the files that implement the related concept.
- Beginner memory hook: Primary key is easier to remember when you connect it to a real route, model, template, or command.
- Route: URL pattern connected to a Python function.
- In Akshara Academy: look for Route in the sections above or in the files that implement the related concept.
- Beginner memory hook: Route is easier to remember when you connect it to a real route, model, template, or command.
- Session: Server/browser login state maintained across requests.
- In Akshara Academy: look for Session in the sections above or in the files that implement the related concept.
- Beginner memory hook: Session is easier to remember when you connect it to a real route, model, template, or command.
- SQLAlchemy: Python ORM used by this project.
- In Akshara Academy: look for SQLAlchemy in the sections above or in the files that implement the related concept.
- Beginner memory hook: SQLAlchemy is easier to remember when you connect it to a real route, model, template, or command.
- SQLite: File-based database used locally when DATABASE_URL is absent.
- In Akshara Academy: look for SQLite in the sections above or in the files that implement the related concept.
- Beginner memory hook: SQLite is easier to remember when you connect it to a real route, model, template, or command.
- Template inheritance: Jinja feature where child templates extend base layouts.
- In Akshara Academy: look for Template inheritance in the sections above or in the files that implement the related concept.
- Beginner memory hook: Template inheritance is easier to remember when you connect it to a real route, model, template, or command.
- Twilio: External service used for SMS messages.
- In Akshara Academy: look for Twilio in the sections above or in the files that implement the related concept.
- Beginner memory hook: Twilio is easier to remember when you connect it to a real route, model, template, or command.
- Unix socket: Filesystem path used to connect App Engine to Cloud SQL.
- In Akshara Academy: look for Unix socket in the sections above or in the files that implement the related concept.
- Beginner memory hook: Unix socket is easier to remember when you connect it to a real route, model, template, or command.
- Werkzeug: Flask dependency that provides password hashing utilities.
- In Akshara Academy: look for Werkzeug in the sections above or in the files that implement the related concept.
- Beginner memory hook: Werkzeug is easier to remember when you connect it to a real route, model, template, or command.
- WSGI: Python web server interface used by Gunicorn.
- In Akshara Academy: look for WSGI in the sections above or in the files that implement the related concept.
- Beginner memory hook: WSGI is easier to remember when you connect it to a real route, model, template, or command.


---

## Appendix A. Line-by-Line Learning Expansion

- This appendix expands the guide with beginner checkpoints for every major component.
- It exists so a beginner can study the app slowly without jumping directly into dense code.


### file: app.py

- Study target: understand what app.py owns and what depends on it.
- Checkpoint 1: creates the Flask application object.
- Checkpoint 2: loads Config.
- Checkpoint 3: configures upload folders.
- Checkpoint 4: initializes SQLAlchemy and Flask-Login.
- Checkpoint 5: registers all blueprints.
- Checkpoint 6: creates tables lazily before the first request.
- Checkpoint 7: injects greetings and notifications into templates.
- Checkpoint 8: routes the public home page.
- Checkpoint 9: marks notifications as read.
- Checkpoint 10: returns developer traceback HTML for unhandled exceptions.
- Trace question: what calls app.py, and what does app.py call next?
- Data question: what data enters app.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if app.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect app.py?
- Testing question: what is the smallest useful test that proves app.py still works?

### file: config.py

- Study target: understand what config.py owns and what depends on it.
- Checkpoint 1: loads .env from the project root.
- Checkpoint 2: defines SECRET_KEY.
- Checkpoint 3: chooses DATABASE_URL when present.
- Checkpoint 4: falls back to local SQLite app.db.
- Checkpoint 5: disables SQLAlchemy modification tracking.
- Trace question: what calls config.py, and what does config.py call next?
- Data question: what data enters config.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if config.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect config.py?
- Testing question: what is the smallest useful test that proves config.py still works?

### file: models.py

- Study target: understand what models.py owns and what depends on it.
- Checkpoint 1: declares the shared db object.
- Checkpoint 2: maps Python classes to database tables.
- Checkpoint 3: defines student and faculty user objects.
- Checkpoint 4: defines learning content tables.
- Checkpoint 5: defines assignment and submission tables.
- Checkpoint 6: defines live meeting and announcement tables.
- Checkpoint 7: stores saved AI outputs as JSON text.
- Checkpoint 8: stores in-app notifications.
- Checkpoint 9: stores faculty assistant chat history.
- Trace question: what calls models.py, and what does models.py call next?
- Data question: what data enters models.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if models.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect models.py?
- Testing question: what is the smallest useful test that proves models.py still works?

### file: requirements.txt

- Study target: understand what requirements.txt owns and what depends on it.
- Checkpoint 1: pins Flask family packages.
- Checkpoint 2: adds MySQL support through PyMySQL.
- Checkpoint 3: adds HTTP requests support.
- Checkpoint 4: adds timezone support through pytz.
- Checkpoint 5: adds Groq SDK.
- Checkpoint 6: adds YouTube transcript extraction.
- Checkpoint 7: adds Twilio SMS support.
- Checkpoint 8: adds Gunicorn for App Engine.
- Checkpoint 9: adds dotenv for local configuration.
- Checkpoint 10: adds cryptography needed by some MySQL setups.
- Trace question: what calls requirements.txt, and what does requirements.txt call next?
- Data question: what data enters requirements.txt, what data leaves it, and where is that data stored?
- Failure question: what would break first if requirements.txt were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect requirements.txt?
- Testing question: what is the smallest useful test that proves requirements.txt still works?

### file: app.yaml

- Study target: understand what app.yaml owns and what depends on it.
- Checkpoint 1: declares Python 3.11 runtime.
- Checkpoint 2: starts Gunicorn with two workers.
- Checkpoint 3: sets timeout to 120 seconds.
- Checkpoint 4: declares environment variables for production.
- Checkpoint 5: configures a Cloud SQL instance binding.
- Checkpoint 6: currently contains literal secret-like values that should be moved to a safer secret store.
- Trace question: what calls app.yaml, and what does app.yaml call next?
- Data question: what data enters app.yaml, what data leaves it, and where is that data stored?
- Failure question: what would break first if app.yaml were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect app.yaml?
- Testing question: what is the smallest useful test that proves app.yaml still works?

### file: cloudbuild.yaml

- Study target: understand what cloudbuild.yaml owns and what depends on it.
- Checkpoint 1: runs the Google Cloud SDK builder.
- Checkpoint 2: executes gcloud app deploy app.yaml.
- Checkpoint 3: sets a generous build timeout.
- Checkpoint 4: sends logs to Cloud Logging only.
- Trace question: what calls cloudbuild.yaml, and what does cloudbuild.yaml call next?
- Data question: what data enters cloudbuild.yaml, what data leaves it, and where is that data stored?
- Failure question: what would break first if cloudbuild.yaml were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect cloudbuild.yaml?
- Testing question: what is the smallest useful test that proves cloudbuild.yaml still works?

### file: README.md

- Study target: understand what README.md owns and what depends on it.
- Checkpoint 1: summarizes the platform.
- Checkpoint 2: lists production-ready features.
- Checkpoint 3: describes the high-level architecture.
- Checkpoint 4: points developers toward setup and deployment.
- Checkpoint 5: links to this complete beginner guide.
- Trace question: what calls README.md, and what does README.md call next?
- Data question: what data enters README.md, what data leaves it, and where is that data stored?
- Failure question: what would break first if README.md were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect README.md?
- Testing question: what is the smallest useful test that proves README.md still works?

### file: GUIDE_GENERATION_PROMPT.md

- Study target: understand what GUIDE_GENERATION_PROMPT.md owns and what depends on it.
- Checkpoint 1: contains the requested guide scope.
- Checkpoint 2: defines the expected sections.
- Checkpoint 3: lists project context.
- Checkpoint 4: requests beginner-friendly exhaustive documentation.
- Checkpoint 5: asks the guide to be written to COMPLETE_BEGINNER_GUIDE.md.
- Trace question: what calls GUIDE_GENERATION_PROMPT.md, and what does GUIDE_GENERATION_PROMPT.md call next?
- Data question: what data enters GUIDE_GENERATION_PROMPT.md, what data leaves it, and where is that data stored?
- Failure question: what would break first if GUIDE_GENERATION_PROMPT.md were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GUIDE_GENERATION_PROMPT.md?
- Testing question: what is the smallest useful test that proves GUIDE_GENERATION_PROMPT.md still works?

### file: COMPLETE_BEGINNER_GUIDE.md

- Study target: understand what COMPLETE_BEGINNER_GUIDE.md owns and what depends on it.
- Checkpoint 1: this file.
- Checkpoint 2: contains the long-form explanation.
- Checkpoint 3: should be regenerated when the app changes significantly.
- Checkpoint 4: is not application runtime code.
- Trace question: what calls COMPLETE_BEGINNER_GUIDE.md, and what does COMPLETE_BEGINNER_GUIDE.md call next?
- Data question: what data enters COMPLETE_BEGINNER_GUIDE.md, what data leaves it, and where is that data stored?
- Failure question: what would break first if COMPLETE_BEGINNER_GUIDE.md were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect COMPLETE_BEGINNER_GUIDE.md?
- Testing question: what is the smallest useful test that proves COMPLETE_BEGINNER_GUIDE.md still works?

### file: .env

- Study target: understand what .env owns and what depends on it.
- Checkpoint 1: stores local secrets and connection strings.
- Checkpoint 2: is loaded by config.py and ai_services.py.
- Checkpoint 3: is ignored by git.
- Checkpoint 4: must never be pasted into public documentation.
- Checkpoint 5: contains keys such as SECRET_KEY, GROQ_API_KEY, DATABASE_URL, and Periskope fields.
- Trace question: what calls .env, and what does .env call next?
- Data question: what data enters .env, what data leaves it, and where is that data stored?
- Failure question: what would break first if .env were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect .env?
- Testing question: what is the smallest useful test that proves .env still works?

### file: .gitignore

- Study target: understand what .gitignore owns and what depends on it.
- Checkpoint 1: ignores virtual environments.
- Checkpoint 2: ignores Python cache files.
- Checkpoint 3: ignores operating system files.
- Checkpoint 4: ignores SQLite database files.
- Checkpoint 5: ignores runtime uploads.
- Checkpoint 6: ignores .env.
- Trace question: what calls .gitignore, and what does .gitignore call next?
- Data question: what data enters .gitignore, what data leaves it, and where is that data stored?
- Failure question: what would break first if .gitignore were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect .gitignore?
- Testing question: what is the smallest useful test that proves .gitignore still works?

### file: .gcloudignore

- Study target: understand what .gcloudignore owns and what depends on it.
- Checkpoint 1: excludes .git metadata.
- Checkpoint 2: excludes .gitignore.
- Checkpoint 3: excludes Python cache folders.
- Checkpoint 4: prevents selected local-only files from being uploaded by gcloud.
- Trace question: what calls .gcloudignore, and what does .gcloudignore call next?
- Data question: what data enters .gcloudignore, what data leaves it, and where is that data stored?
- Failure question: what would break first if .gcloudignore were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect .gcloudignore?
- Testing question: what is the smallest useful test that proves .gcloudignore still works?

### file: app.db

- Study target: understand what app.db owns and what depends on it.
- Checkpoint 1: created for local development when DATABASE_URL is absent.
- Checkpoint 2: stores the same ORM tables locally.
- Checkpoint 3: is ignored by git.
- Checkpoint 4: is useful for quick demos.
- Checkpoint 5: is not the production Cloud SQL database.
- Trace question: what calls app.db, and what does app.db call next?
- Data question: what data enters app.db, what data leaves it, and where is that data stored?
- Failure question: what would break first if app.db were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect app.db?
- Testing question: what is the smallest useful test that proves app.db still works?

### file: instance/app.db

- Study target: understand what instance/app.db owns and what depends on it.
- Checkpoint 1: may appear when Flask or SQLAlchemy resolves instance-relative storage.
- Checkpoint 2: is local runtime state.
- Checkpoint 3: should not be deployed as source code.
- Checkpoint 4: can be deleted and recreated if local data can be lost.
- Trace question: what calls instance/app.db, and what does instance/app.db call next?
- Data question: what data enters instance/app.db, what data leaves it, and where is that data stored?
- Failure question: what would break first if instance/app.db were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect instance/app.db?
- Testing question: what is the smallest useful test that proves instance/app.db still works?

### file: test_app.py

- Study target: understand what test_app.py owns and what depends on it.
- Checkpoint 1: imports the Flask app and models.
- Checkpoint 2: tries to locate or create a test student.
- Checkpoint 3: opens an app context.
- Checkpoint 4: contains comments about Flask test client login.
- Checkpoint 5: is not yet a complete automated test suite.
- Trace question: what calls test_app.py, and what does test_app.py call next?
- Data question: what data enters test_app.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if test_app.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect test_app.py?
- Testing question: what is the smallest useful test that proves test_app.py still works?

### file: database/datasql.sql

- Study target: understand what database/datasql.sql owns and what depends on it.
- Checkpoint 1: creates an older elearning database.
- Checkpoint 2: defines users, courses, lessons, and enrollments.
- Checkpoint 3: seeds two sample courses.
- Checkpoint 4: does not match the current SQLAlchemy ORM.
- Checkpoint 5: is useful as a historical beginner schema example.
- Trace question: what calls database/datasql.sql, and what does database/datasql.sql call next?
- Data question: what data enters database/datasql.sql, what data leaves it, and where is that data stored?
- Failure question: what would break first if database/datasql.sql were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect database/datasql.sql?
- Testing question: what is the smallest useful test that proves database/datasql.sql still works?

### file: database/elearning_platform.sql

- Study target: understand what database/elearning_platform.sql owns and what depends on it.
- Checkpoint 1: creates elearning_platform database.
- Checkpoint 2: defines core student, faculty, module, progress, assignment, submission, meeting, announcement, and saved AI tables.
- Checkpoint 3: adds indexes on student email, faculty email, and module category.
- Checkpoint 4: seeds DBMS, HTML, and Java modules.
- Checkpoint 5: does not include the later ORM-only Notification and FacultyChatHistory tables.
- Trace question: what calls database/elearning_platform.sql, and what does database/elearning_platform.sql call next?
- Data question: what data enters database/elearning_platform.sql, what data leaves it, and where is that data stored?
- Failure question: what would break first if database/elearning_platform.sql were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect database/elearning_platform.sql?
- Testing question: what is the smallest useful test that proves database/elearning_platform.sql still works?

### file: scripts/init_db.py

- Study target: understand what scripts/init_db.py owns and what depends on it.
- Checkpoint 1: imports the configured app.
- Checkpoint 2: can create a MySQL database if the URL is MySQL-like.
- Checkpoint 3: calls db.create_all inside app context.
- Checkpoint 4: seeds dummy modules.
- Checkpoint 5: creates a test student.
- Checkpoint 6: skips seeding when modules already exist.
- Trace question: what calls scripts/init_db.py, and what does scripts/init_db.py call next?
- Data question: what data enters scripts/init_db.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if scripts/init_db.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect scripts/init_db.py?
- Testing question: what is the smallest useful test that proves scripts/init_db.py still works?

### file: scripts/add_new_courses.py

- Study target: understand what scripts/add_new_courses.py owns and what depends on it.
- Checkpoint 1: adds HTML, Java, and DBMS modules.
- Checkpoint 2: uses app context.
- Checkpoint 3: checks by title to avoid duplicates.
- Checkpoint 4: commits new modules to the configured database.
- Trace question: what calls scripts/add_new_courses.py, and what does scripts/add_new_courses.py call next?
- Data question: what data enters scripts/add_new_courses.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if scripts/add_new_courses.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect scripts/add_new_courses.py?
- Testing question: what is the smallest useful test that proves scripts/add_new_courses.py still works?

### file: scratch/reset_passwords.py

- Study target: understand what scratch/reset_passwords.py owns and what depends on it.
- Checkpoint 1: adds the project root to sys.path.
- Checkpoint 2: imports app, db, Student, and Faculty.
- Checkpoint 3: sets every student and faculty password to password123.
- Checkpoint 4: is useful only for local demos or emergency resets.
- Checkpoint 5: must be handled carefully because it changes all account credentials.
- Trace question: what calls scratch/reset_passwords.py, and what does scratch/reset_passwords.py call next?
- Data question: what data enters scratch/reset_passwords.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if scratch/reset_passwords.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect scratch/reset_passwords.py?
- Testing question: what is the smallest useful test that proves scratch/reset_passwords.py still works?

### file: routes/__init__.py

- Study target: understand what routes/__init__.py owns and what depends on it.
- Checkpoint 1: makes routes a Python package.
- Checkpoint 2: contains no runtime logic.
- Checkpoint 3: allows imports such as routes.auth.
- Trace question: what calls routes/__init__.py, and what does routes/__init__.py call next?
- Data question: what data enters routes/__init__.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if routes/__init__.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect routes/__init__.py?
- Testing question: what is the smallest useful test that proves routes/__init__.py still works?

### file: routes/auth.py

- Study target: understand what routes/auth.py owns and what depends on it.
- Checkpoint 1: defines auth_bp.
- Checkpoint 2: serves student login.
- Checkpoint 3: serves student registration.
- Checkpoint 4: hashes passwords with pbkdf2 sha256.
- Checkpoint 5: checks passwords on login.
- Checkpoint 6: logs students in with remember=True.
- Checkpoint 7: logs users out.
- Trace question: what calls routes/auth.py, and what does routes/auth.py call next?
- Data question: what data enters routes/auth.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if routes/auth.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect routes/auth.py?
- Testing question: what is the smallest useful test that proves routes/auth.py still works?

### file: routes/faculty_auth.py

- Study target: understand what routes/faculty_auth.py owns and what depends on it.
- Checkpoint 1: defines faculty_auth_bp.
- Checkpoint 2: serves faculty login.
- Checkpoint 3: serves faculty registration.
- Checkpoint 4: stores faculty specialization.
- Checkpoint 5: hashes faculty passwords.
- Checkpoint 6: logs faculty users in and out.
- Trace question: what calls routes/faculty_auth.py, and what does routes/faculty_auth.py call next?
- Data question: what data enters routes/faculty_auth.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if routes/faculty_auth.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect routes/faculty_auth.py?
- Testing question: what is the smallest useful test that proves routes/faculty_auth.py still works?

### file: routes/courses.py

- Study target: understand what routes/courses.py owns and what depends on it.
- Checkpoint 1: extracts YouTube IDs from URLs.
- Checkpoint 2: groups modules by category.
- Checkpoint 3: loads student progress.
- Checkpoint 4: renders the course catalog.
- Checkpoint 5: renders a single module view.
- Checkpoint 6: updates progress from browser fetch calls.
- Trace question: what calls routes/courses.py, and what does routes/courses.py call next?
- Data question: what data enters routes/courses.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if routes/courses.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect routes/courses.py?
- Testing question: what is the smallest useful test that proves routes/courses.py still works?

### file: routes/dashboard.py

- Study target: understand what routes/dashboard.py owns and what depends on it.
- Checkpoint 1: renders student dashboard metrics.
- Checkpoint 2: renders a learning plan.
- Checkpoint 3: renders schedule and meetings.
- Checkpoint 4: renders AI tools with saved AI content.
- Checkpoint 5: renders assignments and submissions.
- Checkpoint 6: renders announcements.
- Checkpoint 7: edits student profile.
- Checkpoint 8: handles assignment file upload.
- Trace question: what calls routes/dashboard.py, and what does routes/dashboard.py call next?
- Data question: what data enters routes/dashboard.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if routes/dashboard.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect routes/dashboard.py?
- Testing question: what is the smallest useful test that proves routes/dashboard.py still works?

### file: routes/ai_services.py

- Study target: understand what routes/ai_services.py owns and what depends on it.
- Checkpoint 1: loads Groq API key.
- Checkpoint 2: initializes Groq client.
- Checkpoint 3: loads YouTubeTranscriptApi when installed.
- Checkpoint 4: wraps model calls in ai_generate.
- Checkpoint 5: formats friendly API errors.
- Checkpoint 6: summarizes lectures.
- Checkpoint 7: answers course chatbot questions.
- Checkpoint 8: generates notes.
- Checkpoint 9: generates schedules.
- Checkpoint 10: generates and saves quizzes, flashcards, and mind maps.
- Trace question: what calls routes/ai_services.py, and what does routes/ai_services.py call next?
- Data question: what data enters routes/ai_services.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if routes/ai_services.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect routes/ai_services.py?
- Testing question: what is the smallest useful test that proves routes/ai_services.py still works?

### file: routes/faculty.py

- Study target: understand what routes/faculty.py owns and what depends on it.
- Checkpoint 1: defines faculty_required decorator.
- Checkpoint 2: renders faculty dashboard.
- Checkpoint 3: implements module CRUD.
- Checkpoint 4: creates assignments and notifies students.
- Checkpoint 5: views and grades submissions.
- Checkpoint 6: creates and deletes live meetings.
- Checkpoint 7: builds student analytics.
- Checkpoint 8: posts announcements.
- Checkpoint 9: edits faculty profiles.
- Checkpoint 10: implements the faculty AI assistant with chat history.
- Trace question: what calls routes/faculty.py, and what does routes/faculty.py call next?
- Data question: what data enters routes/faculty.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if routes/faculty.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect routes/faculty.py?
- Testing question: what is the smallest useful test that proves routes/faculty.py still works?

### file: services/__init__.py

- Study target: understand what services/__init__.py owns and what depends on it.
- Checkpoint 1: makes services a Python package.
- Checkpoint 2: contains no application logic.
- Checkpoint 3: supports importing services.notifications.
- Trace question: what calls services/__init__.py, and what does services/__init__.py call next?
- Data question: what data enters services/__init__.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if services/__init__.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect services/__init__.py?
- Testing question: what is the smallest useful test that proves services/__init__.py still works?

### file: services/notifications.py

- Study target: understand what services/notifications.py owns and what depends on it.
- Checkpoint 1: sets up a logging fallback.
- Checkpoint 2: sends email through Gmail SMTP.
- Checkpoint 3: sends SMS through Twilio.
- Checkpoint 4: sends WhatsApp through Periskope.
- Checkpoint 5: normalizes Indian phone numbers.
- Checkpoint 6: logs safe fallback messages when credentials are missing.
- Checkpoint 7: bundles assignment, announcement, and meeting notification flows.
- Trace question: what calls services/notifications.py, and what does services/notifications.py call next?
- Data question: what data enters services/notifications.py, what data leaves it, and where is that data stored?
- Failure question: what would break first if services/notifications.py were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect services/notifications.py?
- Testing question: what is the smallest useful test that proves services/notifications.py still works?

### file: static/css/akshara.css

- Study target: understand what static/css/akshara.css owns and what depends on it.
- Checkpoint 1: defines dark and light theme CSS variables.
- Checkpoint 2: sets fonts and base layout.
- Checkpoint 3: styles sidebar, topbar, cards, buttons, course cards, toast messages, auth pages, notification dropdown, and utility classes.
- Checkpoint 4: uses green and orange brand accents.
- Checkpoint 5: supports responsive grids.
- Trace question: what calls static/css/akshara.css, and what does static/css/akshara.css call next?
- Data question: what data enters static/css/akshara.css, what data leaves it, and where is that data stored?
- Failure question: what would break first if static/css/akshara.css were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect static/css/akshara.css?
- Testing question: what is the smallest useful test that proves static/css/akshara.css still works?

### file: static/js/akshara.js

- Study target: understand what static/js/akshara.js owns and what depends on it.
- Checkpoint 1: creates toast notifications.
- Checkpoint 2: animates custom cursor and cursor ring.
- Checkpoint 3: observes DOM changes to attach cursor events.
- Checkpoint 4: toggles notification dropdown.
- Checkpoint 5: marks notifications as read through fetch.
- Checkpoint 6: toggles light and dark theme through localStorage.
- Trace question: what calls static/js/akshara.js, and what does static/js/akshara.js call next?
- Data question: what data enters static/js/akshara.js, what data leaves it, and where is that data stored?
- Failure question: what would break first if static/js/akshara.js were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect static/js/akshara.js?
- Testing question: what is the smallest useful test that proves static/js/akshara.js still works?

### file: static/img/

- Study target: understand what static/img/ owns and what depends on it.
- Checkpoint 1: currently empty.
- Checkpoint 2: reserved for future images or icons.
- Checkpoint 3: served by Flask through the static folder.
- Trace question: what calls static/img/, and what does static/img/ call next?
- Data question: what data enters static/img/, what data leaves it, and where is that data stored?
- Failure question: what would break first if static/img/ were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect static/img/?
- Testing question: what is the smallest useful test that proves static/img/ still works?

### file: static/uploads/

- Study target: understand what static/uploads/ owns and what depends on it.
- Checkpoint 1: contains videos and submissions subdirectories.
- Checkpoint 2: is ignored by git.
- Checkpoint 3: is used by assignment file submission.
- Checkpoint 4: may fall back to /tmp/uploads on App Engine because source filesystem can be read-only.
- Trace question: what calls static/uploads/, and what does static/uploads/ call next?
- Data question: what data enters static/uploads/, what data leaves it, and where is that data stored?
- Failure question: what would break first if static/uploads/ were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect static/uploads/?
- Testing question: what is the smallest useful test that proves static/uploads/ still works?

### file: templates/base.html

- Study target: understand what templates/base.html owns and what depends on it.
- Checkpoint 1: loads Tailwind CDN, Lucide, Chart.js, Google fonts, Akshara CSS, and shared JS.
- Checkpoint 2: applies saved light theme early.
- Checkpoint 3: renders student sidebar.
- Checkpoint 4: renders topbar greeting and notification dropdown.
- Checkpoint 5: contains the main Jinja content block.
- Trace question: what calls templates/base.html, and what does templates/base.html call next?
- Data question: what data enters templates/base.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/base.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/base.html?
- Testing question: what is the smallest useful test that proves templates/base.html still works?

### file: templates/landing.html

- Study target: understand what templates/landing.html owns and what depends on it.
- Checkpoint 1: renders public navigation.
- Checkpoint 2: offers student and faculty login/register dropdowns.
- Checkpoint 3: shows a hero section.
- Checkpoint 4: shows feature cards for AI, dashboard, assistant, and learning paths.
- Trace question: what calls templates/landing.html, and what does templates/landing.html call next?
- Data question: what data enters templates/landing.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/landing.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/landing.html?
- Testing question: what is the smallest useful test that proves templates/landing.html still works?

### file: templates/auth/login.html

- Study target: understand what templates/auth/login.html owns and what depends on it.
- Checkpoint 1: posts credentials to auth.login.
- Checkpoint 2: shows flash errors.
- Checkpoint 3: links to registration and faculty login.
- Checkpoint 4: uses shared Akshara auth styling.
- Trace question: what calls templates/auth/login.html, and what does templates/auth/login.html call next?
- Data question: what data enters templates/auth/login.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/auth/login.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/auth/login.html?
- Testing question: what is the smallest useful test that proves templates/auth/login.html still works?

### file: templates/auth/register.html

- Study target: understand what templates/auth/register.html owns and what depends on it.
- Checkpoint 1: posts name, email, phone, and password to auth.register.
- Checkpoint 2: links back to student login.
- Checkpoint 3: uses shared Akshara auth styling.
- Trace question: what calls templates/auth/register.html, and what does templates/auth/register.html call next?
- Data question: what data enters templates/auth/register.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/auth/register.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/auth/register.html?
- Testing question: what is the smallest useful test that proves templates/auth/register.html still works?

### file: templates/courses/catalog.html

- Study target: understand what templates/courses/catalog.html owns and what depends on it.
- Checkpoint 1: loops through grouped modules.
- Checkpoint 2: renders course cards by category.
- Checkpoint 3: shows progress status based on Progress rows.
- Checkpoint 4: animates progress fills.
- Checkpoint 5: links to module_view.
- Trace question: what calls templates/courses/catalog.html, and what does templates/courses/catalog.html call next?
- Data question: what data enters templates/courses/catalog.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/courses/catalog.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/courses/catalog.html?
- Testing question: what is the smallest useful test that proves templates/courses/catalog.html still works?

### file: templates/courses/module_view.html

- Study target: understand what templates/courses/module_view.html owns and what depends on it.
- Checkpoint 1: embeds YouTube video.
- Checkpoint 2: shows module metadata.
- Checkpoint 3: marks started or completed via fetch.
- Checkpoint 4: calls AI summary endpoint.
- Checkpoint 5: calls AI notes endpoint.
- Checkpoint 6: implements course tutor chatbot UI.
- Checkpoint 7: uses module-specific CSS and JS.
- Trace question: what calls templates/courses/module_view.html, and what does templates/courses/module_view.html call next?
- Data question: what data enters templates/courses/module_view.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/courses/module_view.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/courses/module_view.html?
- Testing question: what is the smallest useful test that proves templates/courses/module_view.html still works?

### file: templates/dashboard/student_dashboard.html

- Study target: understand what templates/dashboard/student_dashboard.html owns and what depends on it.
- Checkpoint 1: shows real progress metrics.
- Checkpoint 2: shows quick action cards.
- Checkpoint 3: links to catalog, plan, schedule, and tools.
- Checkpoint 4: shows recent announcements.
- Trace question: what calls templates/dashboard/student_dashboard.html, and what does templates/dashboard/student_dashboard.html call next?
- Data question: what data enters templates/dashboard/student_dashboard.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/dashboard/student_dashboard.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/dashboard/student_dashboard.html?
- Testing question: what is the smallest useful test that proves templates/dashboard/student_dashboard.html still works?

### file: templates/dashboard/course_plan.html

- Study target: understand what templates/dashboard/course_plan.html owns and what depends on it.
- Checkpoint 1: shows recommended modules.
- Checkpoint 2: displays progress state.
- Checkpoint 3: links students into modules.
- Checkpoint 4: uses fallback empty state.
- Trace question: what calls templates/dashboard/course_plan.html, and what does templates/dashboard/course_plan.html call next?
- Data question: what data enters templates/dashboard/course_plan.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/dashboard/course_plan.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/dashboard/course_plan.html?
- Testing question: what is the smallest useful test that proves templates/dashboard/course_plan.html still works?

### file: templates/dashboard/schedule.html

- Study target: understand what templates/dashboard/schedule.html owns and what depends on it.
- Checkpoint 1: shows demo stats.
- Checkpoint 2: renders a randomized learning heatmap.
- Checkpoint 3: renders a browser calendar.
- Checkpoint 4: marks upcoming meeting days.
- Checkpoint 5: calls the AI schedule endpoint.
- Checkpoint 6: lists upcoming live classes.
- Trace question: what calls templates/dashboard/schedule.html, and what does templates/dashboard/schedule.html call next?
- Data question: what data enters templates/dashboard/schedule.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/dashboard/schedule.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/dashboard/schedule.html?
- Testing question: what is the smallest useful test that proves templates/dashboard/schedule.html still works?

### file: templates/dashboard/tools.html

- Study target: understand what templates/dashboard/tools.html owns and what depends on it.
- Checkpoint 1: implements tabs for quiz, flashcards, mind map, and saved content.
- Checkpoint 2: calls AI quiz endpoint.
- Checkpoint 3: auto-grades multiple choice answers.
- Checkpoint 4: calls AI flashcard endpoint.
- Checkpoint 5: renders flip cards.
- Checkpoint 6: calls AI mindmap endpoint.
- Checkpoint 7: draws mind map on canvas.
- Checkpoint 8: loads saved generated materials.
- Trace question: what calls templates/dashboard/tools.html, and what does templates/dashboard/tools.html call next?
- Data question: what data enters templates/dashboard/tools.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/dashboard/tools.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/dashboard/tools.html?
- Testing question: what is the smallest useful test that proves templates/dashboard/tools.html still works?

### file: templates/dashboard/assignments.html

- Study target: understand what templates/dashboard/assignments.html owns and what depends on it.
- Checkpoint 1: lists all assignments.
- Checkpoint 2: shows due dates and status.
- Checkpoint 3: links submitted files.
- Checkpoint 4: shows grade and feedback.
- Checkpoint 5: posts multipart file uploads to submit_assignment.
- Trace question: what calls templates/dashboard/assignments.html, and what does templates/dashboard/assignments.html call next?
- Data question: what data enters templates/dashboard/assignments.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/dashboard/assignments.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/dashboard/assignments.html?
- Testing question: what is the smallest useful test that proves templates/dashboard/assignments.html still works?

### file: templates/dashboard/announcements.html

- Study target: understand what templates/dashboard/announcements.html owns and what depends on it.
- Checkpoint 1: lists announcements newest first.
- Checkpoint 2: shows faculty or platform author.
- Checkpoint 3: formats announcement dates and message text.
- Trace question: what calls templates/dashboard/announcements.html, and what does templates/dashboard/announcements.html call next?
- Data question: what data enters templates/dashboard/announcements.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/dashboard/announcements.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/dashboard/announcements.html?
- Testing question: what is the smallest useful test that proves templates/dashboard/announcements.html still works?

### file: templates/dashboard/profile.html

- Study target: understand what templates/dashboard/profile.html owns and what depends on it.
- Checkpoint 1: shows current name, email, and phone.
- Checkpoint 2: posts profile changes to dashboard.profile.
- Checkpoint 3: uses shared form controls.
- Trace question: what calls templates/dashboard/profile.html, and what does templates/dashboard/profile.html call next?
- Data question: what data enters templates/dashboard/profile.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/dashboard/profile.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/dashboard/profile.html?
- Testing question: what is the smallest useful test that proves templates/dashboard/profile.html still works?

### file: templates/faculty/base_faculty.html

- Study target: understand what templates/faculty/base_faculty.html owns and what depends on it.
- Checkpoint 1: loads faculty layout CSS and JS.
- Checkpoint 2: renders faculty sidebar.
- Checkpoint 3: sets active navigation based on endpoint.
- Checkpoint 4: shows faculty identity and specialization.
- Checkpoint 5: renders topbar and notifications.
- Checkpoint 6: contains faculty content block.
- Trace question: what calls templates/faculty/base_faculty.html, and what does templates/faculty/base_faculty.html call next?
- Data question: what data enters templates/faculty/base_faculty.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/faculty/base_faculty.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/faculty/base_faculty.html?
- Testing question: what is the smallest useful test that proves templates/faculty/base_faculty.html still works?

### file: templates/faculty/login.html

- Study target: understand what templates/faculty/login.html owns and what depends on it.
- Checkpoint 1: posts credentials to faculty_auth.login.
- Checkpoint 2: links to faculty registration.
- Checkpoint 3: links back to student login.
- Trace question: what calls templates/faculty/login.html, and what does templates/faculty/login.html call next?
- Data question: what data enters templates/faculty/login.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/faculty/login.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/faculty/login.html?
- Testing question: what is the smallest useful test that proves templates/faculty/login.html still works?

### file: templates/faculty/register.html

- Study target: understand what templates/faculty/register.html owns and what depends on it.
- Checkpoint 1: posts name, email, phone, password, and specialization.
- Checkpoint 2: creates faculty accounts.
- Checkpoint 3: links back to faculty login.
- Trace question: what calls templates/faculty/register.html, and what does templates/faculty/register.html call next?
- Data question: what data enters templates/faculty/register.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/faculty/register.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/faculty/register.html?
- Testing question: what is the smallest useful test that proves templates/faculty/register.html still works?

### file: templates/faculty/dashboard.html

- Study target: understand what templates/faculty/dashboard.html owns and what depends on it.
- Checkpoint 1: shows faculty stats.
- Checkpoint 2: shows modules, students, pending submissions, meetings, announcements.
- Checkpoint 3: links to create course, assignment, and meetings.
- Trace question: what calls templates/faculty/dashboard.html, and what does templates/faculty/dashboard.html call next?
- Data question: what data enters templates/faculty/dashboard.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/faculty/dashboard.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/faculty/dashboard.html?
- Testing question: what is the smallest useful test that proves templates/faculty/dashboard.html still works?

### file: templates/faculty/courses.html

- Study target: understand what templates/faculty/courses.html owns and what depends on it.
- Checkpoint 1: lists modules owned by current faculty.
- Checkpoint 2: links to create and edit modules.
- Checkpoint 3: posts delete forms with confirm prompts.
- Trace question: what calls templates/faculty/courses.html, and what does templates/faculty/courses.html call next?
- Data question: what data enters templates/faculty/courses.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/faculty/courses.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/faculty/courses.html?
- Testing question: what is the smallest useful test that proves templates/faculty/courses.html still works?

### file: templates/faculty/course_form.html

- Study target: understand what templates/faculty/course_form.html owns and what depends on it.
- Checkpoint 1: serves both create and edit flows.
- Checkpoint 2: posts title, category, difficulty, duration, and YouTube URL.
- Checkpoint 3: uses Jinja conditional action URL.
- Trace question: what calls templates/faculty/course_form.html, and what does templates/faculty/course_form.html call next?
- Data question: what data enters templates/faculty/course_form.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/faculty/course_form.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/faculty/course_form.html?
- Testing question: what is the smallest useful test that proves templates/faculty/course_form.html still works?

### file: templates/faculty/assignments.html

- Study target: understand what templates/faculty/assignments.html owns and what depends on it.
- Checkpoint 1: lists assignments owned by faculty.
- Checkpoint 2: shows due dates.
- Checkpoint 3: links to submissions per assignment.
- Checkpoint 4: links to create new assignment.
- Trace question: what calls templates/faculty/assignments.html, and what does templates/faculty/assignments.html call next?
- Data question: what data enters templates/faculty/assignments.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/faculty/assignments.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/faculty/assignments.html?
- Testing question: what is the smallest useful test that proves templates/faculty/assignments.html still works?

### file: templates/faculty/assignment_form.html

- Study target: understand what templates/faculty/assignment_form.html owns and what depends on it.
- Checkpoint 1: posts title, description, deadline, and module.
- Checkpoint 2: can be prefilled by assistant query parameters.
- Checkpoint 3: returns to assignment list on cancel.
- Trace question: what calls templates/faculty/assignment_form.html, and what does templates/faculty/assignment_form.html call next?
- Data question: what data enters templates/faculty/assignment_form.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/faculty/assignment_form.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/faculty/assignment_form.html?
- Testing question: what is the smallest useful test that proves templates/faculty/assignment_form.html still works?

### file: templates/faculty/submissions.html

- Study target: understand what templates/faculty/submissions.html owns and what depends on it.
- Checkpoint 1: lists student submissions for one assignment.
- Checkpoint 2: links submitted files.
- Checkpoint 3: posts grade and feedback.
- Checkpoint 4: protects route through faculty_required.
- Trace question: what calls templates/faculty/submissions.html, and what does templates/faculty/submissions.html call next?
- Data question: what data enters templates/faculty/submissions.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/faculty/submissions.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/faculty/submissions.html?
- Testing question: what is the smallest useful test that proves templates/faculty/submissions.html still works?

### file: templates/faculty/meetings.html

- Study target: understand what templates/faculty/meetings.html owns and what depends on it.
- Checkpoint 1: posts live meeting title, link, and schedule.
- Checkpoint 2: lists existing meetings.
- Checkpoint 3: links to join meetings.
- Checkpoint 4: posts deletion forms.
- Trace question: what calls templates/faculty/meetings.html, and what does templates/faculty/meetings.html call next?
- Data question: what data enters templates/faculty/meetings.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/faculty/meetings.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/faculty/meetings.html?
- Testing question: what is the smallest useful test that proves templates/faculty/meetings.html still works?

### file: templates/faculty/students.html

- Study target: understand what templates/faculty/students.html owns and what depends on it.
- Checkpoint 1: shows KPI cards.
- Checkpoint 2: renders Chart.js doughnut chart for grade distribution.
- Checkpoint 3: renders Chart.js bar chart for module completions.
- Checkpoint 4: lists each student with progress and submissions.
- Trace question: what calls templates/faculty/students.html, and what does templates/faculty/students.html call next?
- Data question: what data enters templates/faculty/students.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/faculty/students.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/faculty/students.html?
- Testing question: what is the smallest useful test that proves templates/faculty/students.html still works?

### file: templates/faculty/announcements.html

- Study target: understand what templates/faculty/announcements.html owns and what depends on it.
- Checkpoint 1: posts announcement title and content.
- Checkpoint 2: optionally links announcements to modules.
- Checkpoint 3: lists previous announcements.
- Checkpoint 4: triggers notification flow in faculty route.
- Trace question: what calls templates/faculty/announcements.html, and what does templates/faculty/announcements.html call next?
- Data question: what data enters templates/faculty/announcements.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/faculty/announcements.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/faculty/announcements.html?
- Testing question: what is the smallest useful test that proves templates/faculty/announcements.html still works?

### file: templates/faculty/assistant.html

- Study target: understand what templates/faculty/assistant.html owns and what depends on it.
- Checkpoint 1: renders chat history.
- Checkpoint 2: loads marked.js for Markdown.
- Checkpoint 3: supports txt and csv attachment upload.
- Checkpoint 4: posts FormData to faculty.assistant.
- Checkpoint 5: renders assistant response.
- Checkpoint 6: can create an assignment from AI output.
- Trace question: what calls templates/faculty/assistant.html, and what does templates/faculty/assistant.html call next?
- Data question: what data enters templates/faculty/assistant.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/faculty/assistant.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/faculty/assistant.html?
- Testing question: what is the smallest useful test that proves templates/faculty/assistant.html still works?

### file: templates/faculty/profile.html

- Study target: understand what templates/faculty/profile.html owns and what depends on it.
- Checkpoint 1: edits faculty name, email, phone, and specialization.
- Checkpoint 2: posts updates to faculty.profile.
- Checkpoint 3: uses shared form controls.
- Trace question: what calls templates/faculty/profile.html, and what does templates/faculty/profile.html call next?
- Data question: what data enters templates/faculty/profile.html, what data leaves it, and where is that data stored?
- Failure question: what would break first if templates/faculty/profile.html were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect templates/faculty/profile.html?
- Testing question: what is the smallest useful test that proves templates/faculty/profile.html still works?

### file: .DS_Store files

- Study target: understand what .DS_Store files owns and what depends on it.
- Checkpoint 1: not part of application behavior.
- Checkpoint 2: safe to ignore.
- Checkpoint 3: already covered by .gitignore.
- Checkpoint 4: should not be documented as source logic.
- Trace question: what calls .DS_Store files, and what does .DS_Store files call next?
- Data question: what data enters .DS_Store files, what data leaves it, and where is that data stored?
- Failure question: what would break first if .DS_Store files were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect .DS_Store files?
- Testing question: what is the smallest useful test that proves .DS_Store files still works?

### file: __pycache__ directories

- Study target: understand what __pycache__ directories owns and what depends on it.
- Checkpoint 1: created by Python imports.
- Checkpoint 2: not source code.
- Checkpoint 3: safe to delete.
- Checkpoint 4: ignored by git.
- Trace question: what calls __pycache__ directories, and what does __pycache__ directories call next?
- Data question: what data enters __pycache__ directories, what data leaves it, and where is that data stored?
- Failure question: what would break first if __pycache__ directories were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect __pycache__ directories?
- Testing question: what is the smallest useful test that proves __pycache__ directories still works?

### file: .venv/

- Study target: understand what .venv/ owns and what depends on it.
- Checkpoint 1: contains installed packages for local development.
- Checkpoint 2: large local dependency folder.
- Checkpoint 3: not part of source code.
- Checkpoint 4: ignored by git and not deployed.
- Trace question: what calls .venv/, and what does .venv/ call next?
- Data question: what data enters .venv/, what data leaves it, and where is that data stored?
- Failure question: what would break first if .venv/ were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect .venv/?
- Testing question: what is the smallest useful test that proves .venv/ still works?

### file: .git/

- Study target: understand what .git/ owns and what depends on it.
- Checkpoint 1: stores repository history.
- Checkpoint 2: not deployed to GCP.
- Checkpoint 3: do not edit manually for application behavior.
- Trace question: what calls .git/, and what does .git/ call next?
- Data question: what data enters .git/, what data leaves it, and where is that data stored?
- Failure question: what would break first if .git/ were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect .git/?
- Testing question: what is the smallest useful test that proves .git/ still works?

### model: Student

- Study target: understand what Student owns and what depends on it.
- Checkpoint 1: student_id integer primary key.
- Checkpoint 2: name string required.
- Checkpoint 3: email unique string required.
- Checkpoint 4: phone optional string.
- Checkpoint 5: password_hash required string.
- Checkpoint 6: created_at datetime default utcnow.
- Checkpoint 7: progress dynamic one-to-many to Progress.
- Checkpoint 8: submissions dynamic one-to-many to Submission.
- Checkpoint 9: inherits UserMixin.
- Checkpoint 10: get_id returns s:{student_id}.
- Checkpoint 11: represents a learner account.
- Checkpoint 12: used by student login and student dashboard routes.
- Trace question: what calls Student, and what does Student call next?
- Data question: what data enters Student, what data leaves it, and where is that data stored?
- Failure question: what would break first if Student were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Student?
- Testing question: what is the smallest useful test that proves Student still works?

### model: Faculty

- Study target: understand what Faculty owns and what depends on it.
- Checkpoint 1: faculty_id integer primary key.
- Checkpoint 2: name string required.
- Checkpoint 3: email unique string required.
- Checkpoint 4: phone optional string.
- Checkpoint 5: password_hash required string.
- Checkpoint 6: specialization optional string.
- Checkpoint 7: created_at datetime default utcnow.
- Checkpoint 8: modules dynamic one-to-many to Module.
- Checkpoint 9: assignments dynamic one-to-many to Assignment.
- Checkpoint 10: meetings dynamic one-to-many to Meeting.
- Checkpoint 11: announcements dynamic one-to-many to Announcement.
- Checkpoint 12: inherits UserMixin.
- Checkpoint 13: get_id returns f:{faculty_id}.
- Checkpoint 14: represents a teacher account.
- Checkpoint 15: used by faculty portal routes.
- Trace question: what calls Faculty, and what does Faculty call next?
- Data question: what data enters Faculty, what data leaves it, and where is that data stored?
- Failure question: what would break first if Faculty were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Faculty?
- Testing question: what is the smallest useful test that proves Faculty still works?

### model: Module

- Study target: understand what Module owns and what depends on it.
- Checkpoint 1: module_id integer primary key.
- Checkpoint 2: faculty_id foreign key to FACULTY with SET NULL.
- Checkpoint 3: title string required.
- Checkpoint 4: category string required.
- Checkpoint 5: difficulty string.
- Checkpoint 6: duration_minutes integer.
- Checkpoint 7: youtube_url string required.
- Checkpoint 8: transcript text optional.
- Checkpoint 9: created_at datetime default utcnow.
- Checkpoint 10: progress dynamic one-to-many to Progress.
- Checkpoint 11: assignments dynamic one-to-many to Assignment.
- Checkpoint 12: meetings dynamic one-to-many to Meeting.
- Checkpoint 13: faculty backref from Faculty.
- Checkpoint 14: core learning unit.
- Checkpoint 15: catalog groups modules by category.
- Checkpoint 16: module_view embeds YouTube URL.
- Checkpoint 17: AI services use module title and category for prompts.
- Trace question: what calls Module, and what does Module call next?
- Data question: what data enters Module, what data leaves it, and where is that data stored?
- Failure question: what would break first if Module were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Module?
- Testing question: what is the smallest useful test that proves Module still works?

### model: Progress

- Study target: understand what Progress owns and what depends on it.
- Checkpoint 1: progress_id integer primary key.
- Checkpoint 2: student_id foreign key to STUDENT with CASCADE.
- Checkpoint 3: module_id foreign key to MODULE with CASCADE.
- Checkpoint 4: status string default started.
- Checkpoint 5: started_on datetime default utcnow.
- Checkpoint 6: completed_on nullable datetime.
- Checkpoint 7: student backref.
- Checkpoint 8: module backref.
- Checkpoint 9: tracks per-student module progress.
- Checkpoint 10: status is currently started or completed.
- Checkpoint 11: catalog converts rows to a module_id to status dictionary.
- Checkpoint 12: completed_on is set when status becomes completed.
- Trace question: what calls Progress, and what does Progress call next?
- Data question: what data enters Progress, what data leaves it, and where is that data stored?
- Failure question: what would break first if Progress were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Progress?
- Testing question: what is the smallest useful test that proves Progress still works?

### model: Assignment

- Study target: understand what Assignment owns and what depends on it.
- Checkpoint 1: assignment_id integer primary key.
- Checkpoint 2: module_id foreign key to MODULE with CASCADE.
- Checkpoint 3: faculty_id foreign key to FACULTY with SET NULL.
- Checkpoint 4: title string.
- Checkpoint 5: description text.
- Checkpoint 6: due_date date.
- Checkpoint 7: created_at datetime default utcnow.
- Checkpoint 8: submissions dynamic one-to-many to Submission.
- Checkpoint 9: module backref.
- Checkpoint 10: faculty backref.
- Checkpoint 11: created by faculty.
- Checkpoint 12: visible to all students in current implementation.
- Checkpoint 13: notifications are sent after creation.
- Checkpoint 14: due_date stores only date even though form accepts datetime-local.
- Trace question: what calls Assignment, and what does Assignment call next?
- Data question: what data enters Assignment, what data leaves it, and where is that data stored?
- Failure question: what would break first if Assignment were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Assignment?
- Testing question: what is the smallest useful test that proves Assignment still works?

### model: Submission

- Study target: understand what Submission owns and what depends on it.
- Checkpoint 1: submission_id integer primary key.
- Checkpoint 2: assignment_id foreign key to ASSIGNMENT with CASCADE.
- Checkpoint 3: student_id foreign key to STUDENT with CASCADE.
- Checkpoint 4: file_url string.
- Checkpoint 5: submitted_at datetime default utcnow.
- Checkpoint 6: grade optional string.
- Checkpoint 7: feedback optional text.
- Checkpoint 8: assignment backref.
- Checkpoint 9: student backref.
- Checkpoint 10: created or updated when a student uploads work.
- Checkpoint 11: file path points into static/uploads/submissions.
- Checkpoint 12: faculty can grade and add feedback.
- Checkpoint 13: student view shows submitted file and grade status.
- Trace question: what calls Submission, and what does Submission call next?
- Data question: what data enters Submission, what data leaves it, and where is that data stored?
- Failure question: what would break first if Submission were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Submission?
- Testing question: what is the smallest useful test that proves Submission still works?

### model: Meeting

- Study target: understand what Meeting owns and what depends on it.
- Checkpoint 1: meeting_id integer primary key.
- Checkpoint 2: faculty_id foreign key to FACULTY with SET NULL.
- Checkpoint 3: module_id foreign key to MODULE with CASCADE.
- Checkpoint 4: topic string.
- Checkpoint 5: meeting_link string.
- Checkpoint 6: schedule datetime.
- Checkpoint 7: created_at datetime default utcnow.
- Checkpoint 8: faculty backref.
- Checkpoint 9: module backref.
- Checkpoint 10: represents a live class.
- Checkpoint 11: faculty can create and delete.
- Checkpoint 12: students see upcoming meetings.
- Checkpoint 13: notifications are created and external alerts are sent.
- Trace question: what calls Meeting, and what does Meeting call next?
- Data question: what data enters Meeting, what data leaves it, and where is that data stored?
- Failure question: what would break first if Meeting were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Meeting?
- Testing question: what is the smallest useful test that proves Meeting still works?

### model: Announcement

- Study target: understand what Announcement owns and what depends on it.
- Checkpoint 1: announcement_id integer primary key.
- Checkpoint 2: module_id foreign key to MODULE with CASCADE.
- Checkpoint 3: faculty_id foreign key to FACULTY with SET NULL.
- Checkpoint 4: title string.
- Checkpoint 5: message text.
- Checkpoint 6: created_at datetime default utcnow.
- Checkpoint 7: faculty backref.
- Checkpoint 8: module foreign key.
- Checkpoint 9: faculty posts announcements.
- Checkpoint 10: students see announcement feed.
- Checkpoint 11: student dashboard shows recent announcements.
- Checkpoint 12: in-app and external notifications are sent.
- Trace question: what calls Announcement, and what does Announcement call next?
- Data question: what data enters Announcement, what data leaves it, and where is that data stored?
- Failure question: what would break first if Announcement were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Announcement?
- Testing question: what is the smallest useful test that proves Announcement still works?

### model: SavedQuiz

- Study target: understand what SavedQuiz owns and what depends on it.
- Checkpoint 1: id integer primary key.
- Checkpoint 2: student_id foreign key to STUDENT with CASCADE.
- Checkpoint 3: module_id foreign key to MODULE with CASCADE nullable.
- Checkpoint 4: topic string required.
- Checkpoint 5: questions text required JSON.
- Checkpoint 6: created_at datetime default utcnow.
- Checkpoint 7: student foreign key.
- Checkpoint 8: module foreign key.
- Checkpoint 9: stores generated quiz JSON as text.
- Checkpoint 10: created by AI quiz endpoint.
- Checkpoint 11: loaded by tools page saved content tab.
- Checkpoint 12: not normalized into individual question rows for simplicity.
- Trace question: what calls SavedQuiz, and what does SavedQuiz call next?
- Data question: what data enters SavedQuiz, what data leaves it, and where is that data stored?
- Failure question: what would break first if SavedQuiz were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect SavedQuiz?
- Testing question: what is the smallest useful test that proves SavedQuiz still works?

### model: SavedFlashcard

- Study target: understand what SavedFlashcard owns and what depends on it.
- Checkpoint 1: id integer primary key.
- Checkpoint 2: student_id foreign key to STUDENT with CASCADE.
- Checkpoint 3: module_id foreign key to MODULE with CASCADE nullable.
- Checkpoint 4: topic string required.
- Checkpoint 5: cards text required JSON.
- Checkpoint 6: created_at datetime default utcnow.
- Checkpoint 7: student foreign key.
- Checkpoint 8: module foreign key.
- Checkpoint 9: stores generated flashcard JSON as text.
- Checkpoint 10: created by AI flashcards endpoint.
- Checkpoint 11: loaded by tools page saved content tab.
- Checkpoint 12: simple storage trades queryability for speed.
- Trace question: what calls SavedFlashcard, and what does SavedFlashcard call next?
- Data question: what data enters SavedFlashcard, what data leaves it, and where is that data stored?
- Failure question: what would break first if SavedFlashcard were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect SavedFlashcard?
- Testing question: what is the smallest useful test that proves SavedFlashcard still works?

### model: SavedMindmap

- Study target: understand what SavedMindmap owns and what depends on it.
- Checkpoint 1: id integer primary key.
- Checkpoint 2: student_id foreign key to STUDENT with CASCADE.
- Checkpoint 3: module_id foreign key to MODULE with CASCADE nullable.
- Checkpoint 4: topic string required.
- Checkpoint 5: tree_data text required JSON.
- Checkpoint 6: created_at datetime default utcnow.
- Checkpoint 7: student foreign key.
- Checkpoint 8: module foreign key.
- Checkpoint 9: stores generated tree JSON as text.
- Checkpoint 10: created by AI mindmap endpoint.
- Checkpoint 11: rendered on canvas when loaded.
- Checkpoint 12: tree is limited by prompt to two levels.
- Trace question: what calls SavedMindmap, and what does SavedMindmap call next?
- Data question: what data enters SavedMindmap, what data leaves it, and where is that data stored?
- Failure question: what would break first if SavedMindmap were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect SavedMindmap?
- Testing question: what is the smallest useful test that proves SavedMindmap still works?

### model: Notification

- Study target: understand what Notification owns and what depends on it.
- Checkpoint 1: id integer primary key.
- Checkpoint 2: user_id integer required.
- Checkpoint 3: user_role string default student.
- Checkpoint 4: title string required.
- Checkpoint 5: message text required.
- Checkpoint 6: link optional string.
- Checkpoint 7: is_read boolean default false.
- Checkpoint 8: created_at datetime default utcnow.
- Checkpoint 9: logical relationship to Student or Faculty through user_id and user_role.
- Checkpoint 10: not present in elearning_platform.sql but created by db.create_all.
- Checkpoint 11: used by context processor.
- Checkpoint 12: displayed in notification dropdown.
- Checkpoint 13: mark-as-read endpoint updates is_read.
- Trace question: what calls Notification, and what does Notification call next?
- Data question: what data enters Notification, what data leaves it, and where is that data stored?
- Failure question: what would break first if Notification were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Notification?
- Testing question: what is the smallest useful test that proves Notification still works?

### model: FacultyChatHistory

- Study target: understand what FacultyChatHistory owns and what depends on it.
- Checkpoint 1: id integer primary key.
- Checkpoint 2: faculty_id foreign key to FACULTY with CASCADE.
- Checkpoint 3: role string user or assistant.
- Checkpoint 4: content text required.
- Checkpoint 5: created_at datetime default utcnow.
- Checkpoint 6: faculty foreign key.
- Checkpoint 7: not present in elearning_platform.sql but created by db.create_all.
- Checkpoint 8: stores conversation history for assistant.
- Checkpoint 9: last 20 messages become Groq context.
- Checkpoint 10: full history renders on GET assistant page.
- Trace question: what calls FacultyChatHistory, and what does FacultyChatHistory call next?
- Data question: what data enters FacultyChatHistory, what data leaves it, and where is that data stored?
- Failure question: what would break first if FacultyChatHistory were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect FacultyChatHistory?
- Testing question: what is the smallest useful test that proves FacultyChatHistory still works?

### endpoint: GET /

- Study target: understand what GET / owns and what depends on it.
- Checkpoint 1: app.index.
- Checkpoint 2: public.
- Checkpoint 3: Landing page or role-based redirect..
- Checkpoint 4: No body..
- Checkpoint 5: HTML landing page, faculty dashboard redirect, or course catalog redirect..
- Checkpoint 6: Unhandled exceptions go through global handler..
- Trace question: what calls GET /, and what does GET / call next?
- Data question: what data enters GET /, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET / were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /?
- Testing question: what is the smallest useful test that proves GET / still works?

### endpoint: POST /api/notifications/<notif_id>/read

- Study target: understand what POST /api/notifications/<notif_id>/read owns and what depends on it.
- Checkpoint 1: app.mark_notification_read.
- Checkpoint 2: logged-in user.
- Checkpoint 3: Mark one in-app notification as read for the current student or faculty..
- Checkpoint 4: Path integer notif_id..
- Checkpoint 5: JSON {status: success} or 404 JSON..
- Checkpoint 6: Notification not found, unauthorized access prevented by user_id and user_role filter..
- Trace question: what calls POST /api/notifications/<notif_id>/read, and what does POST /api/notifications/<notif_id>/read call next?
- Data question: what data enters POST /api/notifications/<notif_id>/read, what data leaves it, and where is that data stored?
- Failure question: what would break first if POST /api/notifications/<notif_id>/read were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect POST /api/notifications/<notif_id>/read?
- Testing question: what is the smallest useful test that proves POST /api/notifications/<notif_id>/read still works?

### endpoint: GET/POST /auth/login

- Study target: understand what GET/POST /auth/login owns and what depends on it.
- Checkpoint 1: auth.login.
- Checkpoint 2: public.
- Checkpoint 3: Student login form and credential processing..
- Checkpoint 4: POST form email and password..
- Checkpoint 5: Student dashboard redirect on success or login HTML on failure..
- Checkpoint 6: Flash Invalid credentials..
- Trace question: what calls GET/POST /auth/login, and what does GET/POST /auth/login call next?
- Data question: what data enters GET/POST /auth/login, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET/POST /auth/login were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET/POST /auth/login?
- Testing question: what is the smallest useful test that proves GET/POST /auth/login still works?

### endpoint: GET/POST /auth/register

- Study target: understand what GET/POST /auth/register owns and what depends on it.
- Checkpoint 1: auth.register.
- Checkpoint 2: public.
- Checkpoint 3: Create a student account..
- Checkpoint 4: POST form name, email, phone, password..
- Checkpoint 5: Course catalog redirect after account creation..
- Checkpoint 6: Duplicate email flashes and redirects..
- Trace question: what calls GET/POST /auth/register, and what does GET/POST /auth/register call next?
- Data question: what data enters GET/POST /auth/register, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET/POST /auth/register were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET/POST /auth/register?
- Testing question: what is the smallest useful test that proves GET/POST /auth/register still works?

### endpoint: GET /auth/logout

- Study target: understand what GET /auth/logout owns and what depends on it.
- Checkpoint 1: auth.logout.
- Checkpoint 2: logged-in user.
- Checkpoint 3: End the current session..
- Checkpoint 4: No body..
- Checkpoint 5: Redirect to index..
- Checkpoint 6: Flask-Login redirects unauthenticated users..
- Trace question: what calls GET /auth/logout, and what does GET /auth/logout call next?
- Data question: what data enters GET /auth/logout, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /auth/logout were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /auth/logout?
- Testing question: what is the smallest useful test that proves GET /auth/logout still works?

### endpoint: GET/POST /faculty/login

- Study target: understand what GET/POST /faculty/login owns and what depends on it.
- Checkpoint 1: faculty_auth.login.
- Checkpoint 2: public.
- Checkpoint 3: Faculty login form and credential processing..
- Checkpoint 4: POST form email and password..
- Checkpoint 5: Faculty dashboard redirect on success or login HTML on failure..
- Checkpoint 6: Flash Invalid credentials..
- Trace question: what calls GET/POST /faculty/login, and what does GET/POST /faculty/login call next?
- Data question: what data enters GET/POST /faculty/login, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET/POST /faculty/login were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET/POST /faculty/login?
- Testing question: what is the smallest useful test that proves GET/POST /faculty/login still works?

### endpoint: GET/POST /faculty/register

- Study target: understand what GET/POST /faculty/register owns and what depends on it.
- Checkpoint 1: faculty_auth.register.
- Checkpoint 2: public.
- Checkpoint 3: Create a faculty account..
- Checkpoint 4: POST form name, email, phone, password, specialization..
- Checkpoint 5: Faculty dashboard redirect after account creation..
- Checkpoint 6: Duplicate email flashes and redirects..
- Trace question: what calls GET/POST /faculty/register, and what does GET/POST /faculty/register call next?
- Data question: what data enters GET/POST /faculty/register, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET/POST /faculty/register were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET/POST /faculty/register?
- Testing question: what is the smallest useful test that proves GET/POST /faculty/register still works?

### endpoint: GET /faculty/logout

- Study target: understand what GET /faculty/logout owns and what depends on it.
- Checkpoint 1: faculty_auth.logout.
- Checkpoint 2: logged-in user.
- Checkpoint 3: End the current faculty or student session..
- Checkpoint 4: No body..
- Checkpoint 5: Redirect to index..
- Checkpoint 6: Flask-Login redirects unauthenticated users..
- Trace question: what calls GET /faculty/logout, and what does GET /faculty/logout call next?
- Data question: what data enters GET /faculty/logout, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /faculty/logout were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /faculty/logout?
- Testing question: what is the smallest useful test that proves GET /faculty/logout still works?

### endpoint: GET /courses/catalog

- Study target: understand what GET /courses/catalog owns and what depends on it.
- Checkpoint 1: courses.catalog.
- Checkpoint 2: student login required.
- Checkpoint 3: Show all modules grouped by category with student progress..
- Checkpoint 4: No body..
- Checkpoint 5: courses/catalog.html..
- Checkpoint 6: Faculty users are redirected to faculty dashboard..
- Trace question: what calls GET /courses/catalog, and what does GET /courses/catalog call next?
- Data question: what data enters GET /courses/catalog, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /courses/catalog were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /courses/catalog?
- Testing question: what is the smallest useful test that proves GET /courses/catalog still works?

### endpoint: GET /courses/module/<module_id>

- Study target: understand what GET /courses/module/<module_id> owns and what depends on it.
- Checkpoint 1: courses.view_module.
- Checkpoint 2: student login required.
- Checkpoint 3: Show one video module with AI panels and tutor chat..
- Checkpoint 4: Path integer module_id..
- Checkpoint 5: courses/module_view.html..
- Checkpoint 6: 404 if module does not exist; faculty redirected..
- Trace question: what calls GET /courses/module/<module_id>, and what does GET /courses/module/<module_id> call next?
- Data question: what data enters GET /courses/module/<module_id>, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /courses/module/<module_id> were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /courses/module/<module_id>?
- Testing question: what is the smallest useful test that proves GET /courses/module/<module_id> still works?

### endpoint: POST /courses/update_progress

- Study target: understand what POST /courses/update_progress owns and what depends on it.
- Checkpoint 1: courses.update_progress.
- Checkpoint 2: student login required.
- Checkpoint 3: Create or update progress row for a module..
- Checkpoint 4: JSON module_id and status..
- Checkpoint 5: JSON success message..
- Checkpoint 6: 403 for non-student users; malformed JSON can raise exception..
- Trace question: what calls POST /courses/update_progress, and what does POST /courses/update_progress call next?
- Data question: what data enters POST /courses/update_progress, what data leaves it, and where is that data stored?
- Failure question: what would break first if POST /courses/update_progress were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect POST /courses/update_progress?
- Testing question: what is the smallest useful test that proves POST /courses/update_progress still works?

### endpoint: GET /dashboard/

- Study target: understand what GET /dashboard/ owns and what depends on it.
- Checkpoint 1: dashboard.student_dashboard.
- Checkpoint 2: student login required.
- Checkpoint 3: Student homepage with progress metrics and recent announcements..
- Checkpoint 4: No body..
- Checkpoint 5: dashboard/student_dashboard.html..
- Checkpoint 6: Faculty redirected to faculty dashboard..
- Trace question: what calls GET /dashboard/, and what does GET /dashboard/ call next?
- Data question: what data enters GET /dashboard/, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /dashboard/ were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /dashboard/?
- Testing question: what is the smallest useful test that proves GET /dashboard/ still works?

### endpoint: GET /dashboard/plan

- Study target: understand what GET /dashboard/plan owns and what depends on it.
- Checkpoint 1: dashboard.plan.
- Checkpoint 2: student login required.
- Checkpoint 3: Simple recommended learning path..
- Checkpoint 4: No body..
- Checkpoint 5: dashboard/course_plan.html..
- Checkpoint 6: Faculty redirected..
- Trace question: what calls GET /dashboard/plan, and what does GET /dashboard/plan call next?
- Data question: what data enters GET /dashboard/plan, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /dashboard/plan were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /dashboard/plan?
- Testing question: what is the smallest useful test that proves GET /dashboard/plan still works?

### endpoint: GET /dashboard/schedule

- Study target: understand what GET /dashboard/schedule owns and what depends on it.
- Checkpoint 1: dashboard.schedule.
- Checkpoint 2: student login required.
- Checkpoint 3: Progress heatmap, calendar, AI study schedule, and upcoming meetings..
- Checkpoint 4: No body..
- Checkpoint 5: dashboard/schedule.html..
- Checkpoint 6: Faculty redirected..
- Trace question: what calls GET /dashboard/schedule, and what does GET /dashboard/schedule call next?
- Data question: what data enters GET /dashboard/schedule, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /dashboard/schedule were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /dashboard/schedule?
- Testing question: what is the smallest useful test that proves GET /dashboard/schedule still works?

### endpoint: GET /dashboard/tools

- Study target: understand what GET /dashboard/tools owns and what depends on it.
- Checkpoint 1: dashboard.tools.
- Checkpoint 2: student login required.
- Checkpoint 3: AI quiz, flashcard, mindmap, and saved content UI..
- Checkpoint 4: No body..
- Checkpoint 5: dashboard/tools.html with modules and saved AI rows..
- Checkpoint 6: Faculty redirected..
- Trace question: what calls GET /dashboard/tools, and what does GET /dashboard/tools call next?
- Data question: what data enters GET /dashboard/tools, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /dashboard/tools were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /dashboard/tools?
- Testing question: what is the smallest useful test that proves GET /dashboard/tools still works?

### endpoint: GET /dashboard/assignments

- Study target: understand what GET /dashboard/assignments owns and what depends on it.
- Checkpoint 1: dashboard.assignments.
- Checkpoint 2: student login required.
- Checkpoint 3: List assignments and student submissions..
- Checkpoint 4: No body..
- Checkpoint 5: dashboard/assignments.html..
- Checkpoint 6: Faculty redirected..
- Trace question: what calls GET /dashboard/assignments, and what does GET /dashboard/assignments call next?
- Data question: what data enters GET /dashboard/assignments, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /dashboard/assignments were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /dashboard/assignments?
- Testing question: what is the smallest useful test that proves GET /dashboard/assignments still works?

### endpoint: GET /dashboard/announcements

- Study target: understand what GET /dashboard/announcements owns and what depends on it.
- Checkpoint 1: dashboard.announcements.
- Checkpoint 2: student login required.
- Checkpoint 3: Show all announcements newest first..
- Checkpoint 4: No body..
- Checkpoint 5: dashboard/announcements.html..
- Checkpoint 6: Faculty redirected..
- Trace question: what calls GET /dashboard/announcements, and what does GET /dashboard/announcements call next?
- Data question: what data enters GET /dashboard/announcements, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /dashboard/announcements were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /dashboard/announcements?
- Testing question: what is the smallest useful test that proves GET /dashboard/announcements still works?

### endpoint: GET/POST /dashboard/profile

- Study target: understand what GET/POST /dashboard/profile owns and what depends on it.
- Checkpoint 1: dashboard.profile.
- Checkpoint 2: student login required.
- Checkpoint 3: View or update student profile..
- Checkpoint 4: POST form name, email, phone..
- Checkpoint 5: Profile page or redirect after save..
- Checkpoint 6: Faculty redirected..
- Trace question: what calls GET/POST /dashboard/profile, and what does GET/POST /dashboard/profile call next?
- Data question: what data enters GET/POST /dashboard/profile, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET/POST /dashboard/profile were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET/POST /dashboard/profile?
- Testing question: what is the smallest useful test that proves GET/POST /dashboard/profile still works?

### endpoint: POST /dashboard/submit_assignment

- Study target: understand what POST /dashboard/submit_assignment owns and what depends on it.
- Checkpoint 1: dashboard.submit_assignment.
- Checkpoint 2: student login required.
- Checkpoint 3: Upload or replace assignment submission file..
- Checkpoint 4: Multipart form assignment_id and file..
- Checkpoint 5: Redirect to assignments with flash..
- Checkpoint 6: No file selected flash; filesystem issues handled by global exception handler..
- Trace question: what calls POST /dashboard/submit_assignment, and what does POST /dashboard/submit_assignment call next?
- Data question: what data enters POST /dashboard/submit_assignment, what data leaves it, and where is that data stored?
- Failure question: what would break first if POST /dashboard/submit_assignment were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect POST /dashboard/submit_assignment?
- Testing question: what is the smallest useful test that proves POST /dashboard/submit_assignment still works?

### endpoint: POST /api/ai/summarize

- Study target: understand what POST /api/ai/summarize owns and what depends on it.
- Checkpoint 1: ai_services.summarize_video.
- Checkpoint 2: currently no explicit login_required.
- Checkpoint 3: Generate short video summary for a module..
- Checkpoint 4: JSON module_id..
- Checkpoint 5: JSON summary HTML..
- Checkpoint 6: 404 module missing; 500 generation failure..
- Trace question: what calls POST /api/ai/summarize, and what does POST /api/ai/summarize call next?
- Data question: what data enters POST /api/ai/summarize, what data leaves it, and where is that data stored?
- Failure question: what would break first if POST /api/ai/summarize were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect POST /api/ai/summarize?
- Testing question: what is the smallest useful test that proves POST /api/ai/summarize still works?

### endpoint: POST /api/ai/chatbot

- Study target: understand what POST /api/ai/chatbot owns and what depends on it.
- Checkpoint 1: ai_services.chatbot.
- Checkpoint 2: currently no explicit login_required.
- Checkpoint 3: Answer a student course question..
- Checkpoint 4: JSON query and course_title..
- Checkpoint 5: JSON answer HTML..
- Checkpoint 6: 400 missing query; 500 API failure with friendly error..
- Trace question: what calls POST /api/ai/chatbot, and what does POST /api/ai/chatbot call next?
- Data question: what data enters POST /api/ai/chatbot, what data leaves it, and where is that data stored?
- Failure question: what would break first if POST /api/ai/chatbot were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect POST /api/ai/chatbot?
- Testing question: what is the smallest useful test that proves POST /api/ai/chatbot still works?

### endpoint: POST /api/ai/notes

- Study target: understand what POST /api/ai/notes owns and what depends on it.
- Checkpoint 1: ai_services.generate_notes.
- Checkpoint 2: currently no explicit login_required.
- Checkpoint 3: Generate structured study notes for a module..
- Checkpoint 4: JSON module_id..
- Checkpoint 5: JSON notes HTML..
- Checkpoint 6: 404 module missing; 500 API failure..
- Trace question: what calls POST /api/ai/notes, and what does POST /api/ai/notes call next?
- Data question: what data enters POST /api/ai/notes, what data leaves it, and where is that data stored?
- Failure question: what would break first if POST /api/ai/notes were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect POST /api/ai/notes?
- Testing question: what is the smallest useful test that proves POST /api/ai/notes still works?

### endpoint: GET /api/ai/schedule

- Study target: understand what GET /api/ai/schedule owns and what depends on it.
- Checkpoint 1: ai_services.generate_schedule.
- Checkpoint 2: uses current_user but has no explicit login_required.
- Checkpoint 3: Generate a 3-day study schedule from incomplete modules..
- Checkpoint 4: No body..
- Checkpoint 5: JSON schedule_html..
- Checkpoint 6: 500 when no student context or AI failure..
- Trace question: what calls GET /api/ai/schedule, and what does GET /api/ai/schedule call next?
- Data question: what data enters GET /api/ai/schedule, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /api/ai/schedule were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /api/ai/schedule?
- Testing question: what is the smallest useful test that proves GET /api/ai/schedule still works?

### endpoint: POST /api/ai/quiz

- Study target: understand what POST /api/ai/quiz owns and what depends on it.
- Checkpoint 1: ai_services.generate_quiz.
- Checkpoint 2: currently no explicit login_required, saves only if authenticated student.
- Checkpoint 3: Generate exactly five MCQs and save them for students..
- Checkpoint 4: JSON topic and optional module_id..
- Checkpoint 5: JSON questions array..
- Checkpoint 6: 400 no topic or module; 500 parse/API failure..
- Trace question: what calls POST /api/ai/quiz, and what does POST /api/ai/quiz call next?
- Data question: what data enters POST /api/ai/quiz, what data leaves it, and where is that data stored?
- Failure question: what would break first if POST /api/ai/quiz were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect POST /api/ai/quiz?
- Testing question: what is the smallest useful test that proves POST /api/ai/quiz still works?

### endpoint: POST /api/ai/flashcards

- Study target: understand what POST /api/ai/flashcards owns and what depends on it.
- Checkpoint 1: ai_services.generate_flashcards.
- Checkpoint 2: currently no explicit login_required, saves only if authenticated student.
- Checkpoint 3: Generate eight flashcards and save them for students..
- Checkpoint 4: JSON topic and optional module_id..
- Checkpoint 5: JSON cards array..
- Checkpoint 6: 400 no topic or module; 500 parse/API failure..
- Trace question: what calls POST /api/ai/flashcards, and what does POST /api/ai/flashcards call next?
- Data question: what data enters POST /api/ai/flashcards, what data leaves it, and where is that data stored?
- Failure question: what would break first if POST /api/ai/flashcards were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect POST /api/ai/flashcards?
- Testing question: what is the smallest useful test that proves POST /api/ai/flashcards still works?

### endpoint: POST /api/ai/mindmap

- Study target: understand what POST /api/ai/mindmap owns and what depends on it.
- Checkpoint 1: ai_services.generate_mindmap.
- Checkpoint 2: currently no explicit login_required, saves only if authenticated student.
- Checkpoint 3: Generate a two-level mind map tree and save it for students..
- Checkpoint 4: JSON topic and optional module_id..
- Checkpoint 5: JSON tree object..
- Checkpoint 6: 400 no topic or module; 500 parse/API failure..
- Trace question: what calls POST /api/ai/mindmap, and what does POST /api/ai/mindmap call next?
- Data question: what data enters POST /api/ai/mindmap, what data leaves it, and where is that data stored?
- Failure question: what would break first if POST /api/ai/mindmap were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect POST /api/ai/mindmap?
- Testing question: what is the smallest useful test that proves POST /api/ai/mindmap still works?

### endpoint: GET /faculty/dashboard

- Study target: understand what GET /faculty/dashboard owns and what depends on it.
- Checkpoint 1: faculty.dashboard.
- Checkpoint 2: faculty_required.
- Checkpoint 3: Faculty homepage with owned modules, students, pending submissions, meetings, announcements..
- Checkpoint 4: No body..
- Checkpoint 5: faculty/dashboard.html..
- Checkpoint 6: Non-faculty redirected..
- Trace question: what calls GET /faculty/dashboard, and what does GET /faculty/dashboard call next?
- Data question: what data enters GET /faculty/dashboard, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /faculty/dashboard were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /faculty/dashboard?
- Testing question: what is the smallest useful test that proves GET /faculty/dashboard still works?

### endpoint: GET /faculty/courses

- Study target: understand what GET /faculty/courses owns and what depends on it.
- Checkpoint 1: faculty.courses.
- Checkpoint 2: faculty_required.
- Checkpoint 3: List current faculty modules..
- Checkpoint 4: No body..
- Checkpoint 5: faculty/courses.html..
- Checkpoint 6: Non-faculty redirected..
- Trace question: what calls GET /faculty/courses, and what does GET /faculty/courses call next?
- Data question: what data enters GET /faculty/courses, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /faculty/courses were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /faculty/courses?
- Testing question: what is the smallest useful test that proves GET /faculty/courses still works?

### endpoint: GET/POST /faculty/courses/create

- Study target: understand what GET/POST /faculty/courses/create owns and what depends on it.
- Checkpoint 1: faculty.create_course.
- Checkpoint 2: faculty_required.
- Checkpoint 3: Create a module..
- Checkpoint 4: POST form title, category, difficulty, duration, youtube_url..
- Checkpoint 5: Redirect to course list after save..
- Checkpoint 6: Invalid duration can raise exception..
- Trace question: what calls GET/POST /faculty/courses/create, and what does GET/POST /faculty/courses/create call next?
- Data question: what data enters GET/POST /faculty/courses/create, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET/POST /faculty/courses/create were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET/POST /faculty/courses/create?
- Testing question: what is the smallest useful test that proves GET/POST /faculty/courses/create still works?

### endpoint: GET/POST /faculty/courses/<module_id>/edit

- Study target: understand what GET/POST /faculty/courses/<module_id>/edit owns and what depends on it.
- Checkpoint 1: faculty.edit_course.
- Checkpoint 2: faculty_required.
- Checkpoint 3: Edit own module..
- Checkpoint 4: Path module_id and POST form fields..
- Checkpoint 5: Edit form or course list redirect..
- Checkpoint 6: 404 missing module; access denied if not owner..
- Trace question: what calls GET/POST /faculty/courses/<module_id>/edit, and what does GET/POST /faculty/courses/<module_id>/edit call next?
- Data question: what data enters GET/POST /faculty/courses/<module_id>/edit, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET/POST /faculty/courses/<module_id>/edit were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET/POST /faculty/courses/<module_id>/edit?
- Testing question: what is the smallest useful test that proves GET/POST /faculty/courses/<module_id>/edit still works?

### endpoint: POST /faculty/courses/<module_id>/delete

- Study target: understand what POST /faculty/courses/<module_id>/delete owns and what depends on it.
- Checkpoint 1: faculty.delete_course.
- Checkpoint 2: faculty_required.
- Checkpoint 3: Delete own module..
- Checkpoint 4: Path module_id..
- Checkpoint 5: Redirect to courses..
- Checkpoint 6: 404 missing module; access denied if not owner..
- Trace question: what calls POST /faculty/courses/<module_id>/delete, and what does POST /faculty/courses/<module_id>/delete call next?
- Data question: what data enters POST /faculty/courses/<module_id>/delete, what data leaves it, and where is that data stored?
- Failure question: what would break first if POST /faculty/courses/<module_id>/delete were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect POST /faculty/courses/<module_id>/delete?
- Testing question: what is the smallest useful test that proves POST /faculty/courses/<module_id>/delete still works?

### endpoint: GET /faculty/assignments

- Study target: understand what GET /faculty/assignments owns and what depends on it.
- Checkpoint 1: faculty.assignments.
- Checkpoint 2: faculty_required.
- Checkpoint 3: List assignments owned by faculty..
- Checkpoint 4: No body..
- Checkpoint 5: faculty/assignments.html..
- Checkpoint 6: Non-faculty redirected..
- Trace question: what calls GET /faculty/assignments, and what does GET /faculty/assignments call next?
- Data question: what data enters GET /faculty/assignments, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /faculty/assignments were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /faculty/assignments?
- Testing question: what is the smallest useful test that proves GET /faculty/assignments still works?

### endpoint: GET/POST /faculty/assignments/create

- Study target: understand what GET/POST /faculty/assignments/create owns and what depends on it.
- Checkpoint 1: faculty.create_assignment.
- Checkpoint 2: faculty_required.
- Checkpoint 3: Create assignment and notify students..
- Checkpoint 4: POST form title, description, deadline, module_id..
- Checkpoint 5: Redirect to assignment list..
- Checkpoint 6: Invalid deadline or module_id can raise exception..
- Trace question: what calls GET/POST /faculty/assignments/create, and what does GET/POST /faculty/assignments/create call next?
- Data question: what data enters GET/POST /faculty/assignments/create, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET/POST /faculty/assignments/create were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET/POST /faculty/assignments/create?
- Testing question: what is the smallest useful test that proves GET/POST /faculty/assignments/create still works?

### endpoint: GET /faculty/assignments/<assignment_id>/submissions

- Study target: understand what GET /faculty/assignments/<assignment_id>/submissions owns and what depends on it.
- Checkpoint 1: faculty.view_submissions.
- Checkpoint 2: faculty_required.
- Checkpoint 3: View submissions for one assignment..
- Checkpoint 4: Path assignment_id..
- Checkpoint 5: faculty/submissions.html..
- Checkpoint 6: 404 missing assignment; access denied if not owner..
- Trace question: what calls GET /faculty/assignments/<assignment_id>/submissions, and what does GET /faculty/assignments/<assignment_id>/submissions call next?
- Data question: what data enters GET /faculty/assignments/<assignment_id>/submissions, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /faculty/assignments/<assignment_id>/submissions were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /faculty/assignments/<assignment_id>/submissions?
- Testing question: what is the smallest useful test that proves GET /faculty/assignments/<assignment_id>/submissions still works?

### endpoint: POST /faculty/assignments/<assignment_id>/grade

- Study target: understand what POST /faculty/assignments/<assignment_id>/grade owns and what depends on it.
- Checkpoint 1: faculty.grade_submission.
- Checkpoint 2: faculty_required.
- Checkpoint 3: Grade a submission and add feedback..
- Checkpoint 4: POST form submission_id, marks, feedback..
- Checkpoint 5: Redirect to submissions..
- Checkpoint 6: 404 missing submission; access denied if assignment not owned..
- Trace question: what calls POST /faculty/assignments/<assignment_id>/grade, and what does POST /faculty/assignments/<assignment_id>/grade call next?
- Data question: what data enters POST /faculty/assignments/<assignment_id>/grade, what data leaves it, and where is that data stored?
- Failure question: what would break first if POST /faculty/assignments/<assignment_id>/grade were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect POST /faculty/assignments/<assignment_id>/grade?
- Testing question: what is the smallest useful test that proves POST /faculty/assignments/<assignment_id>/grade still works?

### endpoint: GET /faculty/meetings

- Study target: understand what GET /faculty/meetings owns and what depends on it.
- Checkpoint 1: faculty.meetings.
- Checkpoint 2: faculty_required.
- Checkpoint 3: List and create-meeting UI for live classes..
- Checkpoint 4: No body..
- Checkpoint 5: faculty/meetings.html..
- Checkpoint 6: Non-faculty redirected..
- Trace question: what calls GET /faculty/meetings, and what does GET /faculty/meetings call next?
- Data question: what data enters GET /faculty/meetings, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /faculty/meetings were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /faculty/meetings?
- Testing question: what is the smallest useful test that proves GET /faculty/meetings still works?

### endpoint: POST /faculty/meetings/create

- Study target: understand what POST /faculty/meetings/create owns and what depends on it.
- Checkpoint 1: faculty.create_meeting.
- Checkpoint 2: faculty_required.
- Checkpoint 3: Create live class, in-app notifications, and external notifications..
- Checkpoint 4: POST form title, meet_link, scheduled_at, optional module_id..
- Checkpoint 5: Redirect to meetings..
- Checkpoint 6: Invalid datetime can raise exception..
- Trace question: what calls POST /faculty/meetings/create, and what does POST /faculty/meetings/create call next?
- Data question: what data enters POST /faculty/meetings/create, what data leaves it, and where is that data stored?
- Failure question: what would break first if POST /faculty/meetings/create were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect POST /faculty/meetings/create?
- Testing question: what is the smallest useful test that proves POST /faculty/meetings/create still works?

### endpoint: POST /faculty/meetings/<meeting_id>/delete

- Study target: understand what POST /faculty/meetings/<meeting_id>/delete owns and what depends on it.
- Checkpoint 1: faculty.delete_meeting.
- Checkpoint 2: faculty_required.
- Checkpoint 3: Delete own meeting..
- Checkpoint 4: Path meeting_id..
- Checkpoint 5: Redirect to meetings..
- Checkpoint 6: 404 missing meeting; access denied if not owner..
- Trace question: what calls POST /faculty/meetings/<meeting_id>/delete, and what does POST /faculty/meetings/<meeting_id>/delete call next?
- Data question: what data enters POST /faculty/meetings/<meeting_id>/delete, what data leaves it, and where is that data stored?
- Failure question: what would break first if POST /faculty/meetings/<meeting_id>/delete were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect POST /faculty/meetings/<meeting_id>/delete?
- Testing question: what is the smallest useful test that proves POST /faculty/meetings/<meeting_id>/delete still works?

### endpoint: GET /faculty/students

- Study target: understand what GET /faculty/students owns and what depends on it.
- Checkpoint 1: faculty.students.
- Checkpoint 2: faculty_required.
- Checkpoint 3: Show student analytics and roster..
- Checkpoint 4: No body..
- Checkpoint 5: faculty/students.html..
- Checkpoint 6: Grade parsing has edge cases if grade text is unexpected..
- Trace question: what calls GET /faculty/students, and what does GET /faculty/students call next?
- Data question: what data enters GET /faculty/students, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET /faculty/students were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET /faculty/students?
- Testing question: what is the smallest useful test that proves GET /faculty/students still works?

### endpoint: GET/POST /faculty/announcements

- Study target: understand what GET/POST /faculty/announcements owns and what depends on it.
- Checkpoint 1: faculty.announcements.
- Checkpoint 2: faculty_required.
- Checkpoint 3: Post announcements and notify students..
- Checkpoint 4: POST form title, content, optional module_id..
- Checkpoint 5: Announcement list or redirect after posting..
- Checkpoint 6: Invalid module_id can raise exception..
- Trace question: what calls GET/POST /faculty/announcements, and what does GET/POST /faculty/announcements call next?
- Data question: what data enters GET/POST /faculty/announcements, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET/POST /faculty/announcements were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET/POST /faculty/announcements?
- Testing question: what is the smallest useful test that proves GET/POST /faculty/announcements still works?

### endpoint: GET/POST /faculty/profile

- Study target: understand what GET/POST /faculty/profile owns and what depends on it.
- Checkpoint 1: faculty.profile.
- Checkpoint 2: faculty_required.
- Checkpoint 3: View or update faculty profile..
- Checkpoint 4: POST form name, email, phone, specialization..
- Checkpoint 5: Profile page or redirect after save..
- Checkpoint 6: Duplicate email constraints can raise DB exception..
- Trace question: what calls GET/POST /faculty/profile, and what does GET/POST /faculty/profile call next?
- Data question: what data enters GET/POST /faculty/profile, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET/POST /faculty/profile were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET/POST /faculty/profile?
- Testing question: what is the smallest useful test that proves GET/POST /faculty/profile still works?

### endpoint: GET/POST /faculty/assistant

- Study target: understand what GET/POST /faculty/assistant owns and what depends on it.
- Checkpoint 1: faculty.assistant.
- Checkpoint 2: faculty_required.
- Checkpoint 3: Faculty AI assistant chat with optional text attachment and persistent history..
- Checkpoint 4: GET no body; POST multipart message and optional .txt or .csv attachment..
- Checkpoint 5: HTML chat page or JSON assistant response..
- Checkpoint 6: 400 empty message or unreadable file; 500 AI failure..
- Trace question: what calls GET/POST /faculty/assistant, and what does GET/POST /faculty/assistant call next?
- Data question: what data enters GET/POST /faculty/assistant, what data leaves it, and where is that data stored?
- Failure question: what would break first if GET/POST /faculty/assistant were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GET/POST /faculty/assistant?
- Testing question: what is the smallest useful test that proves GET/POST /faculty/assistant still works?

### workflow: Student registration to dashboard

- Study target: understand what Student registration to dashboard owns and what depends on it.
- Checkpoint 1: Student opens /auth/register..
- Checkpoint 2: Browser posts name, email, phone, and password..
- Checkpoint 3: routes/auth.py checks duplicate Student.email..
- Checkpoint 4: Werkzeug hashes password with pbkdf2:sha256..
- Checkpoint 5: SQLAlchemy inserts Student row..
- Checkpoint 6: Flask-Login stores s:{id} in the session..
- Checkpoint 7: Student is redirected to /courses/catalog..
- Checkpoint 8: base.html renders student sidebar using current_user..
- Trace question: what calls Student registration to dashboard, and what does Student registration to dashboard call next?
- Data question: what data enters Student registration to dashboard, what data leaves it, and where is that data stored?
- Failure question: what would break first if Student registration to dashboard were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Student registration to dashboard?
- Testing question: what is the smallest useful test that proves Student registration to dashboard still works?

### workflow: Student opens a module and asks AI

- Study target: understand what Student opens a module and asks AI owns and what depends on it.
- Checkpoint 1: Student opens /courses/module/<id>..
- Checkpoint 2: courses.view_module loads Module by primary key..
- Checkpoint 3: get_youtube_id extracts the YouTube video ID..
- Checkpoint 4: module_view embeds YouTube in an iframe..
- Checkpoint 5: Student clicks Generate Summary..
- Checkpoint 6: Browser posts JSON {module_id} to /api/ai/summarize..
- Checkpoint 7: ai_services fetches transcript when possible..
- Checkpoint 8: Prompt is sent to Groq model llama-3.3-70b-versatile..
- Checkpoint 9: JSON summary returns to browser..
- Checkpoint 10: module_view inserts the summary HTML into the panel..
- Trace question: what calls Student opens a module and asks AI, and what does Student opens a module and asks AI call next?
- Data question: what data enters Student opens a module and asks AI, what data leaves it, and where is that data stored?
- Failure question: what would break first if Student opens a module and asks AI were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Student opens a module and asks AI?
- Testing question: what is the smallest useful test that proves Student opens a module and asks AI still works?

### workflow: Student completes a module

- Study target: understand what Student completes a module owns and what depends on it.
- Checkpoint 1: Student clicks Mark Completed..
- Checkpoint 2: Browser fetches /courses/update_progress with module_id and status completed..
- Checkpoint 3: routes/courses.py checks the current user is a student..
- Checkpoint 4: It finds an existing Progress row or creates one..
- Checkpoint 5: It sets status and completed_on..
- Checkpoint 6: db.session.commit persists the row..
- Checkpoint 7: The page shows a toast and reloads..
- Checkpoint 8: Course catalog later reads Progress rows and displays 100 percent..
- Trace question: what calls Student completes a module, and what does Student completes a module call next?
- Data question: what data enters Student completes a module, what data leaves it, and where is that data stored?
- Failure question: what would break first if Student completes a module were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Student completes a module?
- Testing question: what is the smallest useful test that proves Student completes a module still works?

### workflow: Faculty creates an assignment

- Study target: understand what Faculty creates an assignment owns and what depends on it.
- Checkpoint 1: Faculty opens /faculty/assignments/create..
- Checkpoint 2: faculty_required confirms current_user is Faculty..
- Checkpoint 3: Form posts title, description, deadline, and module_id..
- Checkpoint 4: routes/faculty.py creates an Assignment row..
- Checkpoint 5: The route commits the assignment..
- Checkpoint 6: All students are loaded..
- Checkpoint 7: NotificationService.notify_new_assignment sends email when configured..
- Checkpoint 8: NotificationService sends WhatsApp when Periskope is configured..
- Checkpoint 9: Faculty returns to assignment list..
- Trace question: what calls Faculty creates an assignment, and what does Faculty creates an assignment call next?
- Data question: what data enters Faculty creates an assignment, what data leaves it, and where is that data stored?
- Failure question: what would break first if Faculty creates an assignment were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Faculty creates an assignment?
- Testing question: what is the smallest useful test that proves Faculty creates an assignment still works?

### workflow: Student submits assignment

- Study target: understand what Student submits assignment owns and what depends on it.
- Checkpoint 1: Student opens /dashboard/assignments..
- Checkpoint 2: Template lists assignments and existing submissions..
- Checkpoint 3: Student selects a file and submits multipart form..
- Checkpoint 4: dashboard.submit_assignment secures the filename..
- Checkpoint 5: File is saved under static/uploads/submissions..
- Checkpoint 6: Submission row is created or updated..
- Checkpoint 7: Student is redirected with a success flash..
- Checkpoint 8: Faculty can later grade from the submissions page..
- Trace question: what calls Student submits assignment, and what does Student submits assignment call next?
- Data question: what data enters Student submits assignment, what data leaves it, and where is that data stored?
- Failure question: what would break first if Student submits assignment were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Student submits assignment?
- Testing question: what is the smallest useful test that proves Student submits assignment still works?

### workflow: Faculty posts announcement

- Study target: understand what Faculty posts announcement owns and what depends on it.
- Checkpoint 1: Faculty opens /faculty/announcements..
- Checkpoint 2: Form posts title, content, and optional module_id..
- Checkpoint 3: Announcement row is inserted..
- Checkpoint 4: For each student, an in-app Notification row is inserted..
- Checkpoint 5: NotificationService.notify_new_announcement sends external alerts when configured..
- Checkpoint 6: Student base.html receives unread notifications through context processor..
- Checkpoint 7: Student clicks notification and mark-as-read API updates it..
- Trace question: what calls Faculty posts announcement, and what does Faculty posts announcement call next?
- Data question: what data enters Faculty posts announcement, what data leaves it, and where is that data stored?
- Failure question: what would break first if Faculty posts announcement were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Faculty posts announcement?
- Testing question: what is the smallest useful test that proves Faculty posts announcement still works?

### workflow: Faculty AI assistant

- Study target: understand what Faculty AI assistant owns and what depends on it.
- Checkpoint 1: Faculty opens /faculty/assistant..
- Checkpoint 2: GET loads all FacultyChatHistory rows..
- Checkpoint 3: POST sends message and optional .txt or .csv attachment..
- Checkpoint 4: Route stores the user message..
- Checkpoint 5: Last 20 messages are converted to Groq chat messages..
- Checkpoint 6: Groq returns assistant text..
- Checkpoint 7: Assistant text is stored as FacultyChatHistory..
- Checkpoint 8: Browser renders Markdown with marked.js..
- Checkpoint 9: Create Assignment button builds query params for assignment_form..
- Trace question: what calls Faculty AI assistant, and what does Faculty AI assistant call next?
- Data question: what data enters Faculty AI assistant, what data leaves it, and where is that data stored?
- Failure question: what would break first if Faculty AI assistant were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect Faculty AI assistant?
- Testing question: what is the smallest useful test that proves Faculty AI assistant still works?

### workflow: GCP deployment

- Study target: understand what GCP deployment owns and what depends on it.
- Checkpoint 1: Developer pushes or triggers Cloud Build..
- Checkpoint 2: cloudbuild.yaml runs gcloud app deploy app.yaml..
- Checkpoint 3: App Engine starts Python 3.11 runtime..
- Checkpoint 4: Gunicorn runs app:app on the provided PORT..
- Checkpoint 5: app.yaml binds Cloud SQL instance..
- Checkpoint 6: DATABASE_URL uses Unix socket path under /cloudsql..
- Checkpoint 7: First real request triggers db.create_all..
- Checkpoint 8: App serves dynamic Flask pages and static assets..
- Trace question: what calls GCP deployment, and what does GCP deployment call next?
- Data question: what data enters GCP deployment, what data leaves it, and where is that data stored?
- Failure question: what would break first if GCP deployment were missing or misconfigured?
- Security question: could user input, secrets, file paths, or external API results affect GCP deployment?
- Testing question: what is the smallest useful test that proves GCP deployment still works?


---

## Appendix B. Beginner Revision Notes

- The following revision notes are intentionally short and repetitive in a useful way.
- Use them as a final checklist before explaining the project to someone else.


### Revision pass 1

- Revision 1.1: Flask routes connect URLs to Python functions.
- Revision 1.2: Blueprints group related routes.
- Revision 1.3: Templates turn Python data into HTML.
- Revision 1.4: Static CSS controls the look of pages.
- Revision 1.5: Static JavaScript controls browser interactions.
- Revision 1.6: SQLAlchemy models represent database tables.
- Revision 1.7: db.session.commit saves pending database changes.
- Revision 1.8: Flask-Login provides current_user.
- Revision 1.9: Student and faculty sessions use s: and f: prefixes.
- Revision 1.10: The course catalog reads Module and Progress rows.
- Revision 1.11: The module page embeds YouTube and calls AI APIs.
- Revision 1.12: The dashboard reads counts and recent announcements.
- Revision 1.13: The tools page generates and saves AI content.
- Revision 1.14: The faculty portal creates modules, assignments, meetings, announcements, and analytics.
- Revision 1.15: The notification service wraps email, SMS, and WhatsApp.
- Revision 1.16: App Engine runs Gunicorn with app:app.
- Revision 1.17: Cloud SQL is configured through DATABASE_URL and cloud_sql_instances.
- Revision 1.18: Secrets belong in environment configuration, not source code.
- Revision 1.19: CSRF and production error handling should be improved before real deployment.
- Revision 1.20: Testing should cover role boundaries and database writes.

### Revision pass 2

- Revision 2.1: Flask routes connect URLs to Python functions.
- Revision 2.2: Blueprints group related routes.
- Revision 2.3: Templates turn Python data into HTML.
- Revision 2.4: Static CSS controls the look of pages.
- Revision 2.5: Static JavaScript controls browser interactions.
- Revision 2.6: SQLAlchemy models represent database tables.
- Revision 2.7: db.session.commit saves pending database changes.
- Revision 2.8: Flask-Login provides current_user.
- Revision 2.9: Student and faculty sessions use s: and f: prefixes.
- Revision 2.10: The course catalog reads Module and Progress rows.
- Revision 2.11: The module page embeds YouTube and calls AI APIs.
- Revision 2.12: The dashboard reads counts and recent announcements.
- Revision 2.13: The tools page generates and saves AI content.
- Revision 2.14: The faculty portal creates modules, assignments, meetings, announcements, and analytics.
- Revision 2.15: The notification service wraps email, SMS, and WhatsApp.
- Revision 2.16: App Engine runs Gunicorn with app:app.
- Revision 2.17: Cloud SQL is configured through DATABASE_URL and cloud_sql_instances.
- Revision 2.18: Secrets belong in environment configuration, not source code.
- Revision 2.19: CSRF and production error handling should be improved before real deployment.
- Revision 2.20: Testing should cover role boundaries and database writes.

### Revision pass 3

- Revision 3.1: Flask routes connect URLs to Python functions.
- Revision 3.2: Blueprints group related routes.
- Revision 3.3: Templates turn Python data into HTML.
- Revision 3.4: Static CSS controls the look of pages.
- Revision 3.5: Static JavaScript controls browser interactions.
- Revision 3.6: SQLAlchemy models represent database tables.
- Revision 3.7: db.session.commit saves pending database changes.
- Revision 3.8: Flask-Login provides current_user.
- Revision 3.9: Student and faculty sessions use s: and f: prefixes.
- Revision 3.10: The course catalog reads Module and Progress rows.
- Revision 3.11: The module page embeds YouTube and calls AI APIs.
- Revision 3.12: The dashboard reads counts and recent announcements.
- Revision 3.13: The tools page generates and saves AI content.
- Revision 3.14: The faculty portal creates modules, assignments, meetings, announcements, and analytics.
- Revision 3.15: The notification service wraps email, SMS, and WhatsApp.
- Revision 3.16: App Engine runs Gunicorn with app:app.
- Revision 3.17: Cloud SQL is configured through DATABASE_URL and cloud_sql_instances.
- Revision 3.18: Secrets belong in environment configuration, not source code.
- Revision 3.19: CSRF and production error handling should be improved before real deployment.
- Revision 3.20: Testing should cover role boundaries and database writes.

### Revision pass 4

- Revision 4.1: Flask routes connect URLs to Python functions.
- Revision 4.2: Blueprints group related routes.
- Revision 4.3: Templates turn Python data into HTML.
- Revision 4.4: Static CSS controls the look of pages.
- Revision 4.5: Static JavaScript controls browser interactions.
- Revision 4.6: SQLAlchemy models represent database tables.
- Revision 4.7: db.session.commit saves pending database changes.
- Revision 4.8: Flask-Login provides current_user.
- Revision 4.9: Student and faculty sessions use s: and f: prefixes.
- Revision 4.10: The course catalog reads Module and Progress rows.
- Revision 4.11: The module page embeds YouTube and calls AI APIs.
- Revision 4.12: The dashboard reads counts and recent announcements.
- Revision 4.13: The tools page generates and saves AI content.
- Revision 4.14: The faculty portal creates modules, assignments, meetings, announcements, and analytics.
- Revision 4.15: The notification service wraps email, SMS, and WhatsApp.
- Revision 4.16: App Engine runs Gunicorn with app:app.
- Revision 4.17: Cloud SQL is configured through DATABASE_URL and cloud_sql_instances.
- Revision 4.18: Secrets belong in environment configuration, not source code.
- Revision 4.19: CSRF and production error handling should be improved before real deployment.
- Revision 4.20: Testing should cover role boundaries and database writes.

### Revision pass 5

- Revision 5.1: Flask routes connect URLs to Python functions.
- Revision 5.2: Blueprints group related routes.
- Revision 5.3: Templates turn Python data into HTML.
- Revision 5.4: Static CSS controls the look of pages.
- Revision 5.5: Static JavaScript controls browser interactions.
- Revision 5.6: SQLAlchemy models represent database tables.
- Revision 5.7: db.session.commit saves pending database changes.
- Revision 5.8: Flask-Login provides current_user.
- Revision 5.9: Student and faculty sessions use s: and f: prefixes.
- Revision 5.10: The course catalog reads Module and Progress rows.
- Revision 5.11: The module page embeds YouTube and calls AI APIs.
- Revision 5.12: The dashboard reads counts and recent announcements.
- Revision 5.13: The tools page generates and saves AI content.
- Revision 5.14: The faculty portal creates modules, assignments, meetings, announcements, and analytics.
- Revision 5.15: The notification service wraps email, SMS, and WhatsApp.
- Revision 5.16: App Engine runs Gunicorn with app:app.
- Revision 5.17: Cloud SQL is configured through DATABASE_URL and cloud_sql_instances.
- Revision 5.18: Secrets belong in environment configuration, not source code.
- Revision 5.19: CSRF and production error handling should be improved before real deployment.
- Revision 5.20: Testing should cover role boundaries and database writes.

### Revision pass 6

- Revision 6.1: Flask routes connect URLs to Python functions.
- Revision 6.2: Blueprints group related routes.
- Revision 6.3: Templates turn Python data into HTML.
- Revision 6.4: Static CSS controls the look of pages.
- Revision 6.5: Static JavaScript controls browser interactions.
- Revision 6.6: SQLAlchemy models represent database tables.
- Revision 6.7: db.session.commit saves pending database changes.
- Revision 6.8: Flask-Login provides current_user.
- Revision 6.9: Student and faculty sessions use s: and f: prefixes.
- Revision 6.10: The course catalog reads Module and Progress rows.
- Revision 6.11: The module page embeds YouTube and calls AI APIs.
- Revision 6.12: The dashboard reads counts and recent announcements.
- Revision 6.13: The tools page generates and saves AI content.
- Revision 6.14: The faculty portal creates modules, assignments, meetings, announcements, and analytics.
- Revision 6.15: The notification service wraps email, SMS, and WhatsApp.
- Revision 6.16: App Engine runs Gunicorn with app:app.
- Revision 6.17: Cloud SQL is configured through DATABASE_URL and cloud_sql_instances.
- Revision 6.18: Secrets belong in environment configuration, not source code.
- Revision 6.19: CSRF and production error handling should be improved before real deployment.
- Revision 6.20: Testing should cover role boundaries and database writes.

### Revision pass 7

- Revision 7.1: Flask routes connect URLs to Python functions.
- Revision 7.2: Blueprints group related routes.
- Revision 7.3: Templates turn Python data into HTML.
- Revision 7.4: Static CSS controls the look of pages.
- Revision 7.5: Static JavaScript controls browser interactions.
- Revision 7.6: SQLAlchemy models represent database tables.
- Revision 7.7: db.session.commit saves pending database changes.
- Revision 7.8: Flask-Login provides current_user.
- Revision 7.9: Student and faculty sessions use s: and f: prefixes.
- Revision 7.10: The course catalog reads Module and Progress rows.
- Revision 7.11: The module page embeds YouTube and calls AI APIs.
- Revision 7.12: The dashboard reads counts and recent announcements.
- Revision 7.13: The tools page generates and saves AI content.
- Revision 7.14: The faculty portal creates modules, assignments, meetings, announcements, and analytics.
- Revision 7.15: The notification service wraps email, SMS, and WhatsApp.
- Revision 7.16: App Engine runs Gunicorn with app:app.
- Revision 7.17: Cloud SQL is configured through DATABASE_URL and cloud_sql_instances.
- Revision 7.18: Secrets belong in environment configuration, not source code.
- Revision 7.19: CSRF and production error handling should be improved before real deployment.
- Revision 7.20: Testing should cover role boundaries and database writes.

### Revision pass 8

- Revision 8.1: Flask routes connect URLs to Python functions.
- Revision 8.2: Blueprints group related routes.
- Revision 8.3: Templates turn Python data into HTML.
- Revision 8.4: Static CSS controls the look of pages.
- Revision 8.5: Static JavaScript controls browser interactions.
- Revision 8.6: SQLAlchemy models represent database tables.
- Revision 8.7: db.session.commit saves pending database changes.
- Revision 8.8: Flask-Login provides current_user.
- Revision 8.9: Student and faculty sessions use s: and f: prefixes.
- Revision 8.10: The course catalog reads Module and Progress rows.
- Revision 8.11: The module page embeds YouTube and calls AI APIs.
- Revision 8.12: The dashboard reads counts and recent announcements.
- Revision 8.13: The tools page generates and saves AI content.
- Revision 8.14: The faculty portal creates modules, assignments, meetings, announcements, and analytics.
- Revision 8.15: The notification service wraps email, SMS, and WhatsApp.
- Revision 8.16: App Engine runs Gunicorn with app:app.
- Revision 8.17: Cloud SQL is configured through DATABASE_URL and cloud_sql_instances.
- Revision 8.18: Secrets belong in environment configuration, not source code.
- Revision 8.19: CSRF and production error handling should be improved before real deployment.
- Revision 8.20: Testing should cover role boundaries and database writes.

### Revision pass 9

- Revision 9.1: Flask routes connect URLs to Python functions.
- Revision 9.2: Blueprints group related routes.
- Revision 9.3: Templates turn Python data into HTML.
- Revision 9.4: Static CSS controls the look of pages.
- Revision 9.5: Static JavaScript controls browser interactions.
- Revision 9.6: SQLAlchemy models represent database tables.
- Revision 9.7: db.session.commit saves pending database changes.
- Revision 9.8: Flask-Login provides current_user.
- Revision 9.9: Student and faculty sessions use s: and f: prefixes.
- Revision 9.10: The course catalog reads Module and Progress rows.
- Revision 9.11: The module page embeds YouTube and calls AI APIs.
- Revision 9.12: The dashboard reads counts and recent announcements.
- Revision 9.13: The tools page generates and saves AI content.
- Revision 9.14: The faculty portal creates modules, assignments, meetings, announcements, and analytics.
- Revision 9.15: The notification service wraps email, SMS, and WhatsApp.
- Revision 9.16: App Engine runs Gunicorn with app:app.
- Revision 9.17: Cloud SQL is configured through DATABASE_URL and cloud_sql_instances.
- Revision 9.18: Secrets belong in environment configuration, not source code.
- Revision 9.19: CSRF and production error handling should be improved before real deployment.
- Revision 9.20: Testing should cover role boundaries and database writes.

### Revision pass 10

- Revision 10.1: Flask routes connect URLs to Python functions.
- Revision 10.2: Blueprints group related routes.
- Revision 10.3: Templates turn Python data into HTML.
- Revision 10.4: Static CSS controls the look of pages.
- Revision 10.5: Static JavaScript controls browser interactions.
- Revision 10.6: SQLAlchemy models represent database tables.
- Revision 10.7: db.session.commit saves pending database changes.
- Revision 10.8: Flask-Login provides current_user.
- Revision 10.9: Student and faculty sessions use s: and f: prefixes.
- Revision 10.10: The course catalog reads Module and Progress rows.
- Revision 10.11: The module page embeds YouTube and calls AI APIs.
- Revision 10.12: The dashboard reads counts and recent announcements.
- Revision 10.13: The tools page generates and saves AI content.
- Revision 10.14: The faculty portal creates modules, assignments, meetings, announcements, and analytics.
- Revision 10.15: The notification service wraps email, SMS, and WhatsApp.
- Revision 10.16: App Engine runs Gunicorn with app:app.
- Revision 10.17: Cloud SQL is configured through DATABASE_URL and cloud_sql_instances.
- Revision 10.18: Secrets belong in environment configuration, not source code.
- Revision 10.19: CSRF and production error handling should be improved before real deployment.
- Revision 10.20: Testing should cover role boundaries and database writes.

### Revision pass 11

- Revision 11.1: Flask routes connect URLs to Python functions.
- Revision 11.2: Blueprints group related routes.
- Revision 11.3: Templates turn Python data into HTML.
- Revision 11.4: Static CSS controls the look of pages.
- Revision 11.5: Static JavaScript controls browser interactions.
- Revision 11.6: SQLAlchemy models represent database tables.
- Revision 11.7: db.session.commit saves pending database changes.
- Revision 11.8: Flask-Login provides current_user.
- Revision 11.9: Student and faculty sessions use s: and f: prefixes.
- Revision 11.10: The course catalog reads Module and Progress rows.
- Revision 11.11: The module page embeds YouTube and calls AI APIs.
- Revision 11.12: The dashboard reads counts and recent announcements.
- Revision 11.13: The tools page generates and saves AI content.
- Revision 11.14: The faculty portal creates modules, assignments, meetings, announcements, and analytics.
- Revision 11.15: The notification service wraps email, SMS, and WhatsApp.
- Revision 11.16: App Engine runs Gunicorn with app:app.
- Revision 11.17: Cloud SQL is configured through DATABASE_URL and cloud_sql_instances.
- Revision 11.18: Secrets belong in environment configuration, not source code.
- Revision 11.19: CSRF and production error handling should be improved before real deployment.
- Revision 11.20: Testing should cover role boundaries and database writes.

### Revision pass 12

- Revision 12.1: Flask routes connect URLs to Python functions.
- Revision 12.2: Blueprints group related routes.
- Revision 12.3: Templates turn Python data into HTML.
- Revision 12.4: Static CSS controls the look of pages.
- Revision 12.5: Static JavaScript controls browser interactions.
- Revision 12.6: SQLAlchemy models represent database tables.
- Revision 12.7: db.session.commit saves pending database changes.
- Revision 12.8: Flask-Login provides current_user.
- Revision 12.9: Student and faculty sessions use s: and f: prefixes.
- Revision 12.10: The course catalog reads Module and Progress rows.
- Revision 12.11: The module page embeds YouTube and calls AI APIs.
- Revision 12.12: The dashboard reads counts and recent announcements.
- Revision 12.13: The tools page generates and saves AI content.
- Revision 12.14: The faculty portal creates modules, assignments, meetings, announcements, and analytics.
- Revision 12.15: The notification service wraps email, SMS, and WhatsApp.
- Revision 12.16: App Engine runs Gunicorn with app:app.
- Revision 12.17: Cloud SQL is configured through DATABASE_URL and cloud_sql_instances.
- Revision 12.18: Secrets belong in environment configuration, not source code.
- Revision 12.19: CSRF and production error handling should be improved before real deployment.
- Revision 12.20: Testing should cover role boundaries and database writes.


---

## Appendix C. Complete Beginner Walkthrough Script

- This script is for verbally presenting the project from scratch.
- Each line can become one spoken sentence or one slide bullet.


### Walkthrough repetition 1

- Speaker note 1.1: Start by saying Akshara Academy is a Flask web application for AI-powered learning.
- Speaker note 1.2: Explain that visitors land on landing.html.
- Speaker note 1.3: Explain that students and faculty have separate registration and login routes.
- Speaker note 1.4: Explain that Student and Faculty models both inherit UserMixin.
- Speaker note 1.5: Explain that get_id prefixes keep the two roles separate in Flask-Login sessions.
- Speaker note 1.6: Show app.py and point to blueprint registration.
- Speaker note 1.7: Show models.py and point to Student, Faculty, Module, Progress, Assignment, Submission, Meeting, Announcement, saved AI content, Notification, and FacultyChatHistory.
- Speaker note 1.8: Show database/elearning_platform.sql and explain that it is the MySQL schema seed file.
- Speaker note 1.9: Explain the difference between SQL schema and ORM models.
- Speaker note 1.10: Open the course catalog and explain grouped modules.
- Speaker note 1.11: Open a module and explain the YouTube iframe.
- Speaker note 1.12: Click progress buttons and explain /courses/update_progress.
- Speaker note 1.13: Click AI summary and explain /api/ai/summarize.
- Speaker note 1.14: Open AI tools and explain quiz, flashcards, mindmap, and saved content.
- Speaker note 1.15: Switch to faculty portal and explain faculty_required.
- Speaker note 1.16: Create a module and explain Module rows.
- Speaker note 1.17: Create an assignment and explain Assignment plus NotificationService.
- Speaker note 1.18: Submit as student and grade as faculty to show Submission workflow.
- Speaker note 1.19: Create a meeting and explain in-app notification plus external notification.
- Speaker note 1.20: Open students analytics and explain Chart.js.
- Speaker note 1.21: Open faculty assistant and explain chat history and Groq.
- Speaker note 1.22: Open app.yaml and explain App Engine, Gunicorn, DATABASE_URL, and Cloud SQL.
- Speaker note 1.23: End by explaining security improvements and tests to add.

### Walkthrough repetition 2

- Speaker note 2.1: Start by saying Akshara Academy is a Flask web application for AI-powered learning.
- Speaker note 2.2: Explain that visitors land on landing.html.
- Speaker note 2.3: Explain that students and faculty have separate registration and login routes.
- Speaker note 2.4: Explain that Student and Faculty models both inherit UserMixin.
- Speaker note 2.5: Explain that get_id prefixes keep the two roles separate in Flask-Login sessions.
- Speaker note 2.6: Show app.py and point to blueprint registration.
- Speaker note 2.7: Show models.py and point to Student, Faculty, Module, Progress, Assignment, Submission, Meeting, Announcement, saved AI content, Notification, and FacultyChatHistory.
- Speaker note 2.8: Show database/elearning_platform.sql and explain that it is the MySQL schema seed file.
- Speaker note 2.9: Explain the difference between SQL schema and ORM models.
- Speaker note 2.10: Open the course catalog and explain grouped modules.
- Speaker note 2.11: Open a module and explain the YouTube iframe.
- Speaker note 2.12: Click progress buttons and explain /courses/update_progress.
- Speaker note 2.13: Click AI summary and explain /api/ai/summarize.
- Speaker note 2.14: Open AI tools and explain quiz, flashcards, mindmap, and saved content.
- Speaker note 2.15: Switch to faculty portal and explain faculty_required.
- Speaker note 2.16: Create a module and explain Module rows.
- Speaker note 2.17: Create an assignment and explain Assignment plus NotificationService.
- Speaker note 2.18: Submit as student and grade as faculty to show Submission workflow.
- Speaker note 2.19: Create a meeting and explain in-app notification plus external notification.
- Speaker note 2.20: Open students analytics and explain Chart.js.
- Speaker note 2.21: Open faculty assistant and explain chat history and Groq.
- Speaker note 2.22: Open app.yaml and explain App Engine, Gunicorn, DATABASE_URL, and Cloud SQL.
- Speaker note 2.23: End by explaining security improvements and tests to add.

### Walkthrough repetition 3

- Speaker note 3.1: Start by saying Akshara Academy is a Flask web application for AI-powered learning.
- Speaker note 3.2: Explain that visitors land on landing.html.
- Speaker note 3.3: Explain that students and faculty have separate registration and login routes.
- Speaker note 3.4: Explain that Student and Faculty models both inherit UserMixin.
- Speaker note 3.5: Explain that get_id prefixes keep the two roles separate in Flask-Login sessions.
- Speaker note 3.6: Show app.py and point to blueprint registration.
- Speaker note 3.7: Show models.py and point to Student, Faculty, Module, Progress, Assignment, Submission, Meeting, Announcement, saved AI content, Notification, and FacultyChatHistory.
- Speaker note 3.8: Show database/elearning_platform.sql and explain that it is the MySQL schema seed file.
- Speaker note 3.9: Explain the difference between SQL schema and ORM models.
- Speaker note 3.10: Open the course catalog and explain grouped modules.
- Speaker note 3.11: Open a module and explain the YouTube iframe.
- Speaker note 3.12: Click progress buttons and explain /courses/update_progress.
- Speaker note 3.13: Click AI summary and explain /api/ai/summarize.
- Speaker note 3.14: Open AI tools and explain quiz, flashcards, mindmap, and saved content.
- Speaker note 3.15: Switch to faculty portal and explain faculty_required.
- Speaker note 3.16: Create a module and explain Module rows.
- Speaker note 3.17: Create an assignment and explain Assignment plus NotificationService.
- Speaker note 3.18: Submit as student and grade as faculty to show Submission workflow.
- Speaker note 3.19: Create a meeting and explain in-app notification plus external notification.
- Speaker note 3.20: Open students analytics and explain Chart.js.
- Speaker note 3.21: Open faculty assistant and explain chat history and Groq.
- Speaker note 3.22: Open app.yaml and explain App Engine, Gunicorn, DATABASE_URL, and Cloud SQL.
- Speaker note 3.23: End by explaining security improvements and tests to add.

### Walkthrough repetition 4

- Speaker note 4.1: Start by saying Akshara Academy is a Flask web application for AI-powered learning.
- Speaker note 4.2: Explain that visitors land on landing.html.
- Speaker note 4.3: Explain that students and faculty have separate registration and login routes.
- Speaker note 4.4: Explain that Student and Faculty models both inherit UserMixin.
- Speaker note 4.5: Explain that get_id prefixes keep the two roles separate in Flask-Login sessions.
- Speaker note 4.6: Show app.py and point to blueprint registration.
- Speaker note 4.7: Show models.py and point to Student, Faculty, Module, Progress, Assignment, Submission, Meeting, Announcement, saved AI content, Notification, and FacultyChatHistory.
- Speaker note 4.8: Show database/elearning_platform.sql and explain that it is the MySQL schema seed file.
- Speaker note 4.9: Explain the difference between SQL schema and ORM models.
- Speaker note 4.10: Open the course catalog and explain grouped modules.
- Speaker note 4.11: Open a module and explain the YouTube iframe.
- Speaker note 4.12: Click progress buttons and explain /courses/update_progress.
- Speaker note 4.13: Click AI summary and explain /api/ai/summarize.
- Speaker note 4.14: Open AI tools and explain quiz, flashcards, mindmap, and saved content.
- Speaker note 4.15: Switch to faculty portal and explain faculty_required.
- Speaker note 4.16: Create a module and explain Module rows.
- Speaker note 4.17: Create an assignment and explain Assignment plus NotificationService.
- Speaker note 4.18: Submit as student and grade as faculty to show Submission workflow.
- Speaker note 4.19: Create a meeting and explain in-app notification plus external notification.
- Speaker note 4.20: Open students analytics and explain Chart.js.
- Speaker note 4.21: Open faculty assistant and explain chat history and Groq.
- Speaker note 4.22: Open app.yaml and explain App Engine, Gunicorn, DATABASE_URL, and Cloud SQL.
- Speaker note 4.23: End by explaining security improvements and tests to add.

### Walkthrough repetition 5

- Speaker note 5.1: Start by saying Akshara Academy is a Flask web application for AI-powered learning.
- Speaker note 5.2: Explain that visitors land on landing.html.
- Speaker note 5.3: Explain that students and faculty have separate registration and login routes.
- Speaker note 5.4: Explain that Student and Faculty models both inherit UserMixin.
- Speaker note 5.5: Explain that get_id prefixes keep the two roles separate in Flask-Login sessions.
- Speaker note 5.6: Show app.py and point to blueprint registration.
- Speaker note 5.7: Show models.py and point to Student, Faculty, Module, Progress, Assignment, Submission, Meeting, Announcement, saved AI content, Notification, and FacultyChatHistory.
- Speaker note 5.8: Show database/elearning_platform.sql and explain that it is the MySQL schema seed file.
- Speaker note 5.9: Explain the difference between SQL schema and ORM models.
- Speaker note 5.10: Open the course catalog and explain grouped modules.
- Speaker note 5.11: Open a module and explain the YouTube iframe.
- Speaker note 5.12: Click progress buttons and explain /courses/update_progress.
- Speaker note 5.13: Click AI summary and explain /api/ai/summarize.
- Speaker note 5.14: Open AI tools and explain quiz, flashcards, mindmap, and saved content.
- Speaker note 5.15: Switch to faculty portal and explain faculty_required.
- Speaker note 5.16: Create a module and explain Module rows.
- Speaker note 5.17: Create an assignment and explain Assignment plus NotificationService.
- Speaker note 5.18: Submit as student and grade as faculty to show Submission workflow.
- Speaker note 5.19: Create a meeting and explain in-app notification plus external notification.
- Speaker note 5.20: Open students analytics and explain Chart.js.
- Speaker note 5.21: Open faculty assistant and explain chat history and Groq.
- Speaker note 5.22: Open app.yaml and explain App Engine, Gunicorn, DATABASE_URL, and Cloud SQL.
- Speaker note 5.23: End by explaining security improvements and tests to add.

### Walkthrough repetition 6

- Speaker note 6.1: Start by saying Akshara Academy is a Flask web application for AI-powered learning.
- Speaker note 6.2: Explain that visitors land on landing.html.
- Speaker note 6.3: Explain that students and faculty have separate registration and login routes.
- Speaker note 6.4: Explain that Student and Faculty models both inherit UserMixin.
- Speaker note 6.5: Explain that get_id prefixes keep the two roles separate in Flask-Login sessions.
- Speaker note 6.6: Show app.py and point to blueprint registration.
- Speaker note 6.7: Show models.py and point to Student, Faculty, Module, Progress, Assignment, Submission, Meeting, Announcement, saved AI content, Notification, and FacultyChatHistory.
- Speaker note 6.8: Show database/elearning_platform.sql and explain that it is the MySQL schema seed file.
- Speaker note 6.9: Explain the difference between SQL schema and ORM models.
- Speaker note 6.10: Open the course catalog and explain grouped modules.
- Speaker note 6.11: Open a module and explain the YouTube iframe.
- Speaker note 6.12: Click progress buttons and explain /courses/update_progress.
- Speaker note 6.13: Click AI summary and explain /api/ai/summarize.
- Speaker note 6.14: Open AI tools and explain quiz, flashcards, mindmap, and saved content.
- Speaker note 6.15: Switch to faculty portal and explain faculty_required.
- Speaker note 6.16: Create a module and explain Module rows.
- Speaker note 6.17: Create an assignment and explain Assignment plus NotificationService.
- Speaker note 6.18: Submit as student and grade as faculty to show Submission workflow.
- Speaker note 6.19: Create a meeting and explain in-app notification plus external notification.
- Speaker note 6.20: Open students analytics and explain Chart.js.
- Speaker note 6.21: Open faculty assistant and explain chat history and Groq.
- Speaker note 6.22: Open app.yaml and explain App Engine, Gunicorn, DATABASE_URL, and Cloud SQL.
- Speaker note 6.23: End by explaining security improvements and tests to add.

### Walkthrough repetition 7

- Speaker note 7.1: Start by saying Akshara Academy is a Flask web application for AI-powered learning.
- Speaker note 7.2: Explain that visitors land on landing.html.
- Speaker note 7.3: Explain that students and faculty have separate registration and login routes.
- Speaker note 7.4: Explain that Student and Faculty models both inherit UserMixin.
- Speaker note 7.5: Explain that get_id prefixes keep the two roles separate in Flask-Login sessions.
- Speaker note 7.6: Show app.py and point to blueprint registration.
- Speaker note 7.7: Show models.py and point to Student, Faculty, Module, Progress, Assignment, Submission, Meeting, Announcement, saved AI content, Notification, and FacultyChatHistory.
- Speaker note 7.8: Show database/elearning_platform.sql and explain that it is the MySQL schema seed file.
- Speaker note 7.9: Explain the difference between SQL schema and ORM models.
- Speaker note 7.10: Open the course catalog and explain grouped modules.
- Speaker note 7.11: Open a module and explain the YouTube iframe.
- Speaker note 7.12: Click progress buttons and explain /courses/update_progress.
- Speaker note 7.13: Click AI summary and explain /api/ai/summarize.
- Speaker note 7.14: Open AI tools and explain quiz, flashcards, mindmap, and saved content.
- Speaker note 7.15: Switch to faculty portal and explain faculty_required.
- Speaker note 7.16: Create a module and explain Module rows.
- Speaker note 7.17: Create an assignment and explain Assignment plus NotificationService.
- Speaker note 7.18: Submit as student and grade as faculty to show Submission workflow.
- Speaker note 7.19: Create a meeting and explain in-app notification plus external notification.
- Speaker note 7.20: Open students analytics and explain Chart.js.
- Speaker note 7.21: Open faculty assistant and explain chat history and Groq.
- Speaker note 7.22: Open app.yaml and explain App Engine, Gunicorn, DATABASE_URL, and Cloud SQL.
- Speaker note 7.23: End by explaining security improvements and tests to add.

### Walkthrough repetition 8

- Speaker note 8.1: Start by saying Akshara Academy is a Flask web application for AI-powered learning.
- Speaker note 8.2: Explain that visitors land on landing.html.
- Speaker note 8.3: Explain that students and faculty have separate registration and login routes.
- Speaker note 8.4: Explain that Student and Faculty models both inherit UserMixin.
- Speaker note 8.5: Explain that get_id prefixes keep the two roles separate in Flask-Login sessions.
- Speaker note 8.6: Show app.py and point to blueprint registration.
- Speaker note 8.7: Show models.py and point to Student, Faculty, Module, Progress, Assignment, Submission, Meeting, Announcement, saved AI content, Notification, and FacultyChatHistory.
- Speaker note 8.8: Show database/elearning_platform.sql and explain that it is the MySQL schema seed file.
- Speaker note 8.9: Explain the difference between SQL schema and ORM models.
- Speaker note 8.10: Open the course catalog and explain grouped modules.
- Speaker note 8.11: Open a module and explain the YouTube iframe.
- Speaker note 8.12: Click progress buttons and explain /courses/update_progress.
- Speaker note 8.13: Click AI summary and explain /api/ai/summarize.
- Speaker note 8.14: Open AI tools and explain quiz, flashcards, mindmap, and saved content.
- Speaker note 8.15: Switch to faculty portal and explain faculty_required.
- Speaker note 8.16: Create a module and explain Module rows.
- Speaker note 8.17: Create an assignment and explain Assignment plus NotificationService.
- Speaker note 8.18: Submit as student and grade as faculty to show Submission workflow.
- Speaker note 8.19: Create a meeting and explain in-app notification plus external notification.
- Speaker note 8.20: Open students analytics and explain Chart.js.
- Speaker note 8.21: Open faculty assistant and explain chat history and Groq.
- Speaker note 8.22: Open app.yaml and explain App Engine, Gunicorn, DATABASE_URL, and Cloud SQL.
- Speaker note 8.23: End by explaining security improvements and tests to add.

### Walkthrough repetition 9

- Speaker note 9.1: Start by saying Akshara Academy is a Flask web application for AI-powered learning.
- Speaker note 9.2: Explain that visitors land on landing.html.
- Speaker note 9.3: Explain that students and faculty have separate registration and login routes.
- Speaker note 9.4: Explain that Student and Faculty models both inherit UserMixin.
- Speaker note 9.5: Explain that get_id prefixes keep the two roles separate in Flask-Login sessions.
- Speaker note 9.6: Show app.py and point to blueprint registration.
- Speaker note 9.7: Show models.py and point to Student, Faculty, Module, Progress, Assignment, Submission, Meeting, Announcement, saved AI content, Notification, and FacultyChatHistory.
- Speaker note 9.8: Show database/elearning_platform.sql and explain that it is the MySQL schema seed file.
- Speaker note 9.9: Explain the difference between SQL schema and ORM models.
- Speaker note 9.10: Open the course catalog and explain grouped modules.
- Speaker note 9.11: Open a module and explain the YouTube iframe.
- Speaker note 9.12: Click progress buttons and explain /courses/update_progress.
- Speaker note 9.13: Click AI summary and explain /api/ai/summarize.
- Speaker note 9.14: Open AI tools and explain quiz, flashcards, mindmap, and saved content.
- Speaker note 9.15: Switch to faculty portal and explain faculty_required.
- Speaker note 9.16: Create a module and explain Module rows.
- Speaker note 9.17: Create an assignment and explain Assignment plus NotificationService.
- Speaker note 9.18: Submit as student and grade as faculty to show Submission workflow.
- Speaker note 9.19: Create a meeting and explain in-app notification plus external notification.
- Speaker note 9.20: Open students analytics and explain Chart.js.
- Speaker note 9.21: Open faculty assistant and explain chat history and Groq.
- Speaker note 9.22: Open app.yaml and explain App Engine, Gunicorn, DATABASE_URL, and Cloud SQL.
- Speaker note 9.23: End by explaining security improvements and tests to add.

### Walkthrough repetition 10

- Speaker note 10.1: Start by saying Akshara Academy is a Flask web application for AI-powered learning.
- Speaker note 10.2: Explain that visitors land on landing.html.
- Speaker note 10.3: Explain that students and faculty have separate registration and login routes.
- Speaker note 10.4: Explain that Student and Faculty models both inherit UserMixin.
- Speaker note 10.5: Explain that get_id prefixes keep the two roles separate in Flask-Login sessions.
- Speaker note 10.6: Show app.py and point to blueprint registration.
- Speaker note 10.7: Show models.py and point to Student, Faculty, Module, Progress, Assignment, Submission, Meeting, Announcement, saved AI content, Notification, and FacultyChatHistory.
- Speaker note 10.8: Show database/elearning_platform.sql and explain that it is the MySQL schema seed file.
- Speaker note 10.9: Explain the difference between SQL schema and ORM models.
- Speaker note 10.10: Open the course catalog and explain grouped modules.
- Speaker note 10.11: Open a module and explain the YouTube iframe.
- Speaker note 10.12: Click progress buttons and explain /courses/update_progress.
- Speaker note 10.13: Click AI summary and explain /api/ai/summarize.
- Speaker note 10.14: Open AI tools and explain quiz, flashcards, mindmap, and saved content.
- Speaker note 10.15: Switch to faculty portal and explain faculty_required.
- Speaker note 10.16: Create a module and explain Module rows.
- Speaker note 10.17: Create an assignment and explain Assignment plus NotificationService.
- Speaker note 10.18: Submit as student and grade as faculty to show Submission workflow.
- Speaker note 10.19: Create a meeting and explain in-app notification plus external notification.
- Speaker note 10.20: Open students analytics and explain Chart.js.
- Speaker note 10.21: Open faculty assistant and explain chat history and Groq.
- Speaker note 10.22: Open app.yaml and explain App Engine, Gunicorn, DATABASE_URL, and Cloud SQL.
- Speaker note 10.23: End by explaining security improvements and tests to add.


---

## End of Complete Beginner Guide

- You now have a full beginner-oriented map of Akshara Academy.
- Regenerate this guide after major changes to models, routes, templates, deployment files, or integrations.
