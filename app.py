from flask import Flask, render_template, request, redirect, session
from models import db, User, Student, Company, Drive, Application

app = Flask(__name__)

app.secret_key = "secret_key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///placement.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


# ---------------- HOME ----------------

@app.route("/")
def home():
    return render_template("home.html")


# ---------------- LOGIN ----------------

@app.route("/login", methods=["POST"])
def login():

    role = request.form["role"]
    username = request.form["username"]
    password = request.form["password"]

    user = User.query.filter_by(username=username).first()

    if user and user.password == password and user.role == role:

        session["user_id"] = user.id
        session["username"] = user.username
        session["role"] = user.role

        if role == "student":

            student = Student.query.filter_by(user_id=user.id).first()
            session["student_id"] = student.id

            return redirect("/student_dashboard")

        elif role == "company":

            company = Company.query.filter_by(user_id=user.id).first()
            session["company_id"] = company.id

            return redirect("/company_dashboard")

        elif role == "admin":

            return redirect("/admin_dashboard")

    return redirect("/")


# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        role = request.form["role"]
        username = request.form["username"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            return redirect("/register")

        new_user = User(
            username=username,
            password=password,
            role=role
        )

        db.session.add(new_user)
        db.session.commit()

        if role == "student":

            cgpa = request.form["cgpa"]

            student = Student(
            name=username,
            cgpa=cgpa,
            user_id=new_user.id
            )

            db.session.add(student)

        elif role == "company":

            company = Company(
                name=username,
                user_id=new_user.id
            )

            db.session.add(company)

        db.session.commit()

        return redirect("/")

    return render_template("register.html")


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


# ---------------- STUDENT ----------------

@app.route("/student_dashboard")
def student_dashboard():

    if session.get("role") != "student":
        return redirect("/")

    username = session.get("username")
    student_id = session.get("student_id")

    applied_count = Application.query.filter_by(student_id=student_id).count()
    drives_count = Drive.query.count()

    stats = {
        "applied": applied_count,
        "drives": drives_count
    }

    return render_template(
        "student_dashboard.html",
        username=username,
        stats=stats
    )


@app.route("/drives")
def view_drives():

    if session.get("role") != "student":
        return redirect("/")

    drives = Drive.query.all()

    return render_template(
        "view_drives.html",
        drives=drives
    )


@app.route("/apply/<int:drive_id>", methods=["GET", "POST"])
def apply_drive(drive_id):

    drive = Drive.query.get_or_404(drive_id)

    if request.method == "POST":

        new_application = Application(
            student_id=session["student_id"],
            drive_id=drive_id,
            status="Pending"
        )

        db.session.add(new_application)
        db.session.commit()

        return redirect("/my_applications")

    return render_template(
        "apply_drive.html",
        drive=drive
    )


@app.route("/my_applications")
def my_applications():

    if session.get("role") != "student":
        return redirect("/")

    student_id = session.get("student_id")

    applications = Application.query.filter_by(
        student_id=student_id
    ).all()

    return render_template(
        "my_applications.html",
        applications=applications
    )


# ---------------- COMPANY ----------------

@app.route("/company_dashboard")
def company_dashboard():

    if session.get("role") != "company":
        return redirect("/")

    username = session.get("username")

    return render_template(
        "company_dashboard.html",
        username=username
    )


@app.route("/create_drive", methods=["GET", "POST"])
def create_drive():

    if session.get("role") != "company":
        return redirect("/")

    if request.method == "POST":

        role = request.form["role"]
        description = request.form["description"]
        eligibility = request.form["eligibility"]
        deadline = request.form["deadline"]

        new_drive = Drive(
            role=role,
            description=description,
            eligibility=eligibility,
            deadline=deadline,
            company_id=session["company_id"]
        )

        db.session.add(new_drive)
        db.session.commit()

        return redirect("/company_drives")

    return render_template("create_drive.html")


@app.route("/company_drives")
def company_drives():

    if session.get("role") != "company":
        return redirect("/")

    company_id = session.get("company_id")

    drives = Drive.query.filter_by(company_id=company_id).all()

    return render_template(
        "company_drives.html",
        drives=drives
    )


@app.route("/view_applicants/<int:drive_id>")
def view_applicants(drive_id):

    if session.get("role") != "company":
        return redirect("/")

    applications = Application.query.filter_by(
        drive_id=drive_id
    ).all()

    return render_template(
        "view_applicants.html",
        applications=applications
    )


@app.route("/update_status/<int:app_id>/<status>")
def update_status(app_id, status):

    application = Application.query.get_or_404(app_id)

    application.status = status

    db.session.commit()

    return redirect(request.referrer)


# ---------------- ADMIN ----------------

@app.route("/admin_dashboard")
def admin_dashboard():

    if session.get("role") != "admin":
        return redirect("/")

    return render_template("admin_dashboard.html")


@app.route("/manage_students")
def manage_students():

    if session.get("role") != "admin":
        return redirect("/")

    students = Student.query.all()

    return render_template(
        "manage_students.html",
        students=students
    )


@app.route("/delete_student/<int:student_id>")
def delete_student(student_id):

    student = Student.query.get_or_404(student_id)

    # delete applications of this student
    applications = Application.query.filter_by(student_id=student_id).all()

    for app in applications:
        db.session.delete(app)

    db.session.delete(student)

    db.session.commit()

    return redirect("/manage_students")


@app.route("/manage_companies")
def manage_companies():

    if session.get("role") != "admin":
        return redirect("/")

    companies = Company.query.all()

    return render_template(
        "manage_companies.html",
        companies=companies
    )


@app.route("/delete_company/<int:company_id>")
def delete_company(company_id):

    company = Company.query.get_or_404(company_id)

    db.session.delete(company)
    db.session.commit()

    return redirect("/manage_companies")


@app.route("/manage_drives")
def manage_drives():

    if session.get("role") != "admin":
        return redirect("/")

    drives = Drive.query.all()

    return render_template(
        "manage_drives.html",
        drives=drives
    )


@app.route("/delete_drive/<int:drive_id>")
def delete_drive(drive_id):

    drive = Drive.query.get_or_404(drive_id)

    db.session.delete(drive)
    db.session.commit()

    return redirect("/manage_drives")


# ---------------- RUN APP ----------------

if __name__ == "__main__":

    with app.app_context():

        db.create_all()

        # automatically create admin user
        admin = User.query.filter_by(role="admin").first()

        if not admin:

            admin_user = User(
                username="admin",
                password="admin123",
                role="admin"
            )

            db.session.add(admin_user)
            db.session.commit()

    app.run(debug=True)