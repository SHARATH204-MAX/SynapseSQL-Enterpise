"""Generate a rich SQLite hospital database (hospital.db) with 550+ patients.

Run:
    python backend/data/init_hospital_db.py
"""

from datetime import date, timedelta
from pathlib import Path
import random
import sqlite3

DB_PATH = Path(__file__).parent / "hospital.db"
RNG = random.Random(42)

PATIENT_COUNT = 550
APPOINTMENT_COUNT = 800

DEPARTMENTS = [
    (1, "Cardiology", 3, "Dr. Rajesh Kulkarni", 45),
    (2, "Neurology", 4, "Dr. Meera Nair", 32),
    (3, "Orthopedics", 2, "Dr. Vikram Deshmukh", 40),
    (4, "Pediatrics", 1, "Dr. Ananya Rao", 35),
    (5, "Oncology", 5, "Dr. Sanjay Mehta", 28),
    (6, "Dermatology", 2, "Dr. Priya Iyer", 20),
    (7, "Pulmonology", 3, "Dr. Arjun Sharma", 30),
    (8, "Gastroenterology", 4, "Dr. Kavita Joshi", 26),
    (9, "ENT", 1, "Dr. Rohan Verma", 18),
    (10, "General Medicine", 1, "Dr. Sneha Patil", 50),
]

# (dept_id, specialization, disease_list, age_min, age_max)
DEPT_METADATA = {
    1: (
        "Cardiologist",
        [
            "Hypertension",
            "Coronary Artery Disease",
            "Arrhythmia",
            "Heart Failure",
            "Atrial Fibrillation",
            "Angina Pectoris",
        ],
        30,
        85,
    ),
    2: (
        "Neurologist",
        [
            "Migraine",
            "Epilepsy",
            "Ischemic Stroke",
            "Parkinson's Disease",
            "Peripheral Neuropathy",
            "Vertigo",
        ],
        18,
        86,
    ),
    3: (
        "Orthopedic Surgeon",
        [
            "Osteoarthritis",
            "Lumbar Spondylosis",
            "Knee Ligament Tear",
            "Radius Fracture",
            "Rheumatoid Arthritis",
            "Slip Disc",
        ],
        12,
        82,
    ),
    4: (
        "Pediatrician",
        [
            "Childhood Asthma",
            "Viral Fever",
            "Acute Bronchitis",
            "Ear Infection",
            "Seasonal Flu",
            "Chickenpox",
        ],
        1,
        17,
    ),
    5: (
        "Oncologist",
        [
            "Breast Cancer",
            "Lung Carcinoma",
            "Lymphoma",
            "Colorectal Cancer",
            "Leukemia",
        ],
        28,
        84,
    ),
    6: (
        "Dermatologist",
        [
            "Eczema",
            "Psoriasis",
            "Fungal Infection",
            "Chronic Urticaria",
            "Acne Vulgaris",
            "Contact Dermatitis",
        ],
        10,
        72,
    ),
    7: (
        "Pulmonologist",
        [
            "COPD",
            "Pneumonia",
            "Bronchial Asthma",
            "Tuberculosis",
            "Sleep Apnea",
            "Pleural Effusion",
        ],
        18,
        84,
    ),
    8: (
        "Gastroenterologist",
        [
            "GERD",
            "Peptic Ulcer",
            "Fatty Liver Disease",
            "Irritable Bowel Syndrome",
            "Acute Gastritis",
            "Gallstones",
        ],
        16,
        78,
    ),
    9: (
        "ENT Specialist",
        [
            "Sinusitis",
            "Tonsillitis",
            "Allergic Rhinitis",
            "Deviated Septum",
            "Laryngitis",
            "Otitis Media",
        ],
        6,
        70,
    ),
    10: (
        "General Physician",
        [
            "Type 2 Diabetes",
            "Viral Fever",
            "Hypothyroidism",
            "Dengue Fever",
            "Anemia",
            "Urinary Tract Infection",
            "Typhoid",
        ],
        14,
        80,
    ),
}

FIRST_NAMES_MALE = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
    "Krishna", "Ishaan", "Shaurya", "Atharv", "Advik", "Pranav", "Kabir",
    "Rohan", "Karthik", "Nikhil", "Siddharth", "Rahul", "Amit", "Suresh",
    "Manoj", "Deepak", "Harsh", "Varun", "Kunal", "Ritesh", "Prateek", "Yash",
    "Tarun", "Akash", "Gaurav", "Nitin", "Pankaj", "Sanjay", "Ramesh", "Vijay",
    "Mohit", "Ankit", "Farhan", "Sameer", "Imran", "Zaid", "Daniel", "Samuel",
    "Joseph", "David", "Raghav", "Dev",
]

FIRST_NAMES_FEMALE = [
    "Aadhya", "Diya", "Saanvi", "Ananya", "Aarohi", "Pari", "Anvi", "Myra",
    "Riya", "Kavya", "Ira", "Navya", "Meera", "Bhavya", "Sneha", "Priya",
    "Pooja", "Neha", "Shreya", "Divya", "Isha", "Aditi", "Tanvi", "Nandini",
    "Simran", "Kriti", "Nisha", "Sonia", "Swati", "Komal", "Rekha", "Geeta",
    "Sunita", "Lakshmi", "Radha", "Pallavi", "Shruti", "Bhavana", "Chaitra",
    "Keerthi", "Deepika", "Aishwarya", "Ayesha", "Zoya", "Maria", "Grace",
    "Hannah", "Trisha", "Mansi", "Ritika",
]

LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Reddy", "Nair", "Iyer", "Rao", "Kulkarni",
    "Deshmukh", "Joshi", "Mehta", "Gupta", "Agarwal", "Malhotra", "Kapoor",
    "Singh", "Kumar", "Das", "Bose", "Banerjee", "Chatterjee", "Mukherjee",
    "Patil", "Jain", "Bhat", "Hegde", "Shetty", "Menon", "Pillai", "Subramanian",
    "Gowda", "Naidu", "Choudhary", "Mishra", "Pandey", "Tiwari", "Saxena",
    "Bansal", "Chopra", "Sinha", "Khan", "Siddiqui", "Ansari", "Fernandes",
    "D'Souza", "Thomas", "Mathew", "George", "Kaur", "Gill",
]

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
BLOOD_WEIGHTS = [24, 5, 28, 5, 7, 2, 24, 5]

CITIES = [
    "Bengaluru", "Mumbai", "Hyderabad", "Chennai", "Pune", "Delhi",
    "Kolkata", "Ahmedabad", "Jaipur", "Kochi", "Mysuru", "Coimbatore",
    "Nagpur", "Indore", "Lucknow", "Bhopal", "Surat", "Visakhapatnam",
]

STREETS = [
    "MG Road", "Indiranagar", "Jayanagar", "Park Street", "Banjara Hills",
    "Anna Nagar", "Koregaon Park", "Koramangala", "Whitefield", "Andheri West",
    "HSR Layout", "Salt Lake", "Gachibowli", "Civil Lines", "Rajajinagar",
    "Malleshwaram", "Powai", "Shivaji Nagar", "Adyar", "Viman Nagar",
]

INSURANCE_PROVIDERS = [
    "Star Health", "HDFC ERGO", "ICICI Lombard", "Niva Bupa",
    "Bajaj Allianz", "Care Health", "Ayushman Bharat", "Self-Pay",
]

INSURANCE_WEIGHTS = [18, 14, 14, 10, 8, 10, 11, 15]

ALLERGIES = [
    "None", "None", "None", "None", "Penicillin", "Dust Mites", "Pollen",
    "Sulfa Drugs", "Aspirin", "Shellfish", "Peanuts", "Latex", "Ibuprofen",
]

SEVERITIES = ["Mild", "Moderate", "Severe", "Critical"]
SEVERITY_WEIGHTS = [38, 38, 18, 6]

VISIT_TYPES = ["OPD", "Follow-up", "Emergency", "Inpatient"]
VISIT_WEIGHTS = [48, 28, 14, 10]

APPT_STATUSES = ["Completed", "Scheduled", "Cancelled"]
APPT_STATUS_WEIGHTS = [74, 18, 8]

PAYMENT_METHODS = ["UPI", "Card", "Insurance", "Cash"]

DIAGNOSIS_TEMPLATES = [
    "Initial clinical assessment completed for {disease}; medication prescribed.",
    "Patient reported persistent symptoms of {disease}; advised lab tests and rest.",
    "Routine follow-up for {disease}; vitals stable and dosage adjusted.",
    "Imaging and blood panel reviewed for {disease}; continue current care plan.",
    "Referred to specialist monitoring for {disease}; review scheduled in 2 weeks.",
    "Acute episode of {disease} stabilized; discharge advice provided.",
]


def fake_phone(index: int) -> str:
    # Clearly synthetic non-personal range starting with 90000
    return f"+91-90000{index:05d}"


def build_doctors():
    doctors = []
    doc_id = 1
    used_names = set()
    # 2 to 3 doctors per department (25 total)
    dept_counts = {1: 3, 2: 2, 3: 3, 4: 3, 5: 2, 6: 2, 7: 2, 8: 2, 9: 2, 10: 4}
    for dept_id, head_name in [(d[0], d[3]) for d in DEPARTMENTS]:
        spec = DEPT_METADATA[dept_id][0]
        count = dept_counts[dept_id]
        for i in range(count):
            if i == 0:
                name = head_name
                exp = RNG.randint(14, 24)
            else:
                while True:
                    gender = RNG.choice(["M", "F"])
                    first = RNG.choice(FIRST_NAMES_MALE if gender == "M" else FIRST_NAMES_FEMALE)
                    last = RNG.choice(LAST_NAMES)
                    name = f"Dr. {first} {last}"
                    if name not in used_names:
                        break
                exp = RNG.randint(4, 18)
            used_names.add(name)
            slug = name.lower().replace("dr. ", "").replace(" ", ".").replace("'", "")
            fee = RNG.choice([500, 600, 700, 800, 1000, 1200, 1500])
            doctors.append((
                doc_id,
                name,
                spec,
                f"+91-80000{doc_id:05d}",
                f"{slug}@hospital.example.com",
                exp,
                fee,
                dept_id,
            ))
            doc_id += 1
    return doctors


def create_schema(cur: sqlite3.Cursor) -> None:
    cur.execute("PRAGMA foreign_keys = OFF;")
    cur.executescript("""
    DROP TABLE IF EXISTS BILLING;
    DROP TABLE IF EXISTS APPOINTMENTS;
    DROP TABLE IF EXISTS PATIENTS;
    DROP TABLE IF EXISTS DOCTORS;
    DROP TABLE IF EXISTS DEPARTMENTS;

    CREATE TABLE DEPARTMENTS (
        DEPARTMENT_ID INTEGER PRIMARY KEY,
        DEPT_NAME TEXT NOT NULL UNIQUE,
        FLOOR_NUMBER INTEGER NOT NULL,
        HEAD_DOCTOR TEXT NOT NULL,
        BED_CAPACITY INTEGER NOT NULL
    );

    CREATE TABLE DOCTORS (
        DOCTOR_ID INTEGER PRIMARY KEY,
        DOCTOR_NAME TEXT NOT NULL,
        SPECIALIZATION TEXT NOT NULL,
        PHONE TEXT NOT NULL,
        EMAIL TEXT NOT NULL,
        EXPERIENCE_YEARS INTEGER NOT NULL,
        CONSULTATION_FEE INTEGER NOT NULL,
        DEPARTMENT_ID INTEGER NOT NULL,
        FOREIGN KEY (DEPARTMENT_ID) REFERENCES DEPARTMENTS(DEPARTMENT_ID)
    );

    CREATE TABLE PATIENTS (
        PATIENT_ID INTEGER PRIMARY KEY,
        FULL_NAME TEXT NOT NULL,
        AGE INTEGER NOT NULL,
        GENDER TEXT NOT NULL,
        BLOOD_GROUP TEXT NOT NULL,
        PHONE_NUMBER TEXT NOT NULL,
        EMAIL TEXT NOT NULL,
        CITY TEXT NOT NULL,
        ADDRESS TEXT NOT NULL,
        EMERGENCY_CONTACT TEXT NOT NULL,
        PRIMARY_DISEASE TEXT NOT NULL,
        SEVERITY TEXT NOT NULL,
        REGISTRATION_DATE TEXT NOT NULL,
        INSURANCE_PROVIDER TEXT NOT NULL,
        ALLERGIES TEXT NOT NULL,
        ASSIGNED_DOCTOR_ID INTEGER NOT NULL,
        FOREIGN KEY (ASSIGNED_DOCTOR_ID) REFERENCES DOCTORS(DOCTOR_ID)
    );

    CREATE TABLE APPOINTMENTS (
        APPOINTMENT_ID INTEGER PRIMARY KEY,
        PATIENT_ID INTEGER NOT NULL,
        DOCTOR_ID INTEGER NOT NULL,
        DEPARTMENT_ID INTEGER NOT NULL,
        APPOINTMENT_DATE TEXT NOT NULL,
        VISIT_TYPE TEXT NOT NULL,
        STATUS TEXT NOT NULL,
        DIAGNOSIS_NOTES TEXT NOT NULL,
        ROOM_NUMBER TEXT NOT NULL,
        FOREIGN KEY (PATIENT_ID) REFERENCES PATIENTS(PATIENT_ID),
        FOREIGN KEY (DOCTOR_ID) REFERENCES DOCTORS(DOCTOR_ID),
        FOREIGN KEY (DEPARTMENT_ID) REFERENCES DEPARTMENTS(DEPARTMENT_ID)
    );

    CREATE TABLE BILLING (
        BILL_ID INTEGER PRIMARY KEY,
        PATIENT_ID INTEGER NOT NULL,
        APPOINTMENT_ID INTEGER NOT NULL,
        BILL_DATE TEXT NOT NULL,
        CONSULTATION_COST REAL NOT NULL,
        MEDICATION_COST REAL NOT NULL,
        ROOM_CHARGES REAL NOT NULL,
        TOTAL_AMOUNT REAL NOT NULL,
        PAYMENT_STATUS TEXT NOT NULL,
        PAYMENT_METHOD TEXT NOT NULL,
        FOREIGN KEY (PATIENT_ID) REFERENCES PATIENTS(PATIENT_ID),
        FOREIGN KEY (APPOINTMENT_ID) REFERENCES APPOINTMENTS(APPOINTMENT_ID)
    );
    """)
    cur.execute("PRAGMA foreign_keys = ON;")


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(str(DB_PATH))
    cur = conn.cursor()
    create_schema(cur)

    # 1. Departments
    cur.executemany(
        "INSERT INTO DEPARTMENTS VALUES (?, ?, ?, ?, ?)",
        DEPARTMENTS,
    )

    # 2. Doctors
    doctors = build_doctors()
    cur.executemany(
        "INSERT INTO DOCTORS VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        doctors,
    )
    doctors_by_id = {d[0]: d for d in doctors}

    # 3. Patients (550 synthetic patient records)
    start_reg = date(2024, 1, 1)
    patients = []
    patient_info = {}
    for pid in range(1, PATIENT_COUNT + 1):
        doctor = RNG.choice(doctors)
        doctor_id, _, _, _, _, _, doc_fee, dept_id = doctor
        _, diseases, age_min, age_max = DEPT_METADATA[dept_id]

        gender = RNG.choice(["Male", "Female"])
        first = RNG.choice(FIRST_NAMES_MALE if gender == "Male" else FIRST_NAMES_FEMALE)
        last = RNG.choice(LAST_NAMES)
        full_name = f"{first} {last}"
        age = RNG.randint(age_min, age_max)
        blood_group = RNG.choices(BLOOD_GROUPS, weights=BLOOD_WEIGHTS, k=1)[0]
        phone = fake_phone(pid)
        email_slug = f"{first}.{last}.{pid}".lower().replace("'", "")
        email = f"{email_slug}@example.com"
        city = RNG.choice(CITIES)
        house_no = RNG.randint(10, 480)
        street = RNG.choice(STREETS)
        address = f"{house_no}, {street}, {city}"
        emergency_contact = fake_phone(10000 + pid)
        disease = RNG.choice(diseases)
        severity = RNG.choices(SEVERITIES, weights=SEVERITY_WEIGHTS, k=1)[0]
        reg_date = start_reg + timedelta(days=RNG.randint(0, 720))
        insurance = RNG.choices(INSURANCE_PROVIDERS, weights=INSURANCE_WEIGHTS, k=1)[0]
        allergies = RNG.choice(ALLERGIES)

        patients.append((
            pid,
            full_name,
            age,
            gender,
            blood_group,
            phone,
            email,
            city,
            address,
            emergency_contact,
            disease,
            severity,
            reg_date.isoformat(),
            insurance,
            allergies,
            doctor_id,
        ))
        patient_info[pid] = {
            "disease": disease,
            "doctor_id": doctor_id,
            "dept_id": dept_id,
            "reg_date": reg_date,
            "insurance": insurance,
            "fee": doc_fee,
        }

    cur.executemany(
        "INSERT INTO PATIENTS VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        patients,
    )

    # 4. Appointments (ensure every patient has at least 1, plus 250 follow-ups = 800 total)
    appointments = []
    billing_rows = []
    bill_id = 1
    max_date = date(2026, 12, 20)

    patient_ids_for_appts = list(range(1, PATIENT_COUNT + 1)) + [
        RNG.randint(1, PATIENT_COUNT) for _ in range(APPOINTMENT_COUNT - PATIENT_COUNT)
    ]
    RNG.shuffle(patient_ids_for_appts)

    for appt_id, pid in enumerate(patient_ids_for_appts, start=1):
        info = patient_info[pid]
        doctor_id = info["doctor_id"]
        dept_id = info["dept_id"]
        disease = info["disease"]
        reg_date = info["reg_date"]
        floor = DEPARTMENTS[dept_id - 1][2]

        days_span = max((max_date - reg_date).days, 1)
        appt_date = reg_date + timedelta(days=RNG.randint(0, min(days_span, 365)))
        visit_type = RNG.choices(VISIT_TYPES, weights=VISIT_WEIGHTS, k=1)[0]
        status = RNG.choices(APPT_STATUSES, weights=APPT_STATUS_WEIGHTS, k=1)[0]
        notes = RNG.choice(DIAGNOSIS_TEMPLATES).format(disease=disease)
        room_no = f"{floor}{RNG.randint(1, 25):02d}"

        appointments.append((
            appt_id,
            pid,
            doctor_id,
            dept_id,
            appt_date.isoformat(),
            visit_type,
            status,
            notes,
            room_no,
        ))

        # 5. Billing for every completed appointment
        if status == "Completed":
            consult = float(doctors_by_id[doctor_id][6])
            if visit_type == "OPD":
                med_cost = float(RNG.randint(250, 2200))
                room_charges = 0.0
            elif visit_type == "Follow-up":
                consult = round(consult * 0.6, 2)
                med_cost = float(RNG.randint(150, 1500))
                room_charges = 0.0
            elif visit_type == "Emergency":
                consult = round(consult * 1.5, 2)
                med_cost = float(RNG.randint(1500, 9500))
                room_charges = float(RNG.choice([2500, 4000, 6000]))
            else:  # Inpatient
                nights = RNG.randint(2, 10)
                med_cost = float(RNG.randint(2500, 18000))
                room_charges = float(nights * RNG.choice([3000, 4500, 6500, 9000]))

            total = round(consult + med_cost + room_charges, 2)
            if info["insurance"] == "Self-Pay":
                pay_status = RNG.choices(["Paid", "Pending", "Partial"], weights=[72, 18, 10], k=1)[0]
                pay_method = RNG.choice(["UPI", "Card", "Cash"])
            else:
                pay_status = RNG.choices(["Insurance Claimed", "Paid", "Pending"], weights=[55, 30, 15], k=1)[0]
                pay_method = "Insurance" if pay_status == "Insurance Claimed" else RNG.choice(PAYMENT_METHODS)

            billing_rows.append((
                bill_id,
                pid,
                appt_id,
                appt_date.isoformat(),
                consult,
                med_cost,
                room_charges,
                total,
                pay_status,
                pay_method,
            ))
            bill_id += 1

    cur.executemany(
        "INSERT INTO APPOINTMENTS VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        appointments,
    )
    cur.executemany(
        "INSERT INTO BILLING VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        billing_rows,
    )

    conn.commit()

    # Print summary counts
    print(f"Created {DB_PATH} ({DB_PATH.stat().st_size:,} bytes)")
    for table in ["DEPARTMENTS", "DOCTORS", "PATIENTS", "APPOINTMENTS", "BILLING"]:
        count = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  - {table}: {count} rows")

    conn.close()


if __name__ == "__main__":
    main()
