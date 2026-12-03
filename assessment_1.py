import sqlite3

# Connect to the school database
conn = sqlite3.connect("school.db")
cursor = conn.cursor()

print("Connected to school.db successfully!")

# ============================================================
# PART 1 - SQL FUNDAMENTALS
# ============================================================

print("\n--- PART 1: SQL FUNDAMENTALS ---")

print("1. Currency data type: DECIMAL(10,2)")
print("2. Ensure email has a value: NOT NULL")
print("3. Match a list of values: IN")
print("4. Last name starts with S: LIKE 'S%'")
print("5. NULL comparison: Use IS NULL, not = NULL")


# ============================================================
# PART 2 - DATA RETRIEVAL
# ============================================================

print("\n--- PART 2: DATA RETRIEVAL ---")

# Create students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    birth_date TEXT NOT NULL
)
""")

# Create courses table
cursor.execute("""
CREATE TABLE IF NOT EXISTS courses (
    course_id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    credits INTEGER NOT NULL
)
""")

# Insert sample students
cursor.execute("SELECT COUNT(*) FROM students")
if cursor.fetchone()[0] == 0:
    students = [
        (1, "Isha", "Mehta", "2005-05-15"),
        (2, "Riya", "Shah", "2006-02-10"),
        (3, "Aarav", "Patel", "2004-08-20"),
        (4, "Neha", "Sharma", "2005-11-25"),
        (5, "Rahul", "Singh", "2007-01-12"),
        (6, "Priya", "Desai", "2006-06-18"),
        (7, "Karan", "Joshi", "2003-09-05"),
        (8, "Anaya", "Mehta", "2005-03-30"),
        (9, "Dev", "Shah", "2007-07-22"),
        (10, "Maya", "Patel", "2006-12-14")
    ]

    cursor.executemany("""
    INSERT INTO students
    (student_id, first_name, last_name, birth_date)
    VALUES (?, ?, ?, ?)
    """, students)

# Insert sample courses
cursor.execute("SELECT COUNT(*) FROM courses")
if cursor.fetchone()[0] == 0:
    courses = [
        (1, "Database Management", 4),
        (2, "Python Programming", 3),
        (3, "Web Development", 5),
        (4, "Computer Networks", 4),
        (5, "Software Engineering", 3)
    ]

    cursor.executemany("""
    INSERT INTO courses
    (course_id, title, credits)
    VALUES (?, ?, ?)
    """, courses)

conn.commit()


# Question 6
print("\n6. Students born on or after 2005-01-01:")

cursor.execute("""
SELECT first_name, last_name, birth_date
FROM students
WHERE birth_date >= '2005-01-01'
ORDER BY birth_date DESC
""")

for row in cursor.fetchall():
    print(row)


# Question 7
print("\n7. Course total minutes:")

cursor.execute("""
SELECT title, credits * 60 AS total_minutes
FROM courses
""")

for row in cursor.fetchall():
    print(row)


# Question 8
print("\n8. Second page - 5 students:")

cursor.execute("""
SELECT first_name, last_name, birth_date
FROM students
ORDER BY last_name ASC
LIMIT 5 OFFSET 5
""")

for row in cursor.fetchall():
    print(row)


# ============================================================
# PART 3 - DATA MANIPULATION
# ============================================================

print("\n--- PART 3: DATA MANIPULATION ---")


# Question 9
print("\n9. Insert Computer Science department:")

cursor.execute("""
CREATE TABLE IF NOT EXISTS departments (
    dept_id INTEGER PRIMARY KEY AUTOINCREMENT,
    dept_name TEXT NOT NULL UNIQUE
)
""")

cursor.execute("""
INSERT OR IGNORE INTO departments (dept_name)
VALUES ('Computer Science')
""")

conn.commit()

print("Computer Science department inserted.")


# Question 10
print("\n10. Increase salary by 10% for teachers in department 2:")

cursor.execute("""
CREATE TABLE IF NOT EXISTS teachers (
    teacher_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    salary DECIMAL(10,2),
    dept_id INTEGER
)
""")

cursor.execute("SELECT COUNT(*) FROM teachers")

if cursor.fetchone()[0] == 0:
    teachers = [
        ("John", 40000, 2),
        ("Sarah", 45000, 2),
        ("David", 50000, 1),
        ("Emma", 42000, 3)
    ]

    cursor.executemany("""
    INSERT INTO teachers (first_name, salary, dept_id)
    VALUES (?, ?, ?)
    """, teachers)

conn.commit()

cursor.execute("""
UPDATE teachers
SET salary = salary * 1.10
WHERE dept_id = 2
""")

conn.commit()

print("10% salary increase applied to teachers in department 2.")


# Question 11
print("\n11. Delete enrollments where grade is NULL:")

cursor.execute("""
CREATE TABLE IF NOT EXISTS enrollments (
    enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    course_id INTEGER,
    grade TEXT
)
""")

cursor.execute("""
DELETE FROM enrollments
WHERE grade IS NULL
""")

conn.commit()

print("Enrollments with NULL grade deleted.")


# Question 12
print("\n12. Dangerous UPDATE query:")

print("""
UPDATE teachers SET salary = 50000;

This is dangerous because there is no WHERE condition.
It will update the salary of ALL teachers.
""")


# ============================================================
# CLOSE DATABASE
# ============================================================

conn.close()

print("\n======================================")
print("Assessment 1 completed successfully!")
print("Database connection closed.")
print("======================================")