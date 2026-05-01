import sqlite3

print("Connecting to database...")

conn = sqlite3.connect("database.db")
cur = conn.cursor()

# Purane questions delete
cur.execute("DELETE FROM questions")

questions = [

    ("What does HTML stand for?",
     "Hyper Text Markup Language",
     "High Text Machine Language",
     "Hyper Tool Multi Language",
     "Home Text Markup Language",
     1),

    ("Which language is used for styling web pages?",
     "HTML",
     "CSS",
     "Python",
     "Java",
     2),

    ("Which language is used to make web pages interactive?",
     "HTML",
     "CSS",
     "JavaScript",
     "C++",
     3),

    ("Which database is used in this quiz project?",
     "MySQL",
     "MongoDB",
     "SQLite",
     "Oracle",
     3),

    ("Which Python framework is used in this project?",
     "Django",
     "Flask",
     "Spring",
     "Laravel",
     2),

    ("Which HTML tag is used to insert an image?",
     "<img>",
     "<image>",
     "<pic>",
     "<src>",
     1),

    ("Which CSS property is used to change text color?",
     "text-color",
     "font-color",
     "color",
     "background-color",
     3),

    ("Which JavaScript keyword is used to declare a variable?",
     "var",
     "int",
     "string",
     "define",
     1),

    ("Which symbol is used to start a comment in JavaScript?",
     "//",
     "#",
     "<!-- -->",
     "**",
     1),

    ("Which Python function is used to get user input?",
     "input()",
     "scan()",
     "read()",
     "get()",
     1)

]

cur.executemany(
    "INSERT INTO questions(question, option1, option2, option3, option4, correct_option) VALUES(?,?,?,?,?,?)",
    questions
)

conn.commit()
conn.close()

print("Questions Inserted Successfully")