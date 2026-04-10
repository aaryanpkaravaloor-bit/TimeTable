"""
Timetable Generation Algorithm for UKF Polytechnic College
- 5 days (Mon–Fri)
- 8 subject slots per day (+ breaks inserted on display)
- Clash prevention: same teacher cannot be in two classes at same day+slot
- Subject distribution: respects hours_per_week
- Lab/Workshop subjects occupy 3 consecutive slots (slots 5,6,7 on one afternoon)
"""

import random

DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
SLOTS = list(range(1, 9))  # 1 to 8

# Slot structure for display (breaks are visual only, not stored as entries)
SLOT_STRUCTURE = [
    {'slot': 1, 'type': 'subject', 'time': '9:00 – 9:45'},
    {'slot': 2, 'type': 'subject', 'time': '9:45 – 10:30'},
    {'slot': 'break1', 'type': 'break', 'label': 'Short Break', 'time': '10:30 – 10:45'},
    {'slot': 3, 'type': 'subject', 'time': '10:45 – 11:30'},
    {'slot': 4, 'type': 'subject', 'time': '11:30 – 12:15'},
    {'slot': 'lunch', 'type': 'break', 'label': 'Lunch Break', 'time': '12:15 – 1:00'},
    {'slot': 5, 'type': 'subject', 'time': '1:00 – 1:45'},
    {'slot': 6, 'type': 'subject', 'time': '1:45 – 2:30'},
    {'slot': 'break2', 'type': 'break', 'label': 'Short Break', 'time': '2:30 – 2:40'},
    {'slot': 7, 'type': 'subject', 'time': '2:40 – 3:27'},
    {'slot': 8, 'type': 'subject', 'time': '3:27 – 4:15'},
]

# Lab/Workshop blocks use 3 consecutive afternoon slots
LAB_BLOCK_SLOTS = [5, 6, 7]  # These 3 slots form the lab block


def generate_timetable(subjects_list, existing_teacher_slots=None, days=None):
    """
    Generate a weekly timetable for ONE class.
    
    subjects_list: list of dicts {id, name, teacher_id, hours_per_week, subject_type}
    existing_teacher_slots: dict {(day, slot): set of teacher_ids already used across OTHER classes}
    days: list of day names to generate (default: all 5 days)
    
    Returns: dict { (day, slot): subject_dict }, updated existing_teacher_slots
    """
    if existing_teacher_slots is None:
        existing_teacher_slots = {}\
        
    if days is None:
        days = DAYS

    timetable = {}
    used_teacher_slots = dict(existing_teacher_slots)
    reserved_slots = set()  # (day, slot) pairs reserved for lab/workshop blocks

    # ── Step 1: Place Lab/Workshop blocks first ───────────────────────────────
    practical_subjects = [s for s in subjects_list if s.get('subject_type') in ('lab', 'workshop')]
    theory_subjects    = [s for s in subjects_list if s.get('subject_type', 'theory') == 'theory']

    days_copy = list(days)
    random.shuffle(days_copy)
    practical_day_pool = list(days_copy)  # rotate through days for each practical

    for subj in practical_subjects:
        placed = False
        for day in practical_day_pool:
            # Check if all 3 lab block slots are free for this teacher on this day
            tid = subj['teacher_id']
            block_free = all(
                tid not in used_teacher_slots.get((day, s), set()) and
                (day, s) not in reserved_slots
                for s in LAB_BLOCK_SLOTS
            )
            if block_free:
                for pos, s in enumerate(LAB_BLOCK_SLOTS, start=1):
                    key = (day, s)
                    timetable[key] = dict(subj, _lab_pos=pos)
                    if key not in used_teacher_slots:
                        used_teacher_slots[key] = set()
                    used_teacher_slots[key].add(tid)
                    reserved_slots.add(key)
                placed = True
                # Remove this day from pool so next practical goes on a different day
                practical_day_pool = [d for d in practical_day_pool if d != day]
                if not practical_day_pool:
                    practical_day_pool = list(days_copy)
                break

        if not placed:
            # Fallback: place on first available day ignoring day-rotation
            for day in days:
                tid = subj['teacher_id']
                block_free = all(
                    tid not in used_teacher_slots.get((day, s), set()) and
                    (day, s) not in reserved_slots
                    for s in LAB_BLOCK_SLOTS
                )
                if block_free:
                    for pos, s in enumerate(LAB_BLOCK_SLOTS, start=1):
                        key = (day, s)
                        timetable[key] = dict(subj, _lab_pos=pos)
                        if key not in used_teacher_slots:
                            used_teacher_slots[key] = set()
                        used_teacher_slots[key].add(tid)
                        reserved_slots.add(key)
                    break

    # ── Step 2: Fill remaining slots with theory subjects ────────────────────
    open_slots = [(day, slot) for day in days for slot in SLOTS if (day, slot) not in reserved_slots]

    # Build a pool of (subject) assignments respecting hours_per_week
    assignment_pool = []
    for subj in theory_subjects:
        hours = subj.get('hours_per_week', 5)
        assignment_pool.extend([subj] * hours)

    total_open = len(open_slots)
    while len(assignment_pool) < total_open:
        if not theory_subjects:
            break
        assignment_pool.append(random.choice(theory_subjects))
    assignment_pool = assignment_pool[:total_open]

    # Shuffle with retry logic (up to 200 attempts)
    MAX_ATTEMPTS = 200
    success = False
    for _ in range(MAX_ATTEMPTS):
        random.shuffle(assignment_pool)
        temp_timetable = {}
        temp_teacher_slots = dict(used_teacher_slots)
        used_subjects_in_day = {day: set() for day in days}

        # Track existing placements' subjects per day
        for (day, slot), subj in timetable.items():
            used_subjects_in_day[day].add(subj['id'])

        pool_copy = list(assignment_pool)
        ok = True

        for key in open_slots:
            day, slot = key
            placed = False
            tried = []
            for _ in range(len(pool_copy)):
                if not pool_copy:
                    ok = False
                    break
                candidate = pool_copy.pop(0)
                tid = candidate['teacher_id']

                teacher_busy  = tid in temp_teacher_slots.get(key, set())
                subj_repeat   = candidate['id'] in used_subjects_in_day[day]

                if not teacher_busy and not subj_repeat:
                    temp_timetable[key] = candidate
                    if key not in temp_teacher_slots:
                        temp_teacher_slots[key] = set()
                    temp_teacher_slots[key].add(tid)
                    used_subjects_in_day[day].add(candidate['id'])
                    placed = True
                    break
                else:
                    tried.append(candidate)

            pool_copy = tried + pool_copy
            if not placed:
                ok = False
                break

        if ok:
            timetable.update(temp_timetable)
            used_teacher_slots = temp_teacher_slots
            success = True
            break

    if not success:
        # Fallback: fill without strict clash checking
        random.shuffle(assignment_pool)
        for i, key in enumerate(open_slots):
            if assignment_pool:
                timetable[key] = assignment_pool[i % len(assignment_pool)]

    return timetable, used_teacher_slots


def generate_single_day_timetable(subjects_list, day_name, existing_teacher_slots=None):
    """Generate timetable for a single day only."""
    return generate_timetable(subjects_list, existing_teacher_slots, days=[day_name])


def get_slot_structure():
    return SLOT_STRUCTURE


def get_days():
    return DAYS


def get_slots():
    return SLOTS
