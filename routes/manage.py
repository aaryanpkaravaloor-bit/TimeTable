from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Course, Teacher, Subject
from app import db

manage_bp = Blueprint('manage', __name__)

# --- Classes (Courses) ---
@manage_bp.route('/manage/classes', methods=['GET', 'POST'])
@login_required
def classes():
    if request.method == 'POST':
        name = request.form.get('name')
        semester = request.form.get('semester', type=int)
        code = request.form.get('code')
        if name and semester and code:
            new_course = Course(name=name, semester=semester, code=code)
            db.session.add(new_course)
            db.session.commit()
            flash(f'Class {code} added successfully!', 'success')
        return redirect(url_for('manage.classes'))
    
    courses = Course.query.order_by(Course.name, Course.semester).all()
    return render_template('manage_classes.html', courses=courses)

@manage_bp.route('/manage/classes/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_class(id):
    course = Course.query.get_or_404(id)
    if request.method == 'POST':
        course.name = request.form.get('name')
        course.semester = request.form.get('semester', type=int)
        course.code = request.form.get('code')
        db.session.commit()
        flash(f'Class {course.code} updated successfully!', 'success')
        return redirect(url_for('manage.classes'))
    
    courses = Course.query.order_by(Course.name, Course.semester).all()
    return render_template('manage_classes.html', courses=courses, edit_course=course)

# --- Teachers ---
@manage_bp.route('/manage/teachers', methods=['GET', 'POST'])
@login_required
def teachers():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        dept = request.form.get('dept')
        if name:
            new_teacher = Teacher(name=name, email=email, department=dept)
            db.session.add(new_teacher)
            db.session.commit()
            flash(f'Teacher {name} added successfully!', 'success')
        return redirect(url_for('manage.teachers'))
    
    teachers = Teacher.query.order_by(Teacher.name).all()
    return render_template('manage_teachers.html', teachers=teachers)

@manage_bp.route('/manage/teachers/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_teacher(id):
    teacher = Teacher.query.get_or_404(id)
    if request.method == 'POST':
        teacher.name = request.form.get('name')
        teacher.email = request.form.get('email')
        teacher.department = request.form.get('dept')
        db.session.commit()
        flash(f'Teacher {teacher.name} updated successfully!', 'success')
        return redirect(url_for('manage.teachers'))
    
    teachers = Teacher.query.order_by(Teacher.name).all()
    return render_template('manage_teachers.html', teachers=teachers, edit_teacher=teacher)

# --- Subjects ---
@manage_bp.route('/manage/subjects', methods=['GET', 'POST'])
@login_required
def subjects():
    if request.method == 'POST':
        name = request.form.get('name')
        code = request.form.get('code')
        t_id = request.form.get('teacher_id', type=int)
        c_id = request.form.get('course_id', type=int)
        hrs  = request.form.get('hours', type=int, default=5)
        stype= request.form.get('subject_type', 'theory')
        if name and t_id and c_id:
            new_subject = Subject(name=name, code=code, teacher_id=t_id, course_id=c_id,
                                  hours_per_week=hrs, subject_type=stype)
            db.session.add(new_subject)
            db.session.commit()
            flash(f'Subject {name} added successfully!', 'success')
        return redirect(url_for('manage.subjects'))
    
    subjects = Subject.query.all()
    teachers = Teacher.query.order_by(Teacher.name).all()
    courses = Course.query.order_by(Course.name, Course.semester).all()
    return render_template('manage_subjects.html', subjects=subjects, teachers=teachers, courses=courses)

@manage_bp.route('/manage/subjects/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_subject(id):
    subject = Subject.query.get_or_404(id)
    if request.method == 'POST':
        subject.name = request.form.get('name')
        subject.code = request.form.get('code')
        subject.teacher_id = request.form.get('teacher_id', type=int)
        subject.course_id = request.form.get('course_id', type=int)
        subject.hours_per_week = request.form.get('hours', type=int)
        subject.subject_type = request.form.get('subject_type', 'theory')
        db.session.commit()
        flash(f'Subject {subject.name} updated successfully!', 'success')
        return redirect(url_for('manage.subjects'))
    
    subjects = Subject.query.all()
    teachers = Teacher.query.order_by(Teacher.name).all()
    courses = Course.query.order_by(Course.name, Course.semester).all()
    return render_template('manage_subjects.html', subjects=subjects, teachers=teachers, courses=courses, edit_subject=subject)
