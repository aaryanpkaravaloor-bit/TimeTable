"""
Database initialization + seed data for UKF Polytechnic College
Run: python db_init.py
"""

from app import create_app, db
from models import User, Course, Teacher, Subject

def init_db():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        # ── Admin User ────────────────────────────────────────────────
        admin = User(username='admin', email='admin@ukf.edu.in',
                     full_name='Admin UKF', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)

        # ── Teacher Users ─────────────────────────────────────────────
        teacher_user = User(username='teacher', email='teacher@ukf.edu.in',
                            full_name='Sample Teacher', role='teacher')
        teacher_user.set_password('teacher123')
        db.session.add(teacher_user)

        # ── Courses (3 programmes × 6 semesters = 18 classes) ─────────
        courses_data = [
            ('Civil Engineering',        1, 'CE-S1'),
            ('Civil Engineering',        2, 'CE-S2'),
            ('Civil Engineering',        3, 'CE-S3'),
            ('Civil Engineering',        4, 'CE-S4'),
            ('Civil Engineering',        5, 'CE-S5'),
            ('Civil Engineering',        6, 'CE-S6'),
            ('Renewable Energy',   1, 'RE-S1'),
            ('Renewable Energy',   2, 'RE-S2'),
            ('Renewable Energy',   3, 'RE-S3'),
            ('Renewable Energy',   4, 'RE-S4'),
            ('Renewable Energy',   5, 'RE-S5'),
            ('Renewable Energy',   6, 'RE-S6'),
            ('Robotic Process Automation',     1, 'RPA-S1'),
            ('Robotic Process Automation',     2, 'RPA-S2'),
            ('Robotic Process Automation',     3, 'RPA-S3'),
            ('Robotic Process Automation',     4, 'RPA-S4'),
            ('Robotic Process Automation',     5, 'RPA-S5'),
            ('Robotic Process Automation',     6, 'RPA-S6'),
        ]
        courses = []
        for name, sem, code in courses_data:
            c = Course(name=name, semester=sem, code=code)
            db.session.add(c)
            courses.append(c)

        # ── Teachers ──────────────────────────────────────────────────
        teachers_data = [
            ('Mr. Rajan K',       'rajan@ukf.edu.in',     'Civil'),
            ('Ms. Priya S',       'priya@ukf.edu.in',     'Civil'),
            ('Mr. Anilkumar T',   'anil@ukf.edu.in',      'Mechanical'),
            ('Ms. Deepa M',       'deepa@ukf.edu.in',     'Mechanical'),
            ('Mr. Suresh P',      'suresh@ukf.edu.in',    'Computer'),
            ('Ms. Lekha R',       'lekha@ukf.edu.in',     'Computer'),
            ('Mr. Vinod N',       'vinod@ukf.edu.in',     'Mathematics'),
            ('Ms. Divya L',       'divya@ukf.edu.in',    'Chemistry'),
            ('Mr. Jojo J',        'jojo@ukf.edu.in',      'Physics'),
            ('Mr. Hridai Kishore',  'hridai@ukf.edu.in',      'English'),
            ('Ms. Asha PM',       'asha@ukf.edu.in',      'Mechanical'),
            ('Ms. Divya B',       'divya@ukf.edu.in',     'Computer'),
        ]
        teachers = []
        for name, email, dept in teachers_data:
            t = Teacher(name=name, email=email, department=dept)
            db.session.add(t)
            teachers.append(t)

        db.session.flush()  # get IDs

        # ── Helper to build subject list ───────────────────────────────
        def S(name, code, tid, hrs=5, stype='theory'):
            return (name, code, tid, hrs, stype)

        # Civil Sem 1
        civil_s1 = [
            S('Engineering Drawing',     'ED101',  teachers[0].id, 5),
            S('Building Materials',      'BM101',  teachers[1].id, 5),
            S('Engineering Mathematics', 'MA101',  teachers[6].id, 5),
            S('Engineering Physics',     'PH101',  teachers[7].id, 4),
            S('Communication Skills',    'EN101',  teachers[9].id, 4),
            S('Civil Drawing Lab',       'CDL101', teachers[0].id, 3, 'lab'),
        ]
        # Civil Sem 2
        civil_s2 = [
            S('Surveying',               'SU201',  teachers[0].id, 5),
            S('Structural Analysis',     'SA201',  teachers[1].id, 5),
            S('Fluid Mechanics',         'FM201',  teachers[6].id, 5),
            S('Soil Mechanics',          'SM201',  teachers[7].id, 4),
            S('Communication Skills',    'EN201',  teachers[9].id, 4),
            S('Surveying Field Work',    'SFW201', teachers[0].id, 3, 'workshop'),
        ]
        # Civil Sem 3
        civil_s3 = [
            S('RCC Design',              'RC301',  teachers[0].id, 5),
            S('Transportation Eng',      'TE301',  teachers[1].id, 5),
            S('Water Supply Eng',        'WS301',  teachers[6].id, 5),
            S('Project Management',      'PM301',  teachers[7].id, 4),
            S('Environmental Eng',       'EE301',  teachers[9].id, 4),
            S('RCC Lab',                 'RCL301', teachers[1].id, 3, 'lab'),
        ]
        # Civil Sem 4
        civil_s4 = [
            S('Advanced Surveying',      'AS401',  teachers[0].id, 5),
            S('Construction Mgmt',       'CM401',  teachers[1].id, 5),
            S('Estimation & Costing',    'EC401',  teachers[6].id, 5),
            S('Hydraulics',              'HY401',  teachers[7].id, 4),
            S('Professional Ethics',     'PE401',  teachers[9].id, 4),
            S('CAD Workshop',            'CAW401', teachers[0].id, 3, 'workshop'),
        ]
        # Civil Sem 5
        civil_s5 = [
            S('Bridge Engineering',      'BE501',  teachers[0].id, 5),
            S('Geotechnical Eng',        'GE501',  teachers[1].id, 5),
            S('Town Planning',           'TP501',  teachers[6].id, 5),
            S('Roads & Airports',        'RA501',  teachers[7].id, 4),
            S('Elective I',              'EL501',  teachers[9].id, 4),
            S('Geo-Tech Lab',            'GTL501', teachers[1].id, 3, 'lab'),
        ]
        # Civil Sem 6
        civil_s6 = [
            S('Project Work',            'PW601',  teachers[8].id, 5),
            S('Industrial Training',     'IT601',  teachers[0].id, 5),
            S('Seminar',                 'SE601',  teachers[1].id, 4),
            S('Elective II',             'EL601',  teachers[6].id, 4),
            S('Final Lab',               'FL601',  teachers[0].id, 3, 'lab'),
        ]

        # Mechanical Sem 1
        mech_s1 = [
            S('Engineering Drawing',     'ED101M', teachers[2].id, 5),
            S('Workshop Technology',     'WT101',  teachers[3].id, 5),
            S('Engineering Mathematics', 'MA101M', teachers[6].id, 5),
            S('Engineering Physics',     'PH101M', teachers[7].id, 4),
            S('Communication Skills',    'EN101M', teachers[9].id, 4),
            S('Workshop Practice',       'WPR101', teachers[3].id, 3, 'workshop'),
        ]
        # Mechanical Sem 2
        mech_s2 = [
            S('Thermodynamics',          'TH201',  teachers[2].id, 5),
            S('Machine Design',          'MD201',  teachers[3].id, 5),
            S('Fluid Mechanics',         'FM201M', teachers[6].id, 5),
            S('Manufacturing Process',   'MP201',  teachers[10].id, 4),
            S('Metrology',               'ME201',  teachers[3].id, 4),
            S('Machines Lab',            'ML201',  teachers[2].id, 3, 'lab'),
        ]
        # Mechanical Sem 3
        mech_s3 = [
            S('IC Engines',              'IC301',  teachers[2].id, 5),
            S('Theory of Machines',      'TM301',  teachers[3].id, 5),
            S('Industrial Management',   'IM301',  teachers[10].id, 5),
            S('Refrigeration & AC',      'RA301',  teachers[6].id, 4),
            S('Quality Control',         'QC301',  teachers[3].id, 4),
            S('Engine Lab',              'EGL301', teachers[2].id, 3, 'lab'),
        ]
        # Mechanical Sem 4-6 abbreviated
        mech_s4 = [
            S('CAD/CAM',                 'CC401',  teachers[10].id, 5),
            S('Power Plant Eng',         'PP401',  teachers[2].id, 5),
            S('CNC Technology',          'CN401',  teachers[3].id, 5),
            S('Automobile Eng',          'AE401',  teachers[10].id, 4),
            S('Elective I',              'EL401',  teachers[6].id, 4),
            S('CNC Lab',                 'CNL401', teachers[3].id, 3, 'lab'),
        ]
        mech_s5 = [
            S('Advanced Manufacturing',  'AM501',  teachers[2].id, 5),
            S('Robotics',                'RB501',  teachers[3].id, 5),
            S('Production Planning',     'PP501',  teachers[10].id, 5),
            S('Elective II',             'EL501M', teachers[6].id, 4),
            S('Industrial Project',      'IP501',  teachers[8].id, 4),
            S('Robotics Lab',            'RBL501', teachers[3].id, 3, 'lab'),
        ]
        mech_s6 = [
            S('Project Work',            'PW601M', teachers[8].id, 5),
            S('Industrial Training',     'IT601M', teachers[2].id, 5),
            S('Seminar',                 'SE601M', teachers[3].id, 4),
            S('Elective III',            'EL601M', teachers[6].id, 4),
            S('Final Workshop',          'FW601',  teachers[2].id, 3, 'workshop'),
        ]

        # Computer Sem 1
        comp_s1 = [
            S('Programming in C',        'PC101',  teachers[4].id, 5),
            S('Digital Electronics',     'DE101',  teachers[5].id, 5),
            S('Engineering Mathematics', 'MA101C', teachers[6].id, 5),
            S('Engineering Physics',     'PH101C', teachers[7].id, 4),
            S('Communication Skills',    'EN101C', teachers[9].id, 4),
            S('C Programming Lab',       'CPL101', teachers[4].id, 3, 'lab'),
        ]
        # Computer Sem 2
        comp_s2 = [
            S('Object Oriented Prog',    'OO201',  teachers[4].id, 5),
            S('Database Management',     'DB201',  teachers[5].id, 5),
            S('Computer Networks',       'CN201',  teachers[11].id, 5),
            S('Operating Systems',       'OS201',  teachers[4].id, 4),
            S('Mathematics',             'MA201C', teachers[6].id, 4),
            S('DBMS Lab',                'DBL201', teachers[5].id, 3, 'lab'),
        ]
        # Computer Sem 3
        comp_s3 = [
            S('Web Technology',          'WT301',  teachers[11].id, 5),
            S('Software Engineering',    'SE301',  teachers[5].id, 5),
            S('Microprocessors',         'MP301C', teachers[11].id, 5),
            S('Data Structures',         'DS301',  teachers[4].id, 4),
            S('Elective I',              'EL301C', teachers[6].id, 4),
            S('Web Dev Lab',             'WDL301', teachers[11].id, 3, 'lab'),
        ]
        comp_s4 = [
            S('Artificial Intelligence', 'AI401',  teachers[4].id, 5),
            S('Cloud Computing',         'CC401C', teachers[5].id, 5),
            S('Cybersecurity',           'CS401',  teachers[11].id, 5),
            S('Mobile App Dev',          'MA401',  teachers[4].id, 4),
            S('Elective II',             'EL401C', teachers[6].id, 4),
            S('AI Lab',                  'AIL401', teachers[4].id, 3, 'lab'),
        ]
        comp_s5 = [
            S('Machine Learning',        'ML501',  teachers[5].id, 5),
            S('IoT Systems',             'IO501',  teachers[11].id, 5),
            S('Project Management',      'PM501C', teachers[9].id, 5),
            S('Elective III',            'EL501C', teachers[4].id, 4),
            S('Industrial Training',     'IT501',  teachers[8].id, 4),
            S('ML Lab',                  'MLL501', teachers[5].id, 3, 'lab'),
        ]
        comp_s6 = [
            S('Final Year Project',      'FP601',  teachers[8].id, 5),
            S('Seminar',                 'SE601C', teachers[4].id, 5),
            S('Elective IV',             'EL601C', teachers[6].id, 4),
            S('Open Source Dev',         'OSD601', teachers[11].id, 4),
            S('Project Lab',             'PRL601', teachers[5].id, 3, 'lab'),
        ]

        all_subject_groups = [
            (courses[0],  civil_s1),
            (courses[1],  civil_s2),
            (courses[2],  civil_s3),
            (courses[3],  civil_s4),
            (courses[4],  civil_s5),
            (courses[5],  civil_s6),
            (courses[6],  mech_s1),
            (courses[7],  mech_s2),
            (courses[8],  mech_s3),
            (courses[9],  mech_s4),
            (courses[10], mech_s5),
            (courses[11], mech_s6),
            (courses[12], comp_s1),
            (courses[13], comp_s2),
            (courses[14], comp_s3),
            (courses[15], comp_s4),
            (courses[16], comp_s5),
            (courses[17], comp_s6),
        ]

        for course, subj_list in all_subject_groups:
            for s_name, s_code, t_id, hrs, *stype_opt in subj_list:
                stype = stype_opt[0] if stype_opt else 'theory'
                subj = Subject(name=s_name, code=s_code, teacher_id=t_id,
                               course_id=course.id, hours_per_week=hrs,
                               subject_type=stype)
                db.session.add(subj)

        db.session.commit()
        print("[OK] Database initialized with UKF Polytechnic College data!")
        print("   18 Courses (3 programmes × 6 semesters)")
        print("   12 Teachers | Theory + Lab + Workshop subjects")
        print("   Admin login   -> username: admin    | password: admin123")
        print("   Teacher login -> username: teacher  | password: teacher123")


if __name__ == '__main__':
    init_db()
