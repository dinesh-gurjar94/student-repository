import sqlite3
import hashlib
from pathlib import Path

DB_PATH = Path(__file__).parent / "database" / "smart_campus.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def connect():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def hash_password(password):
    # For this classroom/demo project. Use bcrypt/argon2 for production systems.
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def init_db():
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            course TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin','student')),
            student_id INTEGER UNIQUE,
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Present','Absent','Late')),
            marked_by TEXT,
            UNIQUE(student_id, attendance_date),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS notices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'General',
            posted_by TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        """)
        conn.execute(
            "INSERT OR IGNORE INTO users(username,password_hash,role) VALUES(?,?,?)",
            ("admin", hash_password("admin123"), "admin")
        )

def authenticate(username, password):
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE username=? AND password_hash=?",
            (username.strip(), hash_password(password))
        ).fetchone()
        return dict(row) if row else None

def add_student(student_code, name, email, phone, course, password):
    with connect() as conn:
        cur = conn.execute(
            """INSERT INTO students(student_code,name,email,phone,course)
               VALUES(?,?,?,?,?)""",
            (student_code.strip(), name.strip(), email.strip(), phone.strip(), course.strip())
        )
        student_id = cur.lastrowid
        conn.execute(
            """INSERT INTO users(username,password_hash,role,student_id)
               VALUES(?,?,?,?)""",
            (student_code.strip(), hash_password(password), "student", student_id)
        )

def get_students():
    with connect() as conn:
        return conn.execute("SELECT * FROM students ORDER BY name").fetchall()

def delete_student(student_id):
    with connect() as conn:
        conn.execute("DELETE FROM users WHERE student_id=?", (student_id,))
        conn.execute("DELETE FROM students WHERE id=?", (student_id,))

def save_attendance(student_id, attendance_date, status, marked_by):
    with connect() as conn:
        conn.execute("""
            INSERT INTO attendance(student_id,attendance_date,status,marked_by)
            VALUES(?,?,?,?)
            ON CONFLICT(student_id,attendance_date)
            DO UPDATE SET status=excluded.status, marked_by=excluded.marked_by
        """, (student_id, str(attendance_date), status, marked_by))

def get_attendance(start_date=None, end_date=None, student_id=None):
    query = """
        SELECT a.id, s.student_code, s.name, s.course,
               a.attendance_date, a.status, a.marked_by, a.student_id
        FROM attendance a
        JOIN students s ON s.id=a.student_id
        WHERE 1=1
    """
    params = []
    if start_date:
        query += " AND a.attendance_date >= ?"
        params.append(str(start_date))
    if end_date:
        query += " AND a.attendance_date <= ?"
        params.append(str(end_date))
    if student_id:
        query += " AND a.student_id = ?"
        params.append(student_id)
    query += " ORDER BY a.attendance_date DESC, s.name"
    with connect() as conn:
        return conn.execute(query, params).fetchall()

def add_notice(title, message, category, posted_by):
    with connect() as conn:
        conn.execute(
            "INSERT INTO notices(title,message,category,posted_by) VALUES(?,?,?,?)",
            (title.strip(), message.strip(), category, posted_by)
        )

def get_notices():
    with connect() as conn:
        return conn.execute(
            "SELECT * FROM notices ORDER BY created_at DESC, id DESC"
        ).fetchall()

def delete_notice(notice_id):
    with connect() as conn:
        conn.execute("DELETE FROM notices WHERE id=?", (notice_id,))

def get_student_by_user(student_id):
    with connect() as conn:
        return conn.execute(
            "SELECT * FROM students WHERE id=?", (student_id,)
        ).fetchone()
