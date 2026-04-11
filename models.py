from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import json


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='teacher')  # 'admin' or 'teacher'
    full_name = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class Course(db.Model):
    __tablename__ = 'courses'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # e.g. "Civil Engineering"
    semester = db.Column(db.Integer, nullable=False)   # 1 to 6
    code = db.Column(db.String(20))                    # e.g. "CE-S1"
    subjects = db.relationship('Subject', backref='course', lazy=True)
    timetable_entries = db.relationship('TimetableEntry', backref='course', lazy=True)

    @property
    def display_name(self):
        return f"{self.name} – Sem {self.semester}"

    def __repr__(self):
        return f'<Course {self.display_name}>'


class Teacher(db.Model):
    __tablename__ = 'teachers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120))
    department = db.Column(db.String(100))
    subjects = db.relationship('Subject', backref='teacher', lazy=True)

    def __repr__(self):
        return f'<Teacher {self.name}>'


class Subject(db.Model):
    __tablename__ = 'subjects'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    code = db.Column(db.String(20))
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    hours_per_week = db.Column(db.Integer, default=5)  # how many slots/week
    subject_type = db.Column(db.String(20), default='theory')  # 'theory', 'lab', 'workshop'
    timetable_entries = db.relationship('TimetableEntry', backref='subject', lazy=True)

    def __repr__(self):
        return f'<Subject {self.name}>'


class TimetableEntry(db.Model):
    __tablename__ = 'timetable_entries'
    id = db.Column(db.Integer, primary_key=True)
    history_id = db.Column(db.Integer, db.ForeignKey('timetable_history.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    day = db.Column(db.String(20), nullable=False)     # 'Monday', 'Tuesday', etc.
    slot = db.Column(db.Integer, nullable=False)        # 1-8
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id'), nullable=True) # Override
    is_break = db.Column(db.Boolean, default=False)
    break_label = db.Column(db.String(30))             # 'Short Break' or 'Lunch Break'
    is_lab_block = db.Column(db.Boolean, default=False)  # True for lab/workshop slot blocks
    lab_block_position = db.Column(db.Integer, default=0)  # 1=first, 2=middle, 3=last in block

    teacher = db.relationship('Teacher', lazy=True)

    def __repr__(self):
        return f'<TimetableEntry {self.day} slot {self.slot}>'


class TimetableHistory(db.Model):
    __tablename__ = 'timetable_history'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    is_single_day = db.Column(db.Boolean, default=False)
    single_day_name = db.Column(db.String(20))         # if single-day, which day
    entries = db.relationship('TimetableEntry', backref='history', lazy=True,
                              cascade='all, delete-orphan')
    creator = db.relationship('User', foreign_keys=[created_by])
    course = db.relationship('Course', foreign_keys=[course_id])

    def __repr__(self):
        return f'<TimetableHistory {self.name}>'

class Message(db.Model):
    __tablename__ = 'messages'
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    is_read = db.Column(db.Boolean, default=False)
    
    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_messages')
    receiver = db.relationship('User', foreign_keys=[receiver_id], backref='received_messages')

    def __repr__(self):
        return f'<Message {self.id}>'

