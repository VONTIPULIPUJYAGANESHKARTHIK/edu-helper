from app import app, db, Student, Notification
with app.app_context():
    # Login a user
    student = Student.query.first()
    if not student:
        print("No student found. Create one.")
        student = Student(name='Test', email='test@test.com', password_hash='123')
        db.session.add(student)
        db.session.commit()
    with app.test_client(user=student) as client:
        # Since Flask 1.1+, test_client doesn't accept `user=` natively without extensions, 
        # let's just make a request to /courses which requires login.
        # Wait, let's login properly via POST
        pass
