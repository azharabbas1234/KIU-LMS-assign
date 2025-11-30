from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # 'student','teacher','hod'
    code = db.Column(db.String(50), nullable=True)

class RequestModel(db.Model):
    __tablename__ = "requests"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, nullable=False)
    teacher_id = db.Column(db.Integer, nullable=False)
    hod_id = db.Column(db.Integer, nullable=False)
    subject = db.Column(db.String(200))
    type = db.Column(db.String(50))  # OHT / assignment / leave
    reason = db.Column(db.Text)
    evidence = db.Column(db.String(300))
    teacher_comment = db.Column(db.Text)
    hod_comment = db.Column(db.Text)
    status = db.Column(db.String(50), default='pending_teacher')
    makeup_allowed = db.Column(db.Boolean, default=False)
    late_submission_allowed = db.Column(db.Boolean, default=False)
    leave_approved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
