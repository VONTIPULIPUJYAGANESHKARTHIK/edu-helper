CREATE DATABASE IF NOT EXISTS elearning;

USE elearning;

DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS lessons;
DROP TABLE IF EXISTS enrollments;

CREATE TABLE users(
id INT AUTO_INCREMENT PRIMARY KEY,
name VARCHAR(100),
email VARCHAR(100) UNIQUE,
password VARCHAR(255)
);

CREATE TABLE courses(
course_id INT AUTO_INCREMENT PRIMARY KEY,
course_name VARCHAR(200),
description TEXT
);

CREATE TABLE lessons(
lesson_id INT AUTO_INCREMENT PRIMARY KEY,
course_id INT,
lesson_title VARCHAR(200),
video_url TEXT
);

CREATE TABLE enrollments(
id INT AUTO_INCREMENT PRIMARY KEY,
user_id INT,
course_id INT
);

INSERT INTO courses(course_name,description)
VALUES
('Python Learning','Learn Python from beginner to advanced'),

('Web Development','Learn HTML CSS JavaScript');

INSERT INTO lessons(course_id,lesson_title,video_url)
VALUES
(1,'Python Introduction','https://youtu.be/t2_Q2BRzeEE?si=qRF6FWgcndfdeotW'),

(2,'Web Development Intro','https://youtu.be/-4e3ewcTupM?si=F0srffGAzB3kwzuT');