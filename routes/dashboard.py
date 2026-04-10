from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import Course, TimetableHistory, Teacher, Subject, User
from app import db

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/dashboard')
@login_required
def dashboard():
    total_courses    = Course.query.count()
    total_teachers   = Teacher.query.count()
    total_subjects   = Subject.query.count()
    total_timetables = TimetableHistory.query.count()
    recent = TimetableHistory.query.order_by(
        TimetableHistory.created_at.desc()).limit(5).all()
    courses = Course.query.order_by(Course.name, Course.semester).all()
    users   = User.query.all() if current_user.role == 'admin' else []
    return render_template('dashboard.html',
                           total_courses=total_courses,
                           total_teachers=total_teachers,
                           total_subjects=total_subjects,
                           total_timetables=total_timetables,
                           recent=recent,
                           courses=courses,
                           users=users)

@dashboard_bp.route('/about')
def about():
    # Content moved to login page, redirecting for consistency
    return render_template('login.html')
