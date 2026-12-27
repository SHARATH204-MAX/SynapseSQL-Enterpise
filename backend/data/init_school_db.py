"""Generate a rich SQLite school database (school.db) with 550+ students.

Run:
    python backend/data/init_school_db.py
"""

from datetime import date, timedelta
from pathlib import Path
import random
import sqlite3

DB_PATH = Path(__file__).parent / "school.db"
RNG = random.Random(202)

STUDENT_COUNT = 550
TEACHER_COUNT = 32

GRADES = [
    (1, "Grade 6", "A", "Room 101"),
    (2, "Grade 6", "B", "Room 102"),
    (3, "Grade 7", "A", "Room 103"),
    (4, "Grade 7", "B", "Room 104"),
    (5, "Grade 8", "A", "Room 201"),
    (6, "Grade 8", "B", "Room 202"),
    (7, "Grade 9", "A", "Room 203"),
    (8, "Grade 9", "B", "Room 204"),
    (9, "Grade 10", "A", "Room 301"),
    (10, "Grade 10", "B", "Room 302"),
    (11, "Grade 11", "Science", "Room 303"),
    (12, "Grade 11", "Commerce", "Room 304"),
    (13, "Grade 12", "Science", "Room 401"),
    (14, "Grade 12", "Commerce", "Room 402"),
]

GRADE_AGE = {
    "Grade 6": (11, 12),
    "Grade 7": (12, 13),
    "Grade 8": (13, 14),
    "Grade 9": (14, 15),
    "Grade 10": (15, 16),
    "Grade 11": (16, 17),
    "Grade 12": (17, 18),
}

SUBJECTS = [
    (1, "Mathematics", "Core", 100),
    (2, "Science", "Core", 100),
    (3, "English", "Language", 100),
    (4, "Social Studies", "Core", 100),
    (5, "Computer Science", "Elective", 100),
    (6, "Hindi", "Language", 100),
    (7, "Physics", "Science", 100),
    (8, "Chemistry", "Science", 100),
    (9, "Accountancy", "Commerce", 100),
    (10, "Economics", "Commerce", 100),
]

FIRST_NAMES_MALE = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
    "Krishna", "Ishaan", "Shaurya", "Atharv", "Advik", "Pranav", "Kabir",
    "Rohan", "Karthik", "Nikhil", "Siddharth", "Rahul", "Dev", "Yash", "Harsh",
    "Varun", "Kunal", "Ritesh", "Ankit", "Farhan", "Sameer", "Daniel", "Raghav",
]

FIRST_NAMES_FEMALE = [
    "Aadhya", "Diya", "Saanvi", "Ananya", "Aarohi", "Pari", "Anvi", "Myra",
    "Riya", "Kavya", "Ira", "Navya", "Meera", "Bhavya", "Sneha", "Priya",
    "Pooja", "Neha", "Shreya", "Divya", "Isha", "Aditi", "Tanvi", "Nandini",
    "Simran", "Kriti", "Nisha", "Swati", "Pallavi", "Ayesha", "Zoya", "Grace",
]

LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Reddy", "Nair", "Iyer", "Rao", "Kulkarni",
    "Deshmukh", "Joshi", "Mehta", "Gupta", "Agarwal", "Malhotra", "Kapoor",
    "Singh", "Kumar", "Das", "Bose", "Banerjee", "Patil", "Jain", "Bhat",
    "Hegde", "Shetty", "Menon", "Pillai", "Subramanian", "Gowda", "Naidu",
    "Mishra", "Pandey", "Tiwari", "Saxena", "Khan", "Siddiqui", "Fernandes",
    "Thomas", "Mathew", "Kaur",
]

CITIES = ["Bengaluru", "Mysuru", "Hubballi", "Mangaluru", "Pune", "Hyderabad", "Chennai"]
FEE_STATUS = ["Paid", "Paid", "Paid", "Pending", "Partial"]
TERMS = ["Midterm", "Final"]
CLUBS = ["Robotics", "Music", "Debate", "Cricket", "Football", "Art", "Coding", "Drama", "None"]


def letter_grade(marks: int) -> str:
    if marks >= 90:
        return "A+"
    if marks >= 80:
        return "A"
    if marks >= 70:
        return "B+"
    if marks >= 60:
        return "B"
    if marks >= 50:
        return "C"
    if marks >= 40:
        return "D"
    return "F"


def create_schema(cur: sqlite3.Cursor) -> None:
    cur.execute("PRAGMA foreign_keys = OFF;")
    cur.executescript("""
    DROP TABLE IF EXISTS EXAM_RESULTS;
    DROP TABLE IF EXISTS STUDENTS;
    DROP TABLE IF EXISTS CLASSES;
    DROP TABLE IF EXISTS TEACHERS;
    DROP TABLE IF EXISTS SUBJECTS;

    CREATE TABLE SUBJECTS (
        SUBJECT_ID INTEGER PRIMARY KEY,
        SUBJECT_NAME TEXT NOT NULL UNIQUE,
        CATEGORY TEXT NOT NULL,
        MAX_MARKS INTEGER NOT NULL
    );

    CREATE TABLE TEACHERS (
        TEACHER_ID INTEGER PRIMARY KEY,
        FULL_NAME TEXT NOT NULL,
        SUBJECT_ID INTEGER NOT NULL,
        EXPERIENCE_YEARS INTEGER NOT NULL,
        QUALIFICATION TEXT NOT NULL,
        EMAIL TEXT NOT NULL,
        PHONE TEXT NOT NULL,
        SALARY INTEGER NOT NULL,
        FOREIGN KEY (SUBJECT_ID) REFERENCES SUBJECTS(SUBJECT_ID)
    );

    CREATE TABLE CLASSES (
        CLASS_ID INTEGER PRIMARY KEY,
        GRADE_LEVEL TEXT NOT NULL,
        SECTION TEXT NOT NULL,
        ROOM_NUMBER TEXT NOT NULL,
        CLASS_TEACHER_ID INTEGER NOT NULL,
        FOREIGN KEY (CLASS_TEACHER_ID) REFERENCES TEACHERS(TEACHER_ID)
    );

    CREATE TABLE STUDENTS (
        STUDENT_ID INTEGER PRIMARY KEY,
        ROLL_NUMBER TEXT NOT NULL UNIQUE,
        FULL_NAME TEXT NOT NULL,
        AGE INTEGER NOT NULL,
        GENDER TEXT NOT NULL,
        CLASS_ID INTEGER NOT NULL,
        GUARDIAN_NAME TEXT NOT NULL,
        GUARDIAN_PHONE TEXT NOT NULL,
        CITY TEXT NOT NULL,
        ADMISSION_DATE TEXT NOT NULL,
        ATTENDANCE_PCT REAL NOT NULL,
        FEE_STATUS TEXT NOT NULL,
        CLUB TEXT NOT NULL,
        TRANSPORT_BUS TEXT NOT NULL,
        FOREIGN KEY (CLASS_ID) REFERENCES CLASSES(CLASS_ID)
    );

    CREATE TABLE EXAM_RESULTS (
        RESULT_ID INTEGER PRIMARY KEY,
        STUDENT_ID INTEGER NOT NULL,
        SUBJECT_ID INTEGER NOT NULL,
        TERM TEXT NOT NULL,
        EXAM_DATE TEXT NOT NULL,
        MARKS INTEGER NOT NULL,
        GRADE TEXT NOT NULL,
        FOREIGN KEY (STUDENT_ID) REFERENCES STUDENTS(STUDENT_ID),
        FOREIGN KEY (SUBJECT_ID) REFERENCES SUBJECTS(SUBJECT_ID)
    );
    """)
    cur.execute("PRAGMA foreign_keys = ON;")


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(str(DB_PATH))
    cur = conn.cursor()
    create_schema(cur)

    # 1. Subjects
    cur.executemany("INSERT INTO SUBJECTS VALUES (?, ?, ?, ?)", SUBJECTS)

    # 2. Teachers (32 rows)
    teachers = []
    quals = ["M.Sc, B.Ed", "M.A, B.Ed", "MCA, B.Ed", "M.Com, B.Ed", "Ph.D", "B.Tech, B.Ed"]
    for tid in range(1, TEACHER_COUNT + 1):
        gender = RNG.choice(["M", "F"])
        first = RNG.choice(FIRST_NAMES_MALE if gender == "M" else FIRST_NAMES_FEMALE)
        last = RNG.choice(LAST_NAMES)
        prefix = "Mr." if gender == "M" else "Ms."
        name = f"{prefix} {first} {last}"
        subject_id = ((tid - 1) % len(SUBJECTS)) + 1
        exp = RNG.randint(2, 22)
        qual = RNG.choice(quals)
        email = f"{first}.{last}.{tid}@school.example.com".lower()
        phone = f"+91-92000{tid:05d}"
        salary = RNG.randint(35, 85) * 1000
        teachers.append((tid, name, subject_id, exp, qual, email, phone, salary))

    cur.executemany("INSERT INTO TEACHERS VALUES (?, ?, ?, ?, ?, ?, ?, ?)", teachers)

    # 3. Classes (14 rows)
    classes = []
    for idx, (cid, grade_level, section, room) in enumerate(GRADES):
        teacher_id = (idx % TEACHER_COUNT) + 1
        classes.append((cid, grade_level, section, room, teacher_id))
    cur.executemany("INSERT INTO CLASSES VALUES (?, ?, ?, ?, ?)", classes)

    # 4. Students (550 rows)
    students = []
    exam_results = []
    result_id = 1
    bus_routes = ["Route A", "Route B", "Route C", "Route D", "Self"]

    for sid in range(1, STUDENT_COUNT + 1):
        cls_row = RNG.choice(GRADES)
        class_id, grade_level, section, _ = cls_row
        age_min, age_max = GRADE_AGE[grade_level]

        gender = RNG.choice(["Male", "Female"])
        first = RNG.choice(FIRST_NAMES_MALE if gender == "Male" else FIRST_NAMES_FEMALE)
        last = RNG.choice(LAST_NAMES)
        full_name = f"{first} {last}"
        guardian_first = RNG.choice(FIRST_NAMES_MALE + FIRST_NAMES_FEMALE)
        guardian_name = f"{guardian_first} {last}"
        age = RNG.randint(age_min, age_max)
        roll_no = f"SCH{class_id:02d}{sid:04d}"
        city = RNG.choice(CITIES)
        adm_date = date(2020, 6, 1) + timedelta(days=RNG.randint(0, 1800))
        attendance = round(RNG.uniform(68.0, 99.5), 1)
        fee_status = RNG.choice(FEE_STATUS)
        club = RNG.choice(CLUBS)
        bus = RNG.choice(bus_routes)

        students.append((
            sid, roll_no, full_name, age, gender, class_id,
            guardian_name, f"+91-93000{sid:05d}", city,
            adm_date.isoformat(), attendance, fee_status, club, bus,
        ))

        # Choose 4 relevant subjects per student
        if section == "Science":
            subj_ids = [1, 3, 7, 8]  # Math, English, Physics, Chemistry
        elif section == "Commerce":
            subj_ids = [1, 3, 9, 10]  # Math, English, Accountancy, Economics
        else:
            subj_ids = [1, 2, 3, 4]  # Math, Science, English, Social Studies

        # Generate Midterm + Final marks (4 * 2 * 550 = 4,400 rows — or 1 term = 2,200 rows)
        ability = RNG.gauss(74, 13)
        for term in TERMS:
            exam_dt = date(2026, 3, 15) if term == "Midterm" else date(2026, 10, 20)
            for subj_id in subj_ids:
                raw_marks = int(round(RNG.gauss(ability + (3 if term == "Final" else 0), 9)))
                marks = max(25, min(100, raw_marks))
                exam_results.append((
                    result_id, sid, subj_id, term,
                    exam_dt.isoformat(), marks, letter_grade(marks),
                ))
                result_id += 1

    cur.executemany(
        "INSERT INTO STUDENTS VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        students,
    )
    cur.executemany(
        "INSERT INTO EXAM_RESULTS VALUES (?, ?, ?, ?, ?, ?, ?)",
        exam_results,
    )

    conn.commit()
    print(f"Created {DB_PATH} ({DB_PATH.stat().st_size:,} bytes)")
    for table in ["SUBJECTS", "TEACHERS", "CLASSES", "STUDENTS", "EXAM_RESULTS"]:
        count = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  - {table}: {count} rows")
    conn.close()


if __name__ == "__main__":
    main()
