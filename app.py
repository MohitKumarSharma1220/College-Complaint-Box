
from flask import Flask, request, redirect, session
import sqlite3
import html
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "college_complaint_box_secret"

# Database connection
def connect_db():
    return sqlite3.connect("complaints.db")

# Create tables
def create_table():
    db = connect_db()

    db.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            subject TEXT,
            message TEXT,
            status TEXT DEFAULT 'Pending'
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)

    db.commit()
    db.close()

create_table()

# Common professional design
def page(title, content):
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{title} | College Complaint Box</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">

        <style>
            * {{
                box-sizing: border-box;
                margin: 0;
                padding: 0;
                font-family: Arial, sans-serif;
            }}

            body {{
                background: #f1f5f9;
                color: #1e293b;
                min-height: 100vh;
            }}

            nav {{
                background: #172554;
                padding: 18px 7%;
                display: flex;
                justify-content: space-between;
                align-items: center;
                flex-wrap: wrap;
                gap: 15px;
            }}

            nav h2 {{
                color: white;
                font-size: 21px;
            }}

            nav a {{
                color: white;
                text-decoration: none;
                margin-left: 15px;
                font-size: 14px;
            }}

            nav a:hover {{
                color: #93c5fd;
            }}

            .container {{
                width: 90%;
                max-width: 1000px;
                margin: 40px auto;
            }}

            .hero {{
                background: linear-gradient(135deg, #1e40af, #2563eb);
                color: white;
                text-align: center;
                padding: 65px 20px;
                border-radius: 15px;
            }}

            .hero h1 {{
                font-size: 35px;
                margin-bottom: 15px;
            }}

            .hero p {{
                font-size: 16px;
                margin-bottom: 25px;
            }}

            .card {{
                background: white;
                padding: 30px;
                border-radius: 12px;
                box-shadow: 0 4px 15px rgba(0,0,0,0.06);
                margin-bottom: 20px;
            }}

            h1, h2 {{
                margin-bottom: 18px;
            }}

            .form-box {{
                max-width: 480px;
                margin: 40px auto;
            }}

            input, textarea, select {{
                width: 100%;
                padding: 13px;
                margin: 10px 0;
                border: 1px solid #cbd5e1;
                border-radius: 7px;
                font-size: 15px;
            }}

            textarea {{
                min-height: 120px;
                resize: vertical;
            }}

            button, .btn {{
                display: inline-block;
                background: #2563eb;
                color: white;
                padding: 12px 20px;
                border: none;
                border-radius: 7px;
                text-decoration: none;
                cursor: pointer;
                font-size: 15px;
                margin-top: 10px;
            }}

            button:hover, .btn:hover {{
                background: #1d4ed8;
            }}

            .btn-light {{
                background: white;
                color: #1e40af;
            }}

            .btn-light:hover {{
                background: #dbeafe;
            }}

            .links {{
                margin-top: 20px;
                line-height: 2.5;
            }}

            .links a {{
                color: #2563eb;
                text-decoration: none;
                margin-right: 15px;
            }}

            .table-wrap {{
                overflow-x: auto;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
                background: white;
                min-width: 650px;
            }}

            th, td {{
                padding: 13px;
                border: 1px solid #e2e8f0;
                text-align: left;
            }}

            th {{
                background: #172554;
                color: white;
            }}

            tr:nth-child(even) {{
                background: #f8fafc;
            }}

            .status {{
                font-weight: bold;
            }}

            .footer {{
                text-align: center;
                padding: 25px;
                color: #64748b;
                margin-top: 40px;
            }}

            @media(max-width: 600px) {{
                nav {{
                    flex-direction: column;
                    text-align: center;
                }}

                nav a {{
                    margin: 5px;
                }}

                .hero h1 {{
                    font-size: 27px;
                }}

                .container {{
                    margin: 20px auto;
                }}
            }}
        </style>
    </head>

    <body>
        <nav>
            <h2>College Complaint Box</h2>
            <div>
                <a href="/">Home</a>
                <a href="/register">Register</a>
                <a href="/login">Login</a>
                <a href="/admin">Admin</a>
            </div>
        </nav>

        <div class="container">
            {content}
        </div>

        <div class="footer">
            College Complaint Box | Student Support System
        </div>
    </body>
    </html>
    """

# Home Page
@app.route("/")
def home():
    content = """
    <div class="hero">
        <h1>Welcome to College Complaint Box</h1>
        <p>A simple and easy platform to submit and manage college complaints.</p>
        <a href="/register" class="btn btn-light">Get Started</a>
        <a href="/login" class="btn btn-light">Student Login</a>
    </div>

    <br><br>

    <div class="card">
        <h2>Our Services</h2>
        <p>Register as a student, submit your complaints and track their status.</p>
        <div class="links">
            <a href="/register">Student Registration</a>
            <a href="/login">Student Login</a>
            <a href="/complaint">Submit Complaint</a>
            <a href="/admin">Admin Dashboard</a>
        </div>
    </div>
    """
    return page("Home", content)

# Student Registration
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = generate_password_hash(request.form["password"])

        db = connect_db()

        try:
            db.execute(
                "INSERT INTO students (name, email, password) VALUES (?, ?, ?)",
                (name, email, password)
            )
            db.commit()
            return page("Registration", """
                <div class="card form-box">
                    <h2>Registration Successful!</h2>
                    <p>Your account has been created.</p>
                    <a href="/login" class="btn">Login Now</a>
                </div>
            """)

        except sqlite3.IntegrityError:
            return page("Registration", """
                <div class="card form-box">
                    <h2>Email Already Registered!</h2>
                    <a href="/register" class="btn">Try Again</a>
                </div>
            """)

        finally:
            db.close()

    content = """
    <div class="card form-box">
        <h1>Student Registration</h1>
        <p>Create your student account.</p>

        <form method="POST">
            <input name="name" placeholder="Enter Full Name" required>
            <input type="email" name="email" placeholder="Enter Email" required>
            <input type="password" name="password" placeholder="Create Password" required>
            <button type="submit">Register</button>
        </form>

        <p>Already registered? <a href="/login">Login here</a></p>
    </div>
    """
    return page("Registration", content)

# Student Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        db = connect_db()
        student = db.execute(
            "SELECT * FROM students WHERE email=?", (email,)
        ).fetchone()
        db.close()

        if student:
            saved_password = student[3]

            if saved_password.startswith(("scrypt:", "pbkdf2:")):
                valid = check_password_hash(saved_password, password)
            else:
                valid = saved_password == password

            if valid:
                if not saved_password.startswith(("scrypt:", "pbkdf2:")):
                    db = connect_db()
                    db.execute(
                        "UPDATE students SET password=? WHERE id=?",
                        (generate_password_hash(password), student[0])
                    )
                    db.commit()
                    db.close()

                session["student"] = student[1]
                session["email"] = student[2]
                return redirect("/dashboard")

        content = """
        <div class="card form-box">
            <h2>Invalid Email or Password</h2>
            <a href="/login" class="btn">Try Again</a>
        </div>
        """
        return page("Login", content)

    content = """
    <div class="card form-box">
        <h1>Student Login</h1>
        <p>Login to your student account.</p>

        <form method="POST">
            <input type="email" name="email" placeholder="Enter Email" required>
            <input type="password" name="password" placeholder="Enter Password" required>
            <button type="submit">Login</button>
        </form>

        <p>New student? <a href="/register">Register here</a></p>
    </div>
    """
    return page("Login", content)

# Student Dashboard
@app.route("/dashboard")
def dashboard():
    if "student" not in session:
        return redirect("/login")

    name = html.escape(session["student"])

    content = f"""
    <div class="card">
        <h1>Student Dashboard</h1>
        <h2>Welcome, {name}!</h2>
        <p>You are successfully logged in.</p>

        <br>
        <a href="/complaint" class="btn">Submit New Complaint</a>
        <a href="/my-complaints" class="btn">My Complaints</a>
        <a href="/logout" class="btn">Logout</a>
    </div>
    """
    return page("Student Dashboard", content)

# My Complaints
@app.route("/my-complaints")
def my_complaints():
    if "student" not in session:
        return redirect("/login")

    db = connect_db()
    complaints = db.execute(
        "SELECT * FROM complaints WHERE name=?",
        (session["student"],)
    ).fetchall()
    db.close()

    rows = ""

    for c in complaints:
        rows += f"""
        <tr>
            <td>{c[0]}</td>
            <td>{html.escape(str(c[2] or ""))}</td>
            <td>{html.escape(str(c[3] or ""))}</td>
            <td>{html.escape(str(c[4] or ""))}</td>
        </tr>
        """

    if not rows:
        rows = "<tr><td colspan='4'>No complaints submitted yet.</td></tr>"

    content = f"""
    <div class="card">
        <h1>My Complaints</h1>
        <div class="table-wrap">
            <table>
                <tr><th>ID</th><th>Subject</th><th>Message</th><th>Status</th></tr>
                {rows}
            </table>
        </div>
        <br>
        <a href="/dashboard" class="btn">Back to Dashboard</a>
    </div>
    """
    return page("My Complaints", content)

# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# Submit Complaint
@app.route("/complaint", methods=["GET", "POST"])
def complaint():
    if request.method == "POST":
        name = request.form["name"].strip()
        subject = request.form["subject"].strip()
        message = request.form["message"].strip()

        db = connect_db()
        db.execute(
            "INSERT INTO complaints (name, subject, message) VALUES (?, ?, ?)",
            (name, subject, message)
        )
        db.commit()
        db.close()

        content = """
        <div class="card">
            <h1>Complaint Submitted Successfully!</h1>
            <p>Your complaint has been recorded.</p>
            <a href="/" class="btn">Home</a>
            <a href="/admin" class="btn">Admin Dashboard</a>
        </div>
        """
        return page("Success", content)

    student_name = html.escape(session.get("student", ""))

    content = f"""
    <div class="card form-box">
        <h1>Submit Complaint</h1>
        <p>Please provide the details of your complaint.</p>

        <form method="POST">
            <input name="name" placeholder="Enter Your Name"
                   value="{student_name}" required>
            <input name="subject" placeholder="Complaint Subject" required>
            <textarea name="message" placeholder="Write Your Complaint Here..." required></textarea>
            <button type="submit">Submit Complaint</button>
        </form>
    </div>
    """
    return page("Submit Complaint", content)

# Admin Dashboard
@app.route("/admin")
def admin():
    db = connect_db()
    complaints = db.execute("SELECT * FROM complaints ORDER BY id DESC").fetchall()
    db.close()

    rows = ""

    for c in complaints:
        status = html.escape(str(c[4] or "Pending"))
        rows += f"""
        <tr>
            <td>{c[0]}</td>
            <td>{html.escape(str(c[1] or ""))}</td>
            <td>{html.escape(str(c[2] or ""))}</td>
            <td>{html.escape(str(c[3] or ""))}</td>
            <td class="status">{status}</td>
            <td>
                <form action="/update/{c[0]}" method="POST">
                    <select name="status">
                        <option value="Pending" {"selected" if status == "Pending" else ""}>Pending</option>
                        <option value="Solved" {"selected" if status == "Solved" else ""}>Solved</option>
                    </select>
                    <button type="submit">Update</button>
                </form>
            </td>
        </tr>
        """

    if not rows:
        rows = "<tr><td colspan='6'>No complaints found.</td></tr>"

    content = f"""
    <div class="card">
        <h1>Admin Dashboard</h1>
        <p>View and manage student complaints.</p>
        <br>
        <div class="table-wrap">
            <table>
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Subject</th>
                    <th>Message</th>
                    <th>Status</th>
                    <th>Update</th>
                </tr>
                {rows}
            </table>
        </div>
        <br>
        <a href="/" class="btn">Home</a>
    </div>
    """
    return page("Admin Dashboard", content)

# Update Complaint Status
@app.route("/update/<int:id>", methods=["POST"])
def update(id):
    status = request.form["status"]

    if status not in ["Pending", "Solved"]:
        return "Invalid status", 400

    db = connect_db()
    db.execute(
        "UPDATE complaints SET status=? WHERE id=?",
        (status, id)
    )
    db.commit()
    db.close()

    return redirect("/admin")

if __name__ == "__main__":
    app.run(debug=True)
