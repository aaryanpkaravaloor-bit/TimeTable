"""
PDF Generator using ReportLab for UKF Polytechnic College Timetables
"""
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import HRFlowable
import io
from datetime import datetime


SLOT_TIMES = {
    1: '9:00–9:45',
    2: '9:45–10:30',
    3: '10:45–11:30',
    4: '11:30–12:15',
    5: '1:00–1:45',
    6: '1:45–2:30',
    7: '2:40–3:27',
    8: '3:27–4:15',
}

BREAK_COLOR   = colors.HexColor('#FFE0B2')
LUNCH_COLOR   = colors.HexColor('#B3E5FC')
SUBJECT_COLOR = colors.HexColor('#E8F5E9')
HEADER_COLOR  = colors.HexColor('#1A237E')
DAY_COLOR     = colors.HexColor('#283593')


def generate_pdf(history, grid, days, slots):
    """
    history : TimetableHistory object
    grid    : {day: {slot: TimetableEntry}}
    days    : list of day names
    slots   : list of slot numbers
    Returns bytes of the PDF
    """
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4),
                            leftMargin=10*mm, rightMargin=10*mm,
                            topMargin=10*mm, bottomMargin=10*mm)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title', parent=styles['Title'],
                                  fontSize=16, textColor=colors.HexColor('#1A237E'),
                                  alignment=TA_CENTER, spaceAfter=2)
    sub_style = ParagraphStyle('Sub', parent=styles['Normal'],
                                fontSize=10, textColor=colors.grey,
                                alignment=TA_CENTER, spaceAfter=6)
    cell_style = ParagraphStyle('Cell', parent=styles['Normal'],
                                 fontSize=7, alignment=TA_CENTER, leading=10)

    elements = []
    elements.append(Paragraph("UKF Polytechnic College, Kollam", title_style))
    elements.append(Paragraph("Aranmula Road, Kollam", sub_style))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#1A237E')))
    elements.append(Spacer(1, 4*mm))

    tt_label = "Single-Day Timetable" if history.is_single_day else "Weekly Timetable"
    elements.append(Paragraph(f"{tt_label}: {history.name}", ParagraphStyle(
        'Name', parent=styles['Normal'], fontSize=11, textColor=colors.HexColor('#283593'),
        alignment=TA_CENTER, spaceAfter=4)))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
                               sub_style))
    elements.append(Spacer(1, 4*mm))

    # ── Table layout with breaks ─────────────────────────────────────
    # Columns: Slot/Time | Monday | Tuesday | ... | Friday
    col_header = ['Slot\nTime'] + days

    # Rows: slots 1-2, Break1, slots 3-4, Lunch, slots 5-6, Break2, slots 7-8
    row_defs = [
        ('slot', 1), ('slot', 2),
        ('break', 'Short Break', '10:30–10:45'),
        ('slot', 3), ('slot', 4),
        ('lunch', 'Lunch Break', '12:15–1:00'),
        ('slot', 5), ('slot', 6),
        ('break2', 'Short Break', '2:30–2:40'),
        ('slot', 7), ('slot', 8),
    ]

    table_data = [col_header]
    break_rows = []
    lunch_rows = []

    for row_idx, row_def in enumerate(row_defs, start=1):
        if row_def[0] == 'slot':
            s = row_def[1]
            row = [Paragraph(f"<b>S{s}</b>\n{SLOT_TIMES.get(s, '')}", cell_style)]
            for day in days:
                entry = grid.get(day, {}).get(s)
                if entry and entry.subject_id and entry.subject:
                    subj = entry.subject
                    # Use overridden teacher if exists, otherwise subject's default teacher
                    teacher_obj = entry.teacher if entry.teacher_id else subj.teacher
                    teacher_name = teacher_obj.name if teacher_obj else ''
                    text = f"<b>{subj.name}</b><br/><i>{teacher_name}</i>"
                else:
                    text = '—'
                row.append(Paragraph(text, cell_style))
            table_data.append(row)
        elif row_def[0] == 'break':
            cell = Paragraph(f"<b>{row_def[1]}</b><br/>{row_def[2]}", cell_style)
            table_data.append([cell] + [Paragraph('', cell_style)] * len(days))
            break_rows.append(row_idx)
        elif row_def[0] == 'lunch':
            cell = Paragraph(f"<b>{row_def[1]}</b><br/>{row_def[2]}", cell_style)
            table_data.append([cell] + [Paragraph('', cell_style)] * len(days))
            lunch_rows.append(row_idx)
        elif row_def[0] == 'break2':
            cell = Paragraph(f"<b>{row_def[1]}</b><br/>{row_def[2]}", cell_style)
            table_data.append([cell] + [Paragraph('', cell_style)] * len(days))
            break_rows.append(row_idx)

    # Column widths
    available_width = landscape(A4)[0] - 20*mm
    time_col = 22*mm
    day_col  = (available_width - time_col) / len(days)
    col_widths = [time_col] + [day_col] * len(days)

    t = Table(table_data, colWidths=col_widths, repeatRows=1)

    style_cmds = [
        # Header row
        ('BACKGROUND', (0, 0), (-1, 0), HEADER_COLOR),
        ('TEXTCOLOR',  (0, 0), (-1, 0), colors.white),
        ('FONTNAME',   (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE',   (0, 0), (-1, 0), 9),
        ('ALIGN',      (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN',     (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID',       (0, 0), (-1, -1), 0.5, colors.grey),
        # Subject cells background
        ('BACKGROUND', (0, 1), (-1, -1), SUBJECT_COLOR),
        # Time column
        ('BACKGROUND', (0, 1), (0, -1), DAY_COLOR),
        ('TEXTCOLOR',  (0, 1), (0, -1), colors.white),
        ('FONTNAME',   (0, 1), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE',   (0, 1), (0, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F1F8E9')]),
    ]

    for br in break_rows:
        style_cmds.append(('BACKGROUND', (0, br), (-1, br), BREAK_COLOR))
        style_cmds.append(('SPAN', (0, br), (-1, br)))
        style_cmds.append(('FONTNAME', (0, br), (-1, br), 'Helvetica-Bold'))
    for lr in lunch_rows:
        style_cmds.append(('BACKGROUND', (0, lr), (-1, lr), LUNCH_COLOR))
        style_cmds.append(('SPAN', (0, lr), (-1, lr)))
        style_cmds.append(('FONTNAME', (0, lr), (-1, lr), 'Helvetica-Bold'))

    t.setStyle(TableStyle(style_cmds))
    elements.append(t)

    elements.append(Spacer(1, 6*mm))
    elements.append(Paragraph("UKF Polytechnic College, Kollam | Aranmula Road | Ph: 0474-XXXXXXX",
                               ParagraphStyle('Footer', parent=styles['Normal'],
                                              fontSize=7, textColor=colors.grey,
                                              alignment=TA_CENTER)))

    doc.build(elements)
    return buf.getvalue()
