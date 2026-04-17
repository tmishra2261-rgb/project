from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "mysecret123"  # for session management
# database connection function (simple style)
def get_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="abhinya@92",
        database="attendance_tracker"
    )
    return conn
# ------------------- LOGIN -------------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT * FROM users WHERE email=%s AND password=%s AND role=%s",
                    (email, password, role))
        user = cur.fetchone()

        conn.close()

        if user:
            session["role"] = role
            session["user_id"] = user[0]

            if role == "admin":
                return redirect("/admin_dashboard")
            elif role == "teacher":
                return redirect("/teacher_dashboard")
            elif role == "student":
                return redirect("/student_dashboard")

        else:
            return "Invalid Email or Password"

    return render_template("index.html")

# ------------------- SIGNUP -------------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]

        conn = get_connection()
        cur = conn.cursor()

        # insert new user
        cur.execute("INSERT INTO users (name, email, password, role) VALUES (%s, %s, %s, %s)",
                    (name, email, password, role))

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("signup.html")


# ------------------- ADMIN DASHBOARD -------------------
@app.route("/admin_dashboard")
def admin_dashboard():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM users")
    users = cur.fetchall()

    conn.close()

    return render_template("admin_dashboard.html", users=users)


# ------------------- TEACHER DASHBOARD -------------------
@app.route("/teacher_dashboard")
def teacher_dashboard():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM classes")
    classes = cur.fetchall()

    conn.close()

    return render_template("teacher_dashboard.html", classes=classes)

# ------------------- MARK ATTENDANCE -------------------
@app.route("/mark_attendance", methods=["GET", "POST"])
def mark_attendance():
    conn = get_connection()
    cur = conn.cursor()

    if request.method == "POST":
        user_id = request.form["student_id"]
        class_id = request.form["class_id"]
        status = request.form["status"]
        remark = request.form.get("remark")

        # current date auto
        import datetime
        date = datetime.date.today()

        cur.execute("INSERT INTO attendance (user_id, class_id, date, status, remark) VALUES (%s, %s, %s, %s, %s)",
                    (user_id, class_id, date, status, remark))

        conn.commit()

    # fetch students & classes
    cur.execute("SELECT id, name FROM users WHERE role='student'")
    students = cur.fetchall()

    cur.execute("SELECT * FROM classes")
    classes = cur.fetchall()

    conn.close()

    return render_template("mark_attendance.html", students=students, classes=classes)


# ------------------- STUDENT DASHBOARD -------------------
@app.route("/student_dashboard")
def student_dashboard():

    # 🔐 login check
    if "user_id" not in session:
        return redirect("/")

    conn = get_connection()
    cur = conn.cursor()

    user_id = session.get("user_id")

    # total classes
    cur.execute("SELECT COUNT(*) FROM attendance WHERE user_id=%s", (user_id,))
    total = cur.fetchone()[0]

    # total present
    cur.execute("SELECT COUNT(*) FROM attendance WHERE user_id=%s AND status='Present'", (user_id,))
    present = cur.fetchone()[0]

    # percentage
    if total > 0:
        percentage = round((present / total) * 100, 2)
    else:
        percentage = 0

    # full attendance data (only this student)
    cur.execute("SELECT * FROM attendance WHERE user_id=%s", (user_id,))
    data = cur.fetchall()

    conn.close()

    return render_template("student_dashboard.html",
                           data=data,
                           total=total,
                           present=present,
                           percentage=percentage)

# ------------------- LOGOUT -------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/") 


# ------------------- DELETE STUDENT -------------------
@app.route("/delete_student/<int:id>")
def delete_student(id):
    if session.get("role") not in ["admin", "teacher"]:
        return "Not allowed"

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM users WHERE id=%s AND role='student'", (id,))
    conn.commit()
    conn.close()

    return redirect("/admin_dashboard")


# ------------------- RUN APP -------------------
if __name__ == "__main__":
    app.run(debug=True)