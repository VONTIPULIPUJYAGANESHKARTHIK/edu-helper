from app import app
from flask import render_template
from models import db, Student, Module

with app.test_client() as client:
    with app.app_context():
        # Get a real student
        s = Student.query.first()
        if s:
            with client.session_transaction() as sess:
                sess['_user_id'] = f"s:{s.student_id}"
                sess['_fresh'] = True
            
            res = client.get('/dashboard/tools')
            html = res.data.decode('utf-8')
            
            # Print any script blocks to check for syntax errors or weird rendering
            import re
            scripts = re.findall(r'<script>(.*?)</script>', html, re.DOTALL)
            for i, script in enumerate(scripts):
                print(f"--- Script {i} ---")
                print(script[:500] + "..." if len(script) > 500 else script)
                print("-------------")
        else:
            print("No students found.")
