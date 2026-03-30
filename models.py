from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)

    student = db.relationship("Student", backref="user", uselist=False)
    company = db.relationship("Company", backref="user", uselist=False)


class Student(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    cgpa = db.Column(db.Float)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

    applications = db.relationship("Application", backref="student")


class Company(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

    drives = db.relationship("Drive", backref="company")


class Drive(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    role = db.Column(db.String(100))
    description = db.Column(db.Text)
    eligibility = db.Column(db.String(100))
    deadline = db.Column(db.String(50))

    company_id = db.Column(db.Integer, db.ForeignKey("company.id"))

    applications = db.relationship("Application", backref="drive")


class Application(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    status = db.Column(db.String(20), default="Pending")

    student_id = db.Column(db.Integer, db.ForeignKey("student.id"))
    drive_id = db.Column(db.Integer, db.ForeignKey("drive.id"))