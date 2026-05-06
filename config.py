import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))

# Explicitly load .env so DATABASE_URL is picked up for MySQL connection
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
