import sqlite3

# Connect to the Assessment 1 school database
conn = sqlite3.connect("../school.db")
cursor = conn.cursor()

print("Connected to school.db successfully!")

# ============================================================
# SETUP - ADD REQUIRED COLUMNS / DATA
# ============================================================

# Add email column to students if it does not exist
try:
    cursor.execute("ALTER TABLE students ADD COLUMN email TEXT")
except sqlite3.OperationalError:
    pass

# Add name column to teachers if it does not exist
try:
    cursor.execute("ALTER TABLE teachers ADD COLUMN name TEXT")
except sqlite3.OperationalError:
    pass

# Add teacher_id column to courses if it does not exist
try:
    cursor.execute("ALTER TABLE courses ADD COLUMN teacher_id INTEGER")
except sqlite3.OperationalError:
    pass

# Create departments table if it does not exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS departments (
    dept_id INTEGER PRIMARY KEY AUTOINCREMENT,
    dept_name TEXT NOT NULL UNIQUE
)
""")

# Create enrollments table if it does not exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS enrollments (
    enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    course_id INTEGER,
    grade TEXT
)
""")

# ============================================================
# SAMPLE DATA
# ============================================================

# Update teacher names using existing first_name values
cursor.execute("""
UPDATE teachers
SET name = first_name
WHERE name IS NULL
""")

# Add departments if they don't exist
departments = [
    (1, "Computer Science"),
    (2, "Information Technology"),
    (3, "Business Administration")
]

for dept_id, dept_name in departments:
    cursor.execute("""
    INSERT OR IGNORE INTO departments (dept_id, dept_name)
    VALUES (?, ?)
    """, (dept_id, dept_name))

# Update teacher departments where necessary
cursor.execute("""
UPDATE teachers
SET dept_id = 2
WHERE teacher_id IN (1, 2)
""")

# Add course-teacher relationships
cursor.execute("""
UPDATE courses SET teacher_id = 1
WHERE course_id = 1
""")

cursor.execute("""
UPDATE courses SET teacher_id = 2
WHERE course_id = 2
""")

cursor.execute("""
UPDATE courses SET teacher_id = 3
WHERE course_id = 3
""")

cursor.execute("""
UPDATE courses SET teacher_id = 1
WHERE course_id = 4
""")

cursor.execute("""
UPDATE courses SET teacher_id = 2
WHERE course_id = 5
""")

# Add sample enrollments only if table is empty
cursor.execute("SELECT COUNT(*) FROM enrollments")

if cursor.fetchone()[0] == 0:
    enrollments = [
        (1, 1, "A"),
        (2, 1, "B"),
        (3, 1, "A"),
        (4, 1, "B"),
        (5, 1, "A"),
        (6, 1, "B"),
        (7, 2, "A"),
        (8, 2, "B"),
        (9, 3, "A"),
        (10, 3, None)
    ]

    cursor.executemany("""
    INSERT INTO enrollments
    (student_id, course_id, grade)
    VALUES (?, ?, ?)
    """, enrollments)

conn.commit()


# ============================================================
# PART 1 - CONCEPTUAL UNDERSTANDING
# ============================================================

print("\n======================================")
print("PART 1: CONCEPTUAL UNDERSTANDING")
print("======================================")

# Question 1
print("\n1. INNER JOIN vs LEFT JOIN")
print("""
INNER JOIN:
Returns only rows where there is a matching record
in both teachers and departments.

LEFT JOIN:
Returns all teachers, including teachers who do not
have a matching department.
""")

# Question 2
print("\n2. WHERE vs HAVING")
print("""
WHERE filters individual rows before GROUP BY.

HAVING filters groups after GROUP BY and is commonly
used with aggregate functions such as COUNT() and AVG().
""")

# Question 3
print("\n3. Existence / Non-existence")
print("""
Answer: B) WHERE ... EXISTS (...)

EXISTS is commonly used to check whether a matching
record exists in a subquery.
""")


# ============================================================
# PART 2 - PRACTICAL CODING
# ============================================================

print("\n======================================")
print("PART 2: PRACTICAL CODING")
print("======================================")


# Question 4
print("\n4. Courses and their teachers:")

cursor.execute("""
SELECT c.title, t.name
FROM courses c
JOIN teachers t
ON c.teacher_id = t.teacher_id
""")

for row in cursor.fetchall():
    print(row)


# Question 5
print("\n5. Teachers without a department:")

cursor.execute("""
SELECT t.name
FROM teachers t
LEFT JOIN departments d
ON t.dept_id = d.dept_id
WHERE d.dept_id IS NULL
""")

for row in cursor.fetchall():
    print(row)


# Question 6
print("\n6. Total teachers in each department:")

cursor.execute("""
SELECT dept_id, COUNT(*) AS total_teachers
FROM teachers
GROUP BY dept_id
""")

for row in cursor.fetchall():
    print(row)


# Question 7
print("\n7. Department with the highest average salary:")

cursor.execute("""
SELECT d.dept_id,
       d.dept_name,
       AVG(t.salary) AS average_salary
FROM departments d
JOIN teachers t
ON d.dept_id = t.dept_id
GROUP BY d.dept_id, d.dept_name
ORDER BY average_salary DESC
LIMIT 1
""")

for row in cursor.fetchall():
    print(row)


# Question 8
print("\n8. Courses with more than 5 students:")

cursor.execute("""
SELECT c.title
FROM courses c
JOIN enrollments e
ON c.course_id = e.course_id
GROUP BY c.course_id, c.title
HAVING COUNT(e.student_id) > 5
""")

for row in cursor.fetchall():
    print(row)


# Question 9
print("\n9. Teachers earning more than average salary:")

cursor.execute("""
SELECT name
FROM teachers
WHERE salary > (
    SELECT AVG(salary)
    FROM teachers
)
""")

for row in cursor.fetchall():
    print(row)


# Question 10
print("\n10. Students enrolled in Database Systems:")

# Our existing Assessment 1 database uses
# "Database Management" rather than "Database Systems".
# We create Database Systems for this assessment.

cursor.execute("""
SELECT course_id
FROM courses
WHERE title = 'Database Systems'
""")

database_systems = cursor.fetchone()

if database_systems is None:
    cursor.execute("""
    INSERT INTO courses (title, credits, teacher_id)
    VALUES ('Database Systems', 4, 1)
    """)

    database_course_id = cursor.lastrowid

    # Add some students to Database Systems
    database_enrollments = [
        (1, database_course_id, "A"),
        (2, database_course_id, "B"),
        (3, database_course_id, "A")
    ]

    cursor.executemany("""
    INSERT INTO enrollments
    (student_id, course_id, grade)
    VALUES (?, ?, ?)
    """, database_enrollments)

    conn.commit()
else:
    database_course_id = database_systems[0]

cursor.execute("""
SELECT s.first_name, s.last_name
FROM students s
JOIN enrollments e
ON s.student_id = e.student_id
JOIN courses c
ON e.course_id = c.course_id
WHERE c.title = 'Database Systems'
""")

for row in cursor.fetchall():
    print(row)


# ============================================================
# PART 3 - DEBUGGING
# ============================================================

print("\n======================================")
print("PART 3: DEBUGGING")
print("======================================")


# Question 11
print("\n11. Corrected enrollment count query:")

cursor.execute("""
SELECT s.first_name,
       COUNT(e.enrollment_id) AS enrollment_count
FROM students s
JOIN enrollments e
ON s.student_id = e.student_id
GROUP BY s.student_id, s.first_name
""")

for row in cursor.fetchall():
    print(row)


# ============================================================
# CLOSE DATABASE
# ============================================================

conn.close()

print("\n======================================")
print("Assessment 2 completed successfully!")
print("Database connection closed.")
print("======================================")