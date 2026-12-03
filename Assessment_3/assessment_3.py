import sqlite3


# ============================================================
# CONNECT TO DATABASE
# ============================================================

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

print("Connected to school.db successfully!")


# ============================================================
# SETUP
# ============================================================

# Add is_active column to students if it does not exist
try:
    cursor.execute("""
    ALTER TABLE students
    ADD COLUMN is_active BOOLEAN DEFAULT 1
    """)
except sqlite3.OperationalError:
    pass


# Add email column to students if it does not exist
try:
    cursor.execute("""
    ALTER TABLE students
    ADD COLUMN email TEXT
    """)
except sqlite3.OperationalError:
    pass


# Create salary history table
cursor.execute("""
CREATE TABLE IF NOT EXISTS salary_history (
    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
    teacher_id INTEGER,
    old_salary DECIMAL(10,2),
    new_salary DECIMAL(10,2),
    changed_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")


# Make sure students have active status
cursor.execute("""
UPDATE students
SET is_active = 1
WHERE is_active IS NULL
""")


conn.commit()


# ============================================================
# PART 1: DATABASE ARCHITECTURE
# ============================================================

print("\n======================================")
print("PART 1: DATABASE ARCHITECTURE")
print("======================================")


# ------------------------------------------------------------
# QUESTION 1
# ------------------------------------------------------------

print("\n1. VIEWS")

print("""
A VIEW stores a complex SELECT query as a virtual table.

The main benefit is that the query can be reused without
writing the complex SELECT statement repeatedly.

It also improves readability and makes database operations
easier to manage.
""")


# ------------------------------------------------------------
# QUESTION 2
# ------------------------------------------------------------

print("\n2. INDEXES")

print("""
Yes, an index should generally be added to the email column
if email is frequently used for filtering.

An index allows the database to find matching records faster
instead of scanning all 1 million rows.

The disadvantage is that indexes require additional storage
and can slightly slow down INSERT and UPDATE operations.
""")


# ------------------------------------------------------------
# QUESTION 3
# ------------------------------------------------------------

print("\n3. TRANSACTIONS - ATOMICITY")

print("""
Atomicity means that a bank transfer is treated as one
complete transaction.

Both the withdrawal and deposit must succeed.

If any operation fails, the entire transaction is rolled back
so that the database does not contain a partial transfer.
""")


# ============================================================
# PART 2: PROCEDURAL SQL CODING
# ============================================================

print("\n======================================")
print("PART 2: PROCEDURAL SQL CODING")
print("======================================")


# ------------------------------------------------------------
# QUESTION 4
# STORED PROCEDURE: GetStudentsByStatus
# ------------------------------------------------------------

print("\n4. STORED PROCEDURE - GetStudentsByStatus")

print("""
SQLite does not support traditional stored procedures.

Therefore, the equivalent is implemented using a Python
function that executes the required SQL query.
""")


def GetStudentsByStatus(p_status):
    cursor.execute("""
    SELECT *
    FROM students
    WHERE is_active = ?
    """, (p_status,))

    return cursor.fetchall()


print("\nActive students:")

active_students = GetStudentsByStatus(1)

for student in active_students:
    print(student)


# ------------------------------------------------------------
# QUESTION 5
# STORED FUNCTION: CalculateTax
# ------------------------------------------------------------

print("\n5. STORED FUNCTION - CalculateTax")

print("""
SQLite does not support CREATE FUNCTION in the same way
as MySQL or PostgreSQL.

SQLite allows application-defined functions, so CalculateTax
is registered as a Python function.
""")


def CalculateTax(price):
    return price + (price * 0.10)


conn.create_function("CalculateTax", 1, CalculateTax)


cursor.execute("""
SELECT CalculateTax(1000)
""")

tax_result = cursor.fetchone()

print("Price: 1000")
print("Price including 10% tax:", tax_result[0])


# ------------------------------------------------------------
# QUESTION 6
# TRIGGER: before_insert_student
# ------------------------------------------------------------

print("\n6. TRIGGER - before_insert_student")


# Remove trigger if it already exists
cursor.execute("""
DROP TRIGGER IF EXISTS before_insert_student
""")


cursor.execute("""
CREATE TRIGGER before_insert_student
BEFORE INSERT ON students
WHEN NEW.email = 'invalid@test.com'
BEGIN
    SELECT RAISE(
        ABORT,
        'Invalid email address is not allowed'
    );
END;
""")


conn.commit()

print("Trigger 'before_insert_student' created successfully.")


# Test the trigger
try:

    cursor.execute("""
    INSERT INTO students
    (first_name, last_name, birth_date, email, is_active)
    VALUES (?, ?, ?, ?, ?)
    """, (
        "Test",
        "Student",
        "2005-01-01",
        "invalid@test.com",
        1
    ))

    conn.commit()

except sqlite3.IntegrityError as error:

    print("Trigger prevented invalid student insertion.")
    print("Message:", error)

    conn.rollback()


# ------------------------------------------------------------
# QUESTION 7
# TRANSACTION BLOCK
# ------------------------------------------------------------

print("\n7. TRANSACTION BLOCK")


# Select an existing student ID
cursor.execute("""
SELECT student_id
FROM students
LIMIT 1
""")

student = cursor.fetchone()


if student:

    student_id = student[0]

    print("Testing transaction for Student ID:", student_id)

    try:

        # Start transaction
        conn.execute("BEGIN")

        # Check whether student exists
        cursor.execute("""
        SELECT student_id
        FROM students
        WHERE student_id = ?
        """, (student_id,))

        student_exists = cursor.fetchone()

        if student_exists is None:
            raise ValueError("Student ID does not exist.")

        # Update student's active status
        cursor.execute("""
        UPDATE students
        SET is_active = 0
        WHERE student_id = ?
        """, (student_id,))

        # Delete student's enrollments
        cursor.execute("""
        DELETE FROM enrollments
        WHERE student_id = ?
        """, (student_id,))

        # Commit changes
        conn.commit()

        print("Student status updated successfully.")
        print("Student enrollments deleted successfully.")
        print("Transaction committed.")

    except Exception as error:

        conn.rollback()

        print("Transaction failed.")
        print("Transaction rolled back.")
        print("Error:", error)

else:

    print("No students available for transaction testing.")


# ============================================================
# PART 3: ADVANCED LOGIC
# ============================================================

print("\n======================================")
print("PART 3: ADVANCED LOGIC")
print("======================================")


# ------------------------------------------------------------
# QUESTION 8
# CURSORS
# ------------------------------------------------------------

print("\n8. CURSORS")

print("""
Answer: B

Cursors process data row-by-row.

For standard operations such as updating many rows,
set-based SQL operations are usually faster and more
efficient than processing each row individually.

Therefore, cursors should generally be avoided when a
single SQL statement can perform the same operation.
""")


# ------------------------------------------------------------
# QUESTION 9
# AUDIT TRAIL
# ------------------------------------------------------------

print("\n9. AUDIT TRAIL")

print("""
a) AFTER UPDATE is the most appropriate trigger because
   the salary update has successfully occurred.

b) OLD and NEW keywords are used to access the previous
   and updated values.

   OLD.salary = salary before update
   NEW.salary = salary after update
""")


# ------------------------------------------------------------
# CREATE SALARY AUDIT TRIGGER
# ------------------------------------------------------------

cursor.execute("""
DROP TRIGGER IF EXISTS teacher_salary_audit
""")


cursor.execute("""
CREATE TRIGGER teacher_salary_audit
AFTER UPDATE OF salary ON teachers
FOR EACH ROW
WHEN OLD.salary <> NEW.salary
BEGIN

    INSERT INTO salary_history
    (
        teacher_id,
        old_salary,
        new_salary
    )
    VALUES
    (
        OLD.teacher_id,
        OLD.salary,
        NEW.salary
    );

END;
""")


conn.commit()

print("Salary audit trigger created successfully.")


# ------------------------------------------------------------
# TEST SALARY AUDIT TRIGGER
# ------------------------------------------------------------

cursor.execute("""
SELECT teacher_id, salary
FROM teachers
LIMIT 1
""")

teacher = cursor.fetchone()


if teacher:

    teacher_id = teacher[0]
    old_salary = teacher[1]

    new_salary = old_salary + 1000

    print("\nTesting salary update:")
    print("Teacher ID:", teacher_id)
    print("Old Salary:", old_salary)
    print("New Salary:", new_salary)

    cursor.execute("""
    UPDATE teachers
    SET salary = ?
    WHERE teacher_id = ?
    """, (new_salary, teacher_id))

    conn.commit()

    print("Salary updated successfully.")

    # Display audit record
    cursor.execute("""
    SELECT
        history_id,
        teacher_id,
        old_salary,
        new_salary,
        changed_at
    FROM salary_history
    ORDER BY history_id DESC
    LIMIT 1
    """)

    history = cursor.fetchone()

    print("\nSalary History:")
    print(history)


# ============================================================
# CREATE VIEW
# ============================================================

print("\n======================================")
print("ADDITIONAL DATABASE OBJECTS")
print("======================================")


# Create a view for active students
cursor.execute("""
DROP VIEW IF EXISTS active_students
""")


cursor.execute("""
CREATE VIEW active_students AS
SELECT
    student_id,
    first_name,
    last_name,
    birth_date,
    email,
    is_active
FROM students
WHERE is_active = 1
""")


# Display view
print("\nActive Students View:")

cursor.execute("""
SELECT *
FROM active_students
""")

for row in cursor.fetchall():
    print(row)


# ============================================================
# CREATE INDEX
# ============================================================

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_students_email
ON students(email)
""")


conn.commit()

print("\nIndex 'idx_students_email' created successfully.")


# ============================================================
# DISPLAY DATABASE OBJECTS
# ============================================================

print("\n======================================")
print("DATABASE OBJECTS CREATED")
print("======================================")

print("""
1. View:
   active_students

2. Index:
   idx_students_email

3. Trigger:
   before_insert_student

4. Trigger:
   teacher_salary_audit

5. Table:
   salary_history

6. Function:
   CalculateTax

7. Procedure equivalent:
   GetStudentsByStatus
""")


# ============================================================
# CLOSE DATABASE
# ============================================================

conn.close()

print("\n======================================")
print("Assessment 3 completed successfully!")
print("Database connection closed.")
print("======================================")