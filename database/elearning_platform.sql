-- 1. Create Database
CREATE DATABASE IF NOT EXISTS elearning_platform;
USE elearning_platform;

-- =========================
-- 2. STUDENT TABLE
-- =========================
CREATE TABLE IF NOT EXISTS STUDENT (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    phone VARCHAR(20),
    password_hash VARCHAR(256) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- 3. FACULTY TABLE (NEW)
-- =========================
CREATE TABLE IF NOT EXISTS FACULTY (
    faculty_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    phone VARCHAR(20),
    password_hash VARCHAR(256) NOT NULL,
    specialization VARCHAR(150),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- 4. MODULE TABLE (UPDATED)
-- =========================
CREATE TABLE IF NOT EXISTS MODULE (
    module_id INT AUTO_INCREMENT PRIMARY KEY,
    faculty_id INT,
    title VARCHAR(200) NOT NULL,
    category VARCHAR(100) NOT NULL,
    difficulty VARCHAR(50),
    duration_minutes INT,
    youtube_url VARCHAR(500) NOT NULL,
    transcript TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (faculty_id) REFERENCES FACULTY(faculty_id) ON DELETE SET NULL
);

-- =========================
-- 5. PROGRESS TABLE
-- =========================
CREATE TABLE IF NOT EXISTS PROGRESS (
    progress_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    module_id INT NOT NULL,
    status VARCHAR(50) DEFAULT 'started',
    started_on DATETIME DEFAULT CURRENT_TIMESTAMP,
    completed_on DATETIME NULL,
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id) ON DELETE CASCADE,
    FOREIGN KEY (module_id) REFERENCES MODULE(module_id) ON DELETE CASCADE
);

-- =========================
-- 6. ASSIGNMENT TABLE (NEW)
-- =========================
CREATE TABLE IF NOT EXISTS ASSIGNMENT (
    assignment_id INT AUTO_INCREMENT PRIMARY KEY,
    module_id INT,
    faculty_id INT,
    title VARCHAR(200),
    description TEXT,
    due_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (module_id) REFERENCES MODULE(module_id) ON DELETE CASCADE,
    FOREIGN KEY (faculty_id) REFERENCES FACULTY(faculty_id) ON DELETE SET NULL
);

-- =========================
-- 7. SUBMISSION TABLE (NEW)
-- =========================
CREATE TABLE IF NOT EXISTS SUBMISSION (
    submission_id INT AUTO_INCREMENT PRIMARY KEY,
    assignment_id INT,
    student_id INT,
    file_url VARCHAR(300),
    submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    grade VARCHAR(10),
    feedback TEXT,
    FOREIGN KEY (assignment_id) REFERENCES ASSIGNMENT(assignment_id) ON DELETE CASCADE,
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id) ON DELETE CASCADE
);

-- =========================
-- 8. MEETING TABLE (NEW)
-- =========================
CREATE TABLE IF NOT EXISTS MEETING (
    meeting_id INT AUTO_INCREMENT PRIMARY KEY,
    faculty_id INT,
    module_id INT,
    topic VARCHAR(200),
    meeting_link VARCHAR(300),
    schedule DATETIME,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (faculty_id) REFERENCES FACULTY(faculty_id) ON DELETE SET NULL,
    FOREIGN KEY (module_id) REFERENCES MODULE(module_id) ON DELETE CASCADE
);

-- =========================
-- 9. ANNOUNCEMENT TABLE (NEW)
-- =========================
CREATE TABLE IF NOT EXISTS ANNOUNCEMENT (
    announcement_id INT AUTO_INCREMENT PRIMARY KEY,
    module_id INT,
    faculty_id INT,
    title VARCHAR(200),
    message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (module_id) REFERENCES MODULE(module_id) ON DELETE CASCADE,
    FOREIGN KEY (faculty_id) REFERENCES FACULTY(faculty_id) ON DELETE SET NULL
);

-- =========================
-- 10. INDEXES (Performance)
-- =========================
CREATE INDEX idx_student_email ON STUDENT(email);
CREATE INDEX idx_faculty_email ON FACULTY(email);
CREATE INDEX idx_module_category ON MODULE(category);

-- =========================
-- 11. SAVED AI CONTENT TABLES (NEW)
-- =========================
CREATE TABLE IF NOT EXISTS SAVED_QUIZ (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    module_id INT,
    topic VARCHAR(200) NOT NULL,
    questions TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id) ON DELETE CASCADE,
    FOREIGN KEY (module_id) REFERENCES MODULE(module_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS SAVED_FLASHCARD (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    module_id INT,
    topic VARCHAR(200) NOT NULL,
    cards TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id) ON DELETE CASCADE,
    FOREIGN KEY (module_id) REFERENCES MODULE(module_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS SAVED_MINDMAP (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    module_id INT,
    topic VARCHAR(200) NOT NULL,
    tree_data TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES STUDENT(student_id) ON DELETE CASCADE,
    FOREIGN KEY (module_id) REFERENCES MODULE(module_id) ON DELETE CASCADE
);

-- =========================
-- 12. INSERT YOUR MODULE DATA
-- =========================

-- DBMS Modules
INSERT INTO MODULE (title, category, difficulty, duration_minutes, youtube_url) VALUES
('DBMS Introduction - Part 1', 'DBMS', 'Beginner', 12, 'https://www.youtube.com/watch?v=T7AxM7Vqvaw'),
('DBMS Architecture - Part 2', 'DBMS', 'Beginner', 15, 'https://www.youtube.com/watch?v=bjIEw15FKs8'),
('Data Models in DBMS - Part 3', 'DBMS', 'Intermediate', 20, 'https://www.youtube.com/watch?v=MjwaP18s0Xs'),
('Relational Model - Part 4', 'DBMS', 'Intermediate', 18, 'https://www.youtube.com/watch?v=dR-jJimWWHA');

-- HTML Modules
INSERT INTO MODULE (title, category, difficulty, duration_minutes, youtube_url) VALUES
('HTML Tutorial for Beginners', 'HTML', 'Beginner', 25, 'https://www.youtube.com/watch?v=x8tqs2qAOEc'),
('HTML Tags and Elements', 'HTML', 'Beginner', 20, 'https://www.youtube.com/watch?v=Vxjjrk92NSM'),
('HTML Attributes', 'HTML', 'Beginner', 15, 'https://www.youtube.com/watch?v=ORXb6iwz8PU'),
('HTML Forms and Inputs', 'HTML', 'Intermediate', 30, 'https://www.youtube.com/watch?v=L8qGPHC9xUc');

-- Java Modules
INSERT INTO MODULE (title, category, difficulty, duration_minutes, youtube_url) VALUES
('Java Programming Tutorial 1', 'Java', 'Beginner', 20, 'https://www.youtube.com/watch?v=bm0OyhwFDuY'),
('Java Variables and Data Types', 'Java', 'Beginner', 18, 'https://www.youtube.com/watch?v=WRISYpKhIrc'),
('Java Operators', 'Java', 'Beginner', 15, 'https://www.youtube.com/watch?v=tSqNBjGacYk'),
('Java Control Statements', 'Java', 'Intermediate', 25, 'https://www.youtube.com/watch?v=NHrsLjhjmi4');
