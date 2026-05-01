from flask import Flask, render_template, request, redirect, session
import sqlite3
import random

app = Flask(__name__)
app.secret_key = "quizsecret"


# ---------------- DATABASE INIT ----------------
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS questions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT,
        option1 TEXT,
        option2 TEXT,
        option3 TEXT,
        option4 TEXT,
        correct_option INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS scores(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        score INTEGER
    )
    """)

    conn.commit()
    conn.close()

init_db()


# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("login.html")


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users(name,email,password) VALUES(?,?,?)",
            (name, email, password)
        )
        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("register.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["POST"])
def login():
    email = request.form["email"]
    password = request.form["password"]

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email, password)
    )
    user = cur.fetchone()
    conn.close()

    if user:
        session["user"] = user[1]
        session.pop("question_order", None)
        return redirect("/quiz")

    return "Invalid Login"


# ---------------- QUIZ PAGE ----------------
@app.route("/quiz")
def quiz():
    if "user" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM questions")
    all_questions = cur.fetchall()
    conn.close()

    if not all_questions:
        return "No questions found in database."

    # Random order per login/session
    if "question_order" not in session:
        ids = [q[0] for q in all_questions]
        random.shuffle(ids)
        session["question_order"] = ids

    order = session["question_order"]

    question_map = {q[0]: q for q in all_questions}
    questions = [question_map[qid] for qid in order if qid in question_map]

    return render_template("quiz.html", questions=questions)


# ---------------- SUBMIT QUIZ ----------------
@app.route("/submit", methods=["POST"])
def submit():
    if "user" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT id, correct_option FROM questions")
    db_questions = cur.fetchall()

    correct_map = {str(q[0]): str(q[1]) for q in db_questions}

    score = 0
    correct_count = 0
    wrong_count = 0
    skipped_count = 0

    for qid, correct in correct_map.items():
        answer = request.form.get(qid)

        if answer is None or answer == "":
            skipped_count += 1
        elif answer == correct:
            score += 1
            correct_count += 1
        else:
            wrong_count += 1

    username = session.get("user")

    cur.execute(
        "INSERT INTO scores(username,score) VALUES(?,?)",
        (username, score)
    )

    conn.commit()
    conn.close()

    session.pop("question_order", None)

    return render_template(
        "result.html",
        score=score,
        correct_count=correct_count,
        wrong_count=wrong_count,
        skipped_count=skipped_count
    )


# ---------------- LEADERBOARD ----------------
@app.route("/leaderboard")
def leaderboard():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute(
        "SELECT username,score FROM scores ORDER BY score DESC, id ASC LIMIT 10"
    )
    scores = cur.fetchall()

    conn.close()

    return render_template("leaderboard.html", scores=scores)


# ---------------- ADMIN PANEL ----------------
@app.route("/admin")
def admin():
    return render_template("admin.html")


@app.route("/add_question", methods=["POST"])
def add_question():
    question = request.form["question"]
    option1 = request.form["option1"]
    option2 = request.form["option2"]
    option3 = request.form["option3"]
    option4 = request.form["option4"]
    correct = request.form["correct"]

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO questions(question,option1,option2,option3,option4,correct_option) VALUES(?,?,?,?,?,?)",
        (question, option1, option2, option3, option4, correct)
    )

    conn.commit()
    conn.close()

    return redirect("/admin")


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    session.pop("question_order", None)
    return redirect("/")


# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    app.run(debug=True)