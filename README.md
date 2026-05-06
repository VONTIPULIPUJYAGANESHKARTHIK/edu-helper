# 📚 Akshara Academy — E-Learning Content Catalog with Progress Tracking

> A full-stack AI-enhanced Learning Management System (LMS) built for seamless faculty–student interaction, automated content generation, and real-time WhatsApp notifications.

---

## 🏫 About the Project

**Akshara Academy** is an E-Learning Portal developed as a DBMS & UID project by B.Tech (AI & Data Science) students at **Amrita Vishwa Vidyapeetham, Delhi NCR, Faridabad** (IV Semester, UG-II).

Many educational platforms exist today, but none provide a truly unified system to monitor student progress across different learning modules. This project addresses that gap by building a lightweight, AI-powered LMS that logs, monitors, and analyzes individual student progress across all learning modules.

---

## 🚀 Features

### Core LMS Features
- 📋 Course catalog with structured learning modules
- 📊 Student progress tracking (Started / In Progress / Completed)
- 👩‍🏫 Dual user roles — **Faculty** and **Student** dashboards
- 📝 Assignment submission and grading system
- 📢 Announcements and meeting scheduling

### AI-Powered Features

| AI Feature | Key Capabilities | Main Benefit |
|---|---|---|
| **AI Chatbot** | 24/7 tutor based on course materials; faculty admin assistant | Instant help, saves teacher time |
| **AI Quizzes & Flashcards** | Auto-generates questions from lectures; adjusts difficulty per student | Boosts memory through active learning |
| **AI Mindmaps & Summaries** | Auto-draws visual concept maps; converts lectures into short summaries | Makes complex topics easy to visualize |
| **AI Smart Notes** | Converts messy transcripts into clean notes; highlights key dates and formulas | Saves formatting time, keeps materials organized |
| **WhatsApp Notifications** | Instant alerts for upcoming assignments; direct course updates | Keeps students engaged on their phones |

---

## 🗃️ Database Schema

The system uses a relational database with the following core tables:

- **FACULTY** — `faculty_id`, name, email, phone, password_hash, specialization
- **STUDENT** — `student_id`, name, email, phone, password_hash
- **MODULE** — `module_id`, faculty_id (FK), title, category, difficulty, duration_minutes, youtube_url, transcript
- **PROGRESS** — `progress_id`, student_id (FK), module_id (FK), status, started_on, completed_on
- **ASSIGNMENT** — `assignment_id`, module_id (FK), faculty_id (FK), title, description, due_date
- **SUBMISSION** — `submission_id`, assignment_id (FK), student_id (FK), file_url, submitted_at, grade, feedback
- **ANNOUNCEMENT** — `announcement_id`, module_id (FK), faculty_id (FK), title, message
- **MEETING** — `meeting_id`, faculty_id (FK), module_id (FK), topic, meeting_link, schedule
- **SAVED_QUIZ** — `id`, student_id (FK), module_id (FK), topic, questions
- **SAVED_MINDMAP** — `id`, student_id (FK), module_id (FK), topic, tree_data
- **SAVED_FLASHCARD** — `id`, student_id (FK), module_id (FK), topic, cards

---

## 🔧 System Architecture

The application is organized into four distinct layers:

| Layer | Description |
|---|---|
| **Presentation Layer** | Modular UI templates tailored for specific user roles (Auth, Student Dashboard, Faculty Course View) |
| **Logic Layer** | Flask web framework utilizing Blueprints to manage distinct routing for students and faculty |
| **AI Integration Layer** | Asynchronous background calls to LLM APIs (Groq / Llama3) for chats, notes, and quizzes |
| **Persistence Layer** | Relational Database management for storing user progress, generated assets, and interaction logs |

---

## 🛠️ Tools & Technologies

- **Backend:** Python, Flask, Flask-Login, Flask Blueprints
- **Database:** MySQL / Cloud SQL (Google Cloud)
- **AI / LLM:** Groq API (Llama3 model inference)
- **Frontend:** HTML5, CSS3, Jinja2 Templates
- **Notifications:** Periskope API (WhatsApp)
- **Cloud:** Google Cloud Platform (App Engine, Cloud SQL)
- **Diagramming:** diagrams.net (draw.io)
- **Version Control:** Git & GitHub

---

## ⚙️ System Workflow

```
START
  └─► Access Course Catalog
        └─► Show List of Modules
              └─► Choose Module
                    └─► View Module Details
                          └─► Display Module
                                └─► Navigate to Content
                                      ├─► Is module new? ──Yes──► Log "Started" status
                                      │                            └─► Access Module Link
                                      └─► Access Module Link
                                            ├─► Is module completed? ──Yes──► Log "Completed" status
                                            └─► No ──► Save State
                                                          └─► Show Progress Tracker
                                                                └─► END
```

---

## ⚠️ Challenges Faced

- **Cloud SQL Configuration** — Unix socket setup required precise IAM role assignment (Cloud SQL Client) and App Engine service account permissions, which was non-trivial for first-time deployments.
- **Groq API Reliability** — JSON responses occasionally returned malformed or incomplete structures; required robust error handling and fallback parsing to prevent student-facing crashes.
- **WhatsApp Notification Formatting** — Periskope API enforced strict phone number format (`91XXXXXXXXXX`); mismatched numbers silently dropped notifications without returning error codes.
- **Dual User Session Management** — Managing Student and Faculty user models under Flask-Login's single `user_loader` required a custom ID-prefix strategy to avoid session conflicts.

---

## 🔮 Future Scope

- 🌐 **Multilingual Support** — Hindi and regional Indian languages
- 📱 **Mobile App** — Flutter or React Native client
- 💬 **Peer Discussion Forums** — Community-driven learning
- 🧭 **Adaptive Learning Paths** — Personalized module recommendations based on student progress data
- 📈 **Predictive Analytics** — Identify "at-risk" students and enable early intervention before course failure

---

## 👥 Team — Group 14

| Name | Roll Number | Contributions |
|---|---|---|
| **P. Bhargav Ram** | DL.AI.U4AID24146 | Database SQL design, ER Diagram, PPT |
| **Amith Vignesh K** | DL.AI.U4AID24116 | Landing & Login Page, Faculty Dashboard, System Flowchart, Project Report |
| **Vishnu Karthik C** | DL.AI.U4AID24109 | Student Dashboard, Backend Logic, API Integration |
| **V. Pujya Ganesh** | DL.AI.U4AID24141 | GCP Deployment, Git & Version Control |

---

## 🎓 Academic Details

| Field | Details |
|---|---|
| **Institution** | Amrita Vishwa Vidyapeetham, Delhi NCR, Faridabad |
| **Department** | Artificial Intelligence & Data Science (AIDS) |
| **Program** | B.Tech (AIDS) — UG-II, IV Semester |
| **Subject Coordinator** | Dr. Divyanshu Sinha (Associate Professor) |
| **Subject Guide** | Dr. Vijay Kumar Soni (Assistant Professor) |

---

## 📚 References

1. Elmasri, R., & Navathe, S. B. (2015). *Fundamentals of Database Systems*. Pearson.
2. W3C. (2014). *HTML5: A vocabulary and associated APIs for HTML and XHTML*.
3. W3C. (2022). *Cascading Style Sheets (CSS) Snapshot*.
4. diagrams.net (draw.io) — ER diagram and workflow creation.
5. Google Cloud. (2024). *App Engine Standard Environment – Python 3 Runtime*. https://cloud.google.com/appengine/docs/
6. Groq Inc. (2024). *Groq API Documentation – Llama3 Model Inference*. https://console.groq.com/docs/
7. Pallets Projects. (2023). *Flask Documentation – Application Factories & Blueprints*. https://flask.palletsprojects.com/
8. Zawacki-Richter, O. et al. (2019). Systematic review of research on AI in higher education. *International Journal of Educational Technology*.

---

<p align="center">Made by Group 14 · Amrita Vishwa Vidyapeetham, Delhi NCR</p>