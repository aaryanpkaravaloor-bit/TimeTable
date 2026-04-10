from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Course, Subject, TimetableHistory, TimetableEntry
from app import db
from timetable_logic import generate_single_day_timetable, DAYS, SLOTS
from datetime import datetime

single_day_bp = Blueprint('single_day', __name__)


@single_day_bp.route('/single-day', methods=['GET', 'POST'])
@login_required
def single_day():
    courses = Course.query.order_by(Course.name, Course.semester).all()
    if request.method == 'POST':
        course_id = request.form.get('course_id', type=int)
        day_name  = request.form.get('day_name', '').strip()
        course = Course.query.get(course_id) if course_id else None
        if not course:
            flash('Please select a valid class.', 'warning')
            return redirect(url_for('single_day.single_day'))
        if day_name not in DAYS:
            flash('Please select a valid day.', 'warning')
            return redirect(url_for('single_day.single_day'))
        subjects_list = [
            {'id': s.id, 'name': s.name, 'teacher_id': s.teacher_id,
             'hours_per_week': s.hours_per_week}
            for s in Subject.query.filter_by(course_id=course.id).all()
        ]
        if not subjects_list:
            flash('No subjects for this class.', 'warning')
            return redirect(url_for('single_day.single_day'))

        # Gather busy slots from ALL OTHER histories/classes to prevent clash
        existing_teacher_slots = {}
        all_courses = Course.query.all()
        for c in all_courses:
            # We skip checked day entries for the CURRENT course if they exist
            # but we definitely check against ALL other courses
            latest = TimetableHistory.query.filter_by(course_id=c.id)\
                                           .order_by(TimetableHistory.created_at.desc()).first()
            if latest:
                for e in latest.entries:
                    if e.subject_id:
                        key = (e.day, e.slot)
                        if key not in existing_teacher_slots:
                            existing_teacher_slots[key] = set()
                        # Override or default
                        tid = e.teacher_id or (e.subject.teacher_id if e.subject else None)
                        if tid:
                            existing_teacher_slots[key].add(tid)

        timetable_data, _ = generate_single_day_timetable(subjects_list, day_name, existing_teacher_slots)

        tname = f"{course.display_name} – {day_name} – {datetime.now().strftime('%d %b %Y')}"
        history = TimetableHistory(name=tname, course_id=course.id,
                                   created_by=current_user.id,
                                   is_single_day=True, single_day_name=day_name)
        db.session.add(history)
        db.session.flush()

        for (day, slot), subj in timetable_data.items():
            entry = TimetableEntry(history_id=history.id, course_id=course.id,
                                   day=day, slot=slot, subject_id=subj['id'])
            db.session.add(entry)
        db.session.commit()
        flash(f'Single-day timetable for {day_name} generated!', 'success')
        return redirect(url_for('timetable.view_timetable', history_id=history.id))

    return render_template('single_day.html', courses=courses, days=DAYS)
