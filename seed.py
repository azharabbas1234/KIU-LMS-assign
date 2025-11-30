from app import app
from models import db, User

with app.app_context():
    db.create_all()
    if not User.query.first():
        u1 = User(name='Ali (Student)', role='student', code='S100')
        
        # Teachers
        t1 = User(name='Sir Zahidullah', role='teacher', code='T201')
        t2 = User(name='Dr. Gull Sahar', role='teacher', code='T202')
        t3 = User(name='Dr. Sabit Rahim', role='teacher', code='T203')
        
        # HOD
        h1 = User(name='Dr. Gull Jabeen', role='hod', code='H301')
        
        db.session.add_all([u1, t1, t2, t3, h1])
        db.session.commit()
        print("Seeded sample users.")
    else:
        print("Users already exist.")
