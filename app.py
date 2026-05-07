from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, Response, send_file
import sqlite3, secrets
from pathlib import Path
from datetime import datetime, timedelta
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.graphics.shapes import Drawing, String
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart

app = Flask(__name__)
app.secret_key = 'change-this-secret-key-before-real-use'
DB_PATH = Path('rafeeq_ershad.db')
COUNSELOR_USERNAME='morshed'; COUNSELOR_PASSWORD_HASH=generate_password_hash('Rafeeq123')
ADMIN_USERNAME='edara'; ADMIN_PASSWORD_HASH=generate_password_hash('Admin123')
VALID_TEACHER_IDS={'0001':'Teacher 0001'}
CASE_TYPES=['Academic','Family','Social','Behavioral','Psychological','Follow-up','Other']
CASE_STATUSES=['New','In Review','Following Up','Resolved']
APPOINTMENT_STATUSES=['Requested','Accepted','Rejected','Completed']
DAYS=['Sunday','Monday','Tuesday','Wednesday','Thursday']
PERIODS=['Class 1','Class 2','Class 3','Short Break','Class 4','Prayer Break','Class 5','Class 6','Class 7','Class 8']

def conn():
    c=sqlite3.connect(DB_PATH); c.row_factory=sqlite3.Row; return c

def now(): return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
def new_case_id(): return 'RFQ-'+secrets.token_hex(3).upper()

def init_db():
    c=conn()
    c.execute("CREATE TABLE IF NOT EXISTS cases(id INTEGER PRIMARY KEY AUTOINCREMENT,case_id TEXT UNIQUE NOT NULL,student_name TEXT DEFAULT '',title TEXT NOT NULL,description TEXT NOT NULL,case_type TEXT DEFAULT 'Other',status TEXT DEFAULT 'New',is_private INTEGER DEFAULT 1,counselor_note TEXT DEFAULT '',created_at TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY AUTOINCREMENT,case_id TEXT NOT NULL,sender TEXT NOT NULL,message TEXT NOT NULL,created_at TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS schedule(id INTEGER PRIMARY KEY AUTOINCREMENT,day_name TEXT NOT NULL,period_name TEXT NOT NULL,slot_status TEXT DEFAULT 'free',note TEXT DEFAULT '',UNIQUE(day_name,period_name))")
    c.execute("CREATE TABLE IF NOT EXISTS appointments(id INTEGER PRIMARY KEY AUTOINCREMENT,case_id TEXT DEFAULT '',student_name TEXT DEFAULT '',day_name TEXT NOT NULL,period_name TEXT NOT NULL,reason TEXT DEFAULT '',status TEXT DEFAULT 'Requested',counselor_note TEXT DEFAULT '',created_at TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS feedback(id INTEGER PRIMARY KEY AUTOINCREMENT,case_id TEXT NOT NULL,rating INTEGER NOT NULL,helped TEXT NOT NULL,comment TEXT DEFAULT '',created_at TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS teacher_referrals(id INTEGER PRIMARY KEY AUTOINCREMENT,teacher_id TEXT NOT NULL,student_name TEXT DEFAULT '',title TEXT NOT NULL,description TEXT NOT NULL,case_type TEXT DEFAULT 'Other',urgency TEXT DEFAULT 'Normal',is_private INTEGER DEFAULT 1,status TEXT DEFAULT 'New',counselor_note TEXT DEFAULT '',created_at TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS solutions(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,case_type TEXT DEFAULT 'Other',content TEXT NOT NULL,source_note TEXT DEFAULT '',created_at TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS activities(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,activity_date TEXT NOT NULL,target_group TEXT NOT NULL,topic TEXT NOT NULL,status TEXT DEFAULT 'Planned',description TEXT DEFAULT '',created_at TEXT NOT NULL)")
    for d in DAYS:
        for p in PERIODS:
            c.execute('INSERT OR IGNORE INTO schedule(day_name,period_name,slot_status,note) VALUES(?,?,?,?)',(d,p,'busy' if 'Break' in p else 'free',''))
    c.commit(); c.close()

def counselor_required(f):
    @wraps(f)
    def wrap(*a,**k):
        if session.get('role')!='counselor': flash('Counselor login required.','warning'); return redirect(url_for('login'))
        return f(*a,**k)
    return wrap

def admin_required(f):
    @wraps(f)
    def wrap(*a,**k):
        if session.get('role')!='admin': flash('Administration login required.','warning'); return redirect(url_for('login'))
        return f(*a,**k)
    return wrap

@app.route('/')
def home(): return render_template('index.html')

@app.route('/student/request',methods=['GET','POST'])
def student_request():
    if request.method=='POST':
        student_name=request.form.get('student_name','').strip(); title=request.form.get('title','').strip(); desc=request.form.get('description','').strip()
        if not title or not desc: flash('Please fill in title and description.','danger'); return redirect(url_for('student_request'))
        cid=new_case_id(); c=conn()
        c.execute('INSERT INTO cases(case_id,student_name,title,description,created_at) VALUES(?,?,?,?,?)',(cid,student_name,title,desc,now()))
        c.execute('INSERT INTO messages(case_id,sender,message,created_at) VALUES(?,?,?,?)',(cid,'student',desc,now()))
        c.commit(); c.close(); return render_template('case_created.html',case_id=cid)
    return render_template('student_request.html')

@app.route('/chat',methods=['GET','POST'])
def chat_entry():
    if request.method=='POST': return redirect(url_for('case_chat',case_id=request.form.get('case_id','').strip().upper()))
    return render_template('chat_entry.html')

@app.route('/chat/<case_id>',methods=['GET','POST'])
def case_chat(case_id):
    case_id=case_id.upper().strip(); c=conn(); case=c.execute('SELECT * FROM cases WHERE case_id=?',(case_id,)).fetchone()
    if not case: c.close(); flash('Case ID not found.','danger'); return redirect(url_for('chat_entry'))
    if request.method=='POST':
        msg=request.form.get('message','').strip(); sender='counselor' if session.get('role')=='counselor' else 'student'
        if msg: c.execute('INSERT INTO messages(case_id,sender,message,created_at) VALUES(?,?,?,?)',(case_id,sender,msg,now())); c.commit()
        c.close(); return redirect(url_for('case_chat',case_id=case_id))
    msgs=c.execute('SELECT * FROM messages WHERE case_id=? ORDER BY id',(case_id,)).fetchall(); c.close()
    return render_template('case_chat.html',case=case,messages=msgs)

@app.route('/appointments',methods=['GET','POST'])
def appointments():
    c=conn()
    if request.method=='POST':
        slot_id=request.form.get('slot_id',''); slot=c.execute('SELECT * FROM schedule WHERE id=?',(slot_id,)).fetchone()
        if not slot or slot['slot_status']=='busy': c.close(); flash('Choose a free or maybe slot.','danger'); return redirect(url_for('appointments'))
        c.execute('INSERT INTO appointments(case_id,student_name,day_name,period_name,reason,created_at) VALUES(?,?,?,?,?,?)',(request.form.get('case_id','').strip().upper(),request.form.get('student_name','').strip(),slot['day_name'],slot['period_name'],request.form.get('reason','').strip(),now()))
        c.commit(); c.close(); flash('Appointment requested.','success'); return redirect(url_for('appointments'))
    slots=c.execute('SELECT * FROM schedule ORDER BY id').fetchall(); c.close(); return render_template('appointments.html',slots=slots,days=DAYS,periods=PERIODS)

@app.route('/feedback',methods=['GET','POST'])
def feedback():
    if request.method=='POST':
        cid=request.form.get('case_id','').strip().upper(); helped=request.form.get('helped','').strip(); rating=int(request.form.get('rating','5'))
        if not cid or not helped: flash('Please fill in the case ID and feedback.','danger'); return redirect(url_for('feedback'))
        c=conn(); c.execute('INSERT INTO feedback(case_id,rating,helped,comment,created_at) VALUES(?,?,?,?,?)',(cid,max(1,min(5,rating)),helped,request.form.get('comment','').strip(),now())); c.commit(); c.close()
        flash('Feedback sent.','success'); return redirect(url_for('home'))
    return render_template('feedback.html')

@app.route('/teacher/referral',methods=['GET','POST'])
def teacher_referral():
    if request.method=='POST':
        tid=request.form.get('teacher_id','').strip()
        if tid not in VALID_TEACHER_IDS: flash('Invalid teacher ID.','danger'); return redirect(url_for('teacher_referral'))
        title=request.form.get('title','').strip(); desc=request.form.get('description','').strip()
        if not title or not desc: flash('Please fill in title and description.','danger'); return redirect(url_for('teacher_referral'))
        c=conn(); c.execute('INSERT INTO teacher_referrals(teacher_id,student_name,title,description,case_type,urgency,is_private,created_at) VALUES(?,?,?,?,?,?,?,?)',(tid,request.form.get('student_name','').strip(),title,desc,request.form.get('case_type','Other'),request.form.get('urgency','Normal'),1 if request.form.get('is_private')=='on' else 0,now()))
        c.commit(); c.close(); flash('Teacher referral sent.','success'); return redirect(url_for('home'))
    return render_template('teacher_referral.html',case_types=CASE_TYPES)

@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        role=request.form.get('role'); u=request.form.get('username','').strip(); p=request.form.get('password','')
        if role=='counselor' and u==COUNSELOR_USERNAME and check_password_hash(COUNSELOR_PASSWORD_HASH,p): session['role']='counselor'; return redirect(url_for('counselor_dashboard'))
        if role=='admin' and u==ADMIN_USERNAME and check_password_hash(ADMIN_PASSWORD_HASH,p): session['role']='admin'; return redirect(url_for('admin_dashboard'))
        flash('Wrong login details.','danger'); return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout(): session.clear(); flash('Logged out.','info'); return redirect(url_for('home'))

@app.route('/counselor')
@counselor_required
def counselor_dashboard():
    c=conn(); cases=c.execute('SELECT * FROM cases ORDER BY id DESC').fetchall(); refs=c.execute('SELECT * FROM teacher_referrals ORDER BY id DESC').fetchall(); appts=c.execute('SELECT * FROM appointments ORDER BY id DESC').fetchall(); fbs=c.execute('SELECT * FROM feedback ORDER BY id DESC LIMIT 8').fetchall()
    stats=dict(total_cases=c.execute('SELECT COUNT(*) FROM cases').fetchone()[0],total_appts=c.execute('SELECT COUNT(*) FROM appointments').fetchone()[0],total_referrals=c.execute('SELECT COUNT(*) FROM teacher_referrals').fetchone()[0],private_cases=c.execute('SELECT COUNT(*) FROM cases WHERE is_private=1').fetchone()[0])
    c.close(); return render_template('counselor_dashboard.html',cases=cases,refs=refs,appts=appts,fbs=fbs,stats=stats,case_types=CASE_TYPES,statuses=CASE_STATUSES,appt_statuses=APPOINTMENT_STATUSES)

@app.route('/counselor/case/<case_id>/update',methods=['POST'])
@counselor_required
def update_case(case_id):
    c=conn(); c.execute('UPDATE cases SET case_type=?,status=?,counselor_note=?,is_private=? WHERE case_id=?',(request.form.get('case_type','Other'),request.form.get('status','New'),request.form.get('counselor_note','').strip(),1 if request.form.get('is_private')=='on' else 0,case_id)); c.commit(); c.close(); return redirect(url_for('counselor_dashboard'))

@app.route('/counselor/referral/<int:rid>/update',methods=['POST'])
@counselor_required
def update_referral(rid):
    c=conn(); c.execute('UPDATE teacher_referrals SET status=?,counselor_note=?,is_private=? WHERE id=?',(request.form.get('status','New'),request.form.get('counselor_note','').strip(),1 if request.form.get('is_private')=='on' else 0,rid)); c.commit(); c.close(); return redirect(url_for('counselor_dashboard'))

@app.route('/counselor/appointment/<int:aid>/update',methods=['POST'])
@counselor_required
def update_appointment(aid):
    c=conn(); c.execute('UPDATE appointments SET status=?,counselor_note=? WHERE id=?',(request.form.get('status','Requested'),request.form.get('counselor_note','').strip(),aid)); c.commit(); c.close(); return redirect(url_for('counselor_dashboard'))

@app.route('/schedule',methods=['GET','POST'])
@counselor_required
def schedule_editor():
    c=conn()
    if request.method=='POST':
        for k,v in request.form.items():
            if k.startswith('status_'):
                sid=k.replace('status_',''); c.execute('UPDATE schedule SET slot_status=?,note=? WHERE id=?',(v,request.form.get('note_'+sid,''),sid))
        c.commit(); c.close(); flash('Schedule updated.','success'); return redirect(url_for('schedule_editor'))
    slots=c.execute('SELECT * FROM schedule ORDER BY id').fetchall(); c.close(); return render_template('schedule_editor.html',slots=slots,days=DAYS,periods=PERIODS)

@app.route('/solutions',methods=['GET','POST'])
@counselor_required
def solutions():
    c=conn()
    if request.method=='POST':
        title=request.form.get('title','').strip(); content=request.form.get('content','').strip()
        if title and content: c.execute('INSERT INTO solutions(title,case_type,content,source_note,created_at) VALUES(?,?,?,?,?)',(title,request.form.get('case_type','Other'),content,request.form.get('source_note','').strip(),now())); c.commit()
    rows=c.execute('SELECT * FROM solutions ORDER BY id DESC').fetchall(); c.close(); return render_template('solutions.html',rows=rows,case_types=CASE_TYPES)

@app.route('/activities',methods=['GET','POST'])
@counselor_required
def activities():
    c=conn()
    if request.method=='POST':
        title=request.form.get('title','').strip(); date=request.form.get('activity_date',''); group=request.form.get('target_group','').strip(); topic=request.form.get('topic','').strip()
        if title and date and group and topic: c.execute('INSERT INTO activities(title,activity_date,target_group,topic,status,description,created_at) VALUES(?,?,?,?,?,?,?)',(title,date,group,topic,request.form.get('status','Planned'),request.form.get('description','').strip(),now())); c.commit()
    rows=c.execute('SELECT * FROM activities ORDER BY activity_date DESC').fetchall(); c.close(); return render_template('activities.html',rows=rows)

@app.route('/admin')
@admin_required
def admin_dashboard():
    c=conn(); cases=c.execute('SELECT case_id,title,case_type,status,created_at FROM cases WHERE is_private=0 ORDER BY id DESC').fetchall(); refs=c.execute('SELECT id,title,case_type,urgency,status,created_at FROM teacher_referrals WHERE is_private=0 ORDER BY id DESC').fetchall(); acts=c.execute('SELECT * FROM activities ORDER BY activity_date DESC').fetchall()
    stats=dict(visible_cases=c.execute('SELECT COUNT(*) FROM cases WHERE is_private=0').fetchone()[0],hidden_cases=c.execute('SELECT COUNT(*) FROM cases WHERE is_private=1').fetchone()[0],visible_refs=c.execute('SELECT COUNT(*) FROM teacher_referrals WHERE is_private=0').fetchone()[0],activities=c.execute('SELECT COUNT(*) FROM activities').fetchone()[0])
    c.close(); return render_template('admin_dashboard.html',cases=cases,refs=refs,acts=acts,stats=stats)

@app.route('/admin/export')
@admin_required
def admin_export():
    c=conn(); cases=c.execute('SELECT case_id,title,case_type,status FROM cases WHERE is_private=0').fetchall(); refs=c.execute('SELECT title,case_type,urgency,status FROM teacher_referrals WHERE is_private=0').fetchall(); acts=c.execute('SELECT title,activity_date,target_group,topic,status FROM activities').fetchall(); c.close()
    lines=['Rafeeq Administration Safe Report','================================',f'Generated: {now()}','','Visible cases:']
    lines += [f"- {r['case_id']} | {r['title']} | {r['case_type']} | {r['status']}" for r in cases] or ['- None']
    lines += ['','Visible teacher referrals:'] + ([f"- {r['title']} | {r['case_type']} | {r['urgency']} | {r['status']}" for r in refs] or ['- None'])
    lines += ['','Guidance activities:'] + ([f"- {r['title']} | {r['activity_date']} | {r['target_group']} | {r['topic']} | {r['status']}" for r in acts] or ['- None'])
    return Response('\n'.join(lines),mimetype='text/plain',headers={'Content-Disposition':'attachment; filename=rafeeq_admin_safe_report.txt'})

@app.route('/analytics')
def analytics():
    if session.get('role') not in ['counselor','admin']: return jsonify({}),403
    where='WHERE is_private=0' if session.get('role')=='admin' else ''
    c=conn(); by_type=c.execute(f'SELECT case_type,COUNT(*) total FROM cases {where} GROUP BY case_type').fetchall(); by_status=c.execute(f'SELECT status,COUNT(*) total FROM cases {where} GROUP BY status').fetchall(); c.close()
    return jsonify({'types':{'labels':[r['case_type'] for r in by_type],'values':[r['total'] for r in by_type]},'statuses':{'labels':[r['status'] for r in by_status],'values':[r['total'] for r in by_status]}})



# ---------- PDF reports and archives ----------
RANGE_LABELS = {
    'today': 'Today',
    'week': 'Last 7 days',
    '2weeks': 'Last 14 days',
    'month': 'Last 30 days',
    'all': 'All records'
}


def range_start(range_key):
    today = datetime.now().date()
    if range_key == 'today':
        return today
    if range_key == 'week':
        return today - timedelta(days=7)
    if range_key == '2weeks':
        return today - timedelta(days=14)
    if range_key == 'month':
        return today - timedelta(days=30)
    return None


def range_filter_sql(column, range_key):
    start = range_start(range_key)
    if not start:
        return '', []
    return f" AND date({column}) >= date(?)", [start.strftime('%Y-%m-%d')]


def school_year_bounds(year_label):
    # year_label format: 2025-2026
    start_year = int(year_label.split('-')[0])
    return f'{start_year}-09-01', f'{start_year + 1}-08-31'


def current_school_year_label():
    today = datetime.now().date()
    if today.month >= 9:
        return f'{today.year}-{today.year + 1}'
    return f'{today.year - 1}-{today.year}'


def table_rows(rows, fields, empty_text='No records found'):
    data = [[name for name, key in fields]]
    for row in rows:
        data.append([str(row[key]) if row[key] not in [None, ''] else '-' for name, key in fields])
    if len(data) == 1:
        data.append([empty_text] + [''] * (len(fields) - 1))
    return data


def add_table(story, title, rows, fields, styles):
    story.append(Paragraph(title, styles['Heading2']))
    data = table_rows(rows, fields)
    tbl = Table(data, repeatRows=1, hAlign='LEFT')
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#F5C15C')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#2F2414')),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 0.35, colors.HexColor('#C9A45D')),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#FFF8E6')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#FFF8E6'), colors.HexColor('#FFF1C9')]),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 0.45*cm))


def chart_pie(title, labels, values):
    d = Drawing(230, 170)
    d.add(String(5, 150, title, fontSize=11, fillColor=colors.HexColor('#2F2414')))
    if not values or sum(values) == 0:
        d.add(String(20, 75, 'No chart data', fontSize=9, fillColor=colors.HexColor('#7E6A48')))
        return d
    pie = Pie()
    pie.x = 20; pie.y = 25; pie.width = 105; pie.height = 105
    pie.data = values
    pie.labels = labels
    palette = ['#F5C15C', '#FFE59C', '#7E5C2D', '#FFD377', '#FAF5E4', '#D09130', '#E46F61', '#7AC982']
    for i in range(len(values)):
        pie.slices[i].fillColor = colors.HexColor(palette[i % len(palette)])
    pie.sideLabels = 1
    pie.slices.strokeWidth = 0.5
    d.add(pie)
    return d


def get_report_data(role, range_key='all', year_label=None):
    is_admin = role == 'admin'
    privacy_case = ' AND is_private=0' if is_admin else ''
    privacy_ref = ' AND is_private=0' if is_admin else ''
    params = []

    if year_label:
        start, end = school_year_bounds(year_label)
        case_date = ' AND date(created_at) BETWEEN date(?) AND date(?)'
        params_case = [start, end]
        appt_date = case_date; params_appt = [start, end]
        fb_date = case_date; params_fb = [start, end]
        ref_date = case_date; params_ref = [start, end]
        act_date = ' AND date(activity_date) BETWEEN date(?) AND date(?)'; params_act = [start, end]
        title_range = f'School year {year_label}'
    else:
        case_date, params_case = range_filter_sql('created_at', range_key)
        appt_date, params_appt = range_filter_sql('created_at', range_key)
        fb_date, params_fb = range_filter_sql('created_at', range_key)
        ref_date, params_ref = range_filter_sql('created_at', range_key)
        # use activity_date for activities, but fallback works because it is ISO date
        act_date, params_act = range_filter_sql('activity_date', range_key)
        title_range = RANGE_LABELS.get(range_key, 'All records')

    c = conn()
    cases = c.execute(f'SELECT * FROM cases WHERE 1=1 {privacy_case} {case_date} ORDER BY created_at DESC', params_case).fetchall()
    appts = c.execute(f'SELECT * FROM appointments WHERE 1=1 {appt_date} ORDER BY created_at DESC', params_appt).fetchall()
    fbs = c.execute(f'SELECT * FROM feedback WHERE 1=1 {fb_date} ORDER BY created_at DESC', params_fb).fetchall()
    refs = c.execute(f'SELECT * FROM teacher_referrals WHERE 1=1 {privacy_ref} {ref_date} ORDER BY created_at DESC', params_ref).fetchall()
    acts = c.execute(f'SELECT * FROM activities WHERE 1=1 {act_date} ORDER BY activity_date DESC', params_act).fetchall()

    # chart data from the same cases
    by_type = {}
    by_status = {}
    for row in cases:
        by_type[row['case_type']] = by_type.get(row['case_type'], 0) + 1
        by_status[row['status']] = by_status.get(row['status'], 0) + 1
    c.close()
    return {
        'range_label': title_range,
        'cases': cases,
        'appointments': appts,
        'feedback': fbs,
        'referrals': refs,
        'activities': acts,
        'by_type': by_type,
        'by_status': by_status,
        'role': role,
        'is_admin': is_admin,
    }


def build_pdf_report(role, range_key='all', year_label=None):
    data = get_report_data(role, range_key, year_label)
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), rightMargin=1.1*cm, leftMargin=1.1*cm, topMargin=1.0*cm, bottomMargin=1.0*cm)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='SmallMuted', parent=styles['Normal'], fontSize=8, textColor=colors.HexColor('#7E6A48'), leading=11))
    styles['Title'].textColor = colors.HexColor('#2F2414')
    styles['Heading2'].textColor = colors.HexColor('#7E5C2D')
    story = []

    privacy_line = 'Administration view: private counseling records are hidden.' if role == 'admin' else 'Counselor view: includes private and non-private counseling records.'
    report_title = 'Rafeeq Ershad School Year Archive' if year_label else 'Rafeeq Ershad Report'
    story.append(Paragraph(report_title, styles['Title']))
    story.append(Paragraph(f"Range: {data['range_label']} | Generated: {now()}", styles['Normal']))
    story.append(Paragraph(privacy_line, styles['SmallMuted']))
    story.append(Spacer(1, .35*cm))

    summary = [
        ['Student cases', len(data['cases'])],
        ['Appointments', len(data['appointments'])],
        ['Teacher referrals', len(data['referrals'])],
        ['Feedback entries', len(data['feedback'])],
        ['Guidance activities', len(data['activities'])],
    ]
    summary_table = Table([['Section', 'Total']] + summary, colWidths=[6*cm, 3*cm])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#F5C15C')),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#C9A45D')),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#FFF8E6')),
    ]))

    type_labels = list(data['by_type'].keys()) or ['No data']
    type_values = list(data['by_type'].values()) or [0]
    status_labels = list(data['by_status'].keys()) or ['No data']
    status_values = list(data['by_status'].values()) or [0]
    story.append(Table([[summary_table, chart_pie('Cases by type', type_labels, type_values), chart_pie('Cases by status', status_labels, status_values)]], colWidths=[9*cm, 9*cm, 9*cm]))
    story.append(Spacer(1, .5*cm))

    add_table(story, 'Student cases', data['cases'], [('Case ID','case_id'), ('Student','student_name'), ('Title','title'), ('Type','case_type'), ('Status','status'), ('Private','is_private'), ('Created','created_at')], styles)
    add_table(story, 'Appointments', data['appointments'], [('Case ID','case_id'), ('Student','student_name'), ('Day','day_name'), ('Period','period_name'), ('Status','status'), ('Created','created_at')], styles)
    add_table(story, 'Teacher referrals', data['referrals'], [('Teacher ID','teacher_id'), ('Student','student_name'), ('Title','title'), ('Type','case_type'), ('Urgency','urgency'), ('Status','status'), ('Private','is_private'), ('Created','created_at')], styles)
    add_table(story, 'Student feedback', data['feedback'], [('Case ID','case_id'), ('Rating','rating'), ('Helped','helped'), ('Comment','comment'), ('Created','created_at')], styles)
    add_table(story, 'Guidance activities', data['activities'], [('Title','title'), ('Date','activity_date'), ('Target','target_group'), ('Topic','topic'), ('Status','status')], styles)

    doc.build(story)
    buf.seek(0)
    return buf


@app.route('/reports')
def reports_page():
    if session.get('role') not in ['counselor','admin']:
        flash('Staff login required.', 'warning')
        return redirect(url_for('login'))
    return render_template('reports.html', current_year=current_school_year_label())


@app.route('/reports/pdf')
def reports_pdf():
    if session.get('role') not in ['counselor','admin']:
        flash('Staff login required.', 'warning')
        return redirect(url_for('login'))
    role = session.get('role')
    range_key = request.args.get('range', 'all')
    if range_key not in RANGE_LABELS:
        range_key = 'all'
    pdf = build_pdf_report(role, range_key=range_key)
    filename = f"rafeeq_{role}_{range_key}_report.pdf"
    return send_file(pdf, mimetype='application/pdf', as_attachment=True, download_name=filename)


@app.route('/archives')
def archives():
    if session.get('role') not in ['counselor','admin']:
        flash('Staff login required.', 'warning')
        return redirect(url_for('login'))
    current = current_school_year_label()
    start = int(current.split('-')[0])
    years = [f'{y}-{y+1}' for y in range(start-2, start+2)]
    return render_template('archives.html', years=years, current_year=current)


@app.route('/archives/pdf')
def archives_pdf():
    if session.get('role') not in ['counselor','admin']:
        flash('Staff login required.', 'warning')
        return redirect(url_for('login'))
    role = session.get('role')
    year = request.args.get('year', current_school_year_label())
    pdf = build_pdf_report(role, year_label=year)
    filename = f"rafeeq_{role}_{year}_archive.pdf"
    return send_file(pdf, mimetype='application/pdf', as_attachment=True, download_name=filename)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)