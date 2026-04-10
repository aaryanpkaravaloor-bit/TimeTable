from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import TimetableHistory, Course
from app import db

history_bp = Blueprint('history', __name__)


@history_bp.route('/history')
@login_required
def history():
    course_id = request.args.get('course_id', type=int)
    query = TimetableHistory.query
    if course_id:
        query = query.filter_by(course_id=course_id)
    records = query.order_by(TimetableHistory.created_at.desc()).all()
    courses = Course.query.order_by(Course.name, Course.semester).all()
    return render_template('history.html', records=records,
                           courses=courses, selected_course=course_id)
