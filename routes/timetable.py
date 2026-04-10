from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Course, Subject, TimetableHistory, TimetableEntry
from app import db
from timetable_logic import generate_timetable, DAYS, SLOTS
from datetime import datetime

timetable_bp = Blueprint('timetable', __name__)


def _subjects_to_dicts(subjects):
    return [{'id': s.id, 'name': s.name, 'teacher_id': s.teacher_id,
             'hours_per_week': s.hours_per_week} for s in subjects]


@timetable_bp.route('/generate', methods=['GET', 'POST'])
@login_required
def generate():
    courses = Course.query.order_by(Course.name, Course.semester).all()
    if request.method == 'POST':
        course_ids = request.form.getlist('course_ids')
        if not course_ids:
            flash('Please select at least one class.', 'warning')
            return redirect(url_for('timetable.generate'))

        # 1. Gather busy slots from ALL OTHER classes (latest history only)
        # to prevent clashing with existing active timetables.
        existing_teacher_slots = {}
        target_course_ids = [int(cid) for cid in course_ids]
        
        all_courses = Course.query.all()
        for c in all_courses:
            if c.id in target_course_ids:
                continue
            
            latest = TimetableHistory.query.filter_by(course_id=c.id)\
                                           .order_by(TimetableHistory.created_at.desc()).first()
            if latest:
                for e in latest.entries:
                    if e.subject_id:
                        key = (e.day, e.slot)
                        if key not in existing_teacher_slots:
                            existing_teacher_slots[key] = set()
                        
                        # Use override teacher if exists, otherwise subject's default
                        tid = e.teacher_id or (e.subject.teacher_id if e.subject else None)
                        if tid:
                            existing_teacher_slots[key].add(tid)

        created_histories = []
        for cid in course_ids:
            course = Course.query.get(int(cid))
            if not course:
                continue
            subjects_list = _subjects_to_dicts(
                Subject.query.filter_by(course_id=course.id).all())
            if not subjects_list:
                flash(f'No subjects found for {course.display_name}. Skipping.', 'warning')
                continue

            # Generate (this updates existing_teacher_slots for the next course in the loop)
            timetable_data, existing_teacher_slots = generate_timetable(
                subjects_list, existing_teacher_slots)

            tname = f"{course.display_name} – {datetime.now().strftime('%d %b %Y %H:%M')}"
            history = TimetableHistory(name=tname, course_id=course.id,
                                       created_by=current_user.id)
            db.session.add(history)
            db.session.flush()

            for (day, slot), subj in timetable_data.items():
                entry = TimetableEntry(history_id=history.id, course_id=course.id,
                                       day=day, slot=slot, subject_id=subj['id'])
                db.session.add(entry)
            created_histories.append(history)

        db.session.commit()
        if created_histories:
            flash(f'Timetable(s) generated successfully for institutional use!', 'success')
            return redirect(url_for('timetable.view_timetable', history_id=created_histories[0].id))
        return redirect(url_for('history.history'))

    return render_template('generate.html', courses=courses)


@timetable_bp.route('/timetable/<int:history_id>')
@login_required
def view_timetable(history_id):
    history = TimetableHistory.query.get_or_404(history_id)
    entries = TimetableEntry.query.filter_by(history_id=history_id).all()
    # Build grid {day: {slot: entry}}
    grid = {day: {} for day in DAYS}
    for e in entries:
        grid[e.day][e.slot] = e
    return render_template('view_timetable.html', history=history,
                           grid=grid, days=DAYS, slots=SLOTS)


@timetable_bp.route('/timetable/<int:history_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_timetable(history_id):
    from models import Teacher
    history = TimetableHistory.query.get_or_404(history_id)
    entries = TimetableEntry.query.filter_by(history_id=history_id).all()
    subjects = Subject.query.filter_by(course_id=history.course_id).all()
    all_teachers = Teacher.query.order_by(Teacher.name).all()
    
    # Build grid {day: {slot: entry}}
    grid = {day: {} for day in DAYS}
    for e in entries:
        grid[e.day][e.slot] = e

    if request.method == 'POST':
        for day in DAYS:
            for slot in SLOTS:
                subj_key = f"subject_{day}_{slot}"
                teach_key = f"teacher_{day}_{slot}"
                
                new_subj_id = request.form.get(subj_key)
                new_teach_id = request.form.get(teach_key)
                
                entry = grid.get(day, {}).get(slot)
                if entry:
                    if new_subj_id:
                        entry.subject_id = int(new_subj_id)
                    else:
                        entry.subject_id = None
                        
                    if new_teach_id:
                        entry.teacher_id = int(new_teach_id)
                    else:
                        entry.teacher_id = None
                        
        db.session.commit()
        flash('Timetable records updated successfully!', 'success')
        return redirect(url_for('timetable.view_timetable', history_id=history_id))

    return render_template('edit_timetable.html', history=history, grid=grid,
                           days=DAYS, slots=SLOTS, subjects=subjects, 
                           all_teachers=all_teachers)


@timetable_bp.route('/timetable/<int:history_id>/delete', methods=['POST'])
@login_required
def delete_timetable(history_id):
    if current_user.role != 'admin':
        flash('Only admins can delete timetables.', 'danger')
        return redirect(url_for('history.history'))
    history = TimetableHistory.query.get_or_404(history_id)
    db.session.delete(history)
    db.session.commit()
    flash('Timetable deleted.', 'info')
    return redirect(url_for('history.history'))


@timetable_bp.route('/timetable/<int:history_id>/pdf')
@login_required
def download_pdf(history_id):
    from pdf_generator import generate_pdf
    from flask import send_file
    import io
    history = TimetableHistory.query.get_or_404(history_id)
    entries = TimetableEntry.query.filter_by(history_id=history_id).all()
    grid = {day: {} for day in DAYS}
    for e in entries:
        grid[e.day][e.slot] = e
    pdf_bytes = generate_pdf(history, grid, DAYS, SLOTS)
    buf = io.BytesIO(pdf_bytes)
    buf.seek(0)
    safe_name = history.name.replace(' ', '_').replace('–', '-').replace('/', '-')[:50]
    return send_file(buf, as_attachment=True,
                     download_name=f"timetable_{safe_name}.pdf",
                     mimetype='application/pdf')
