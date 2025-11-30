from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, User, RequestModel
import os
from werkzeug.utils import secure_filename
import time

app = Flask(__name__)
app.secret_key = "dev-secret-key"

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.join(BASE_DIR,'lms.db')}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'static/uploads')
app.config['MAX_CONTENT_LENGTH'] = 300 * 1024  # 300KB limit

ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

db.init_app(app)

with app.app_context():
    db.create_all()

# HOME / DASHBOARD
@app.route("/")
def home():
    return render_template("dashboard.html")

# STUDENT: create request
@app.route("/student/create", methods=["GET","POST"])
def student_create():
    if request.method == "POST":
        student_id = int(request.form["student_id"])
        teacher_id = int(request.form["teacher_id"])
        hod_id = int(request.form["hod_id"])
        subject = request.form["subject"]
        rtype = request.form["type"]
        reason = request.form["reason"]
        
        evidence_path = None
        if 'evidence' in request.files:
            file = request.files['evidence']
            if file and file.filename != '':
                if allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    timestamp = int(time.time())
                    filename = f"{timestamp}_{filename}"
                    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                    evidence_path = f"static/uploads/{filename}"
                else:
                    flash("Invalid file type. Only PDF and DOC/DOCX allowed.", "danger")
                    return redirect(url_for("student_create"))

        req = RequestModel(student_id=student_id, teacher_id=teacher_id, hod_id=hod_id,
                           subject=subject, type=rtype, reason=reason, evidence=evidence_path,
                           status="pending_teacher")
        db.session.add(req)
        db.session.commit()
        flash("Request submitted and sent to teacher.", "success")
        return redirect(url_for("student_create"))

    teachers = User.query.filter_by(role="teacher").all()
    hods = User.query.filter_by(role="hod").all()
    students = User.query.filter_by(role="student").all()
    return render_template("student_create.html", teachers=teachers, hods=hods, students=students)

# STUDENT LIST
@app.route("/student/<int:student_id>/requests")
def student_list(student_id):
    reqs = RequestModel.query.filter_by(student_id=student_id).order_by(RequestModel.created_at.desc()).all()
    return render_template("student_list.html", requests=reqs, student_id=student_id)

# TEACHER DASHBOARD
@app.route("/teacher/<int:teacher_id>/dashboard")
def teacher_dashboard(teacher_id):
    reqs = RequestModel.query.filter_by(teacher_id=teacher_id).filter(RequestModel.status.in_(["pending_teacher","rejected_by_hod"])).order_by(RequestModel.created_at.desc()).all()
    return render_template("teacher_dashboard.html", reqs=reqs, teacher_id=teacher_id)

@app.route("/teacher/request/<int:rid>/approve", methods=["POST"])
def teacher_approve(rid):
    req = RequestModel.query.get_or_404(rid)
    req.status = "pending_hod"
    req.teacher_comment = request.form.get("comment")
    db.session.commit()
    flash("Request forwarded to HOD.", "success")
    return redirect(url_for("teacher_dashboard", teacher_id=req.teacher_id))

@app.route("/teacher/request/<int:rid>/reject", methods=["POST"])
def teacher_reject(rid):
    req = RequestModel.query.get_or_404(rid)
    req.status = "rejected_by_teacher"
    req.teacher_comment = request.form.get("comment")
    db.session.commit()
    flash("Request rejected.", "warning")
    return redirect(url_for("teacher_dashboard", teacher_id=req.teacher_id))

# HOD DASHBOARD
@app.route("/hod/<int:hod_id>/dashboard")
def hod_dashboard(hod_id):
    reqs = RequestModel.query.filter_by(hod_id=hod_id, status="pending_hod").order_by(RequestModel.created_at.desc()).all()
    return render_template("hod_dashboard.html", reqs=reqs, hod_id=hod_id)

@app.route("/hod/request/<int:rid>/approve", methods=["POST"])
def hod_approve(rid):
    req = RequestModel.query.get_or_404(rid)
    req.status = "approved_by_hod"
    req.hod_comment = request.form.get("comment")
    if req.type and req.type.lower() == "oht":
        req.makeup_allowed = True
    elif req.type and req.type.lower() == "assignment":
        req.late_submission_allowed = True
    elif req.type and req.type.lower() == "leave":
        req.leave_approved = True
    db.session.commit()
    flash("Request approved by HOD and LMS flags updated.", "success")
    return redirect(url_for("hod_dashboard", hod_id=req.hod_id))

@app.route("/hod/request/<int:rid>/reject", methods=["POST"])
def hod_reject(rid):
    req = RequestModel.query.get_or_404(rid)
    req.status = "rejected_by_hod"
    req.hod_comment = request.form.get("comment")
    db.session.commit()
    flash("Request rejected by HOD.", "warning")
    return redirect(url_for("hod_dashboard", hod_id=req.hod_id))

# VIEW REQUEST
@app.route("/request/<int:rid>")
def view_request(rid):
    req = RequestModel.query.get_or_404(rid)
    return render_template("view_request.html", req=req)

if __name__ == "__main__":
    app.run(debug=True)