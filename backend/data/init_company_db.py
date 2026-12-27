"""Generate a rich SQLite company database (company.db) with 550+ employees.

Run:
    python backend/data/init_company_db.py
"""

from datetime import date, timedelta
from pathlib import Path
import random
import sqlite3

DB_PATH = Path(__file__).parent / "company.db"
RNG = random.Random(101)

EMPLOYEE_COUNT = 550
PROJECT_COUNT = 60
ORDER_COUNT = 750

DEPARTMENTS = [
    (1, "Engineering", "Bengaluru", 45000000),
    (2, "Data & AI", "Bengaluru", 28000000),
    (3, "Sales", "Mumbai", 32000000),
    (4, "Marketing", "Mumbai", 18000000),
    (5, "Product", "Hyderabad", 20000000),
    (6, "Finance", "Delhi", 15000000),
    (7, "Human Resources", "Pune", 10000000),
    (8, "Customer Support", "Chennai", 14000000),
    (9, "Operations", "Pune", 22000000),
    (10, "Legal & Compliance", "Delhi", 12000000),
]

DEPT_ROLES = {
    1: [("Software Engineer", 800000, 1800000), ("Senior Engineer", 1600000, 3000000), ("DevOps Engineer", 1000000, 2200000), ("QA Engineer", 650000, 1400000), ("Engineering Manager", 2800000, 4500000)],
    2: [("Data Analyst", 700000, 1500000), ("Data Scientist", 1400000, 2800000), ("ML Engineer", 1600000, 3200000), ("BI Developer", 900000, 1700000), ("Data Architect", 2600000, 4200000)],
    3: [("Account Executive", 650000, 1400000), ("Sales Lead", 1200000, 2200000), ("Business Development Rep", 550000, 1100000), ("Regional Sales Manager", 2000000, 3600000)],
    4: [("Content Strategist", 600000, 1200000), ("Performance Marketer", 750000, 1500000), ("Brand Manager", 1200000, 2300000), ("SEO Specialist", 550000, 1050000)],
    5: [("Product Analyst", 800000, 1600000), ("Product Manager", 1600000, 3200000), ("UI/UX Designer", 900000, 1900000), ("UX Researcher", 1000000, 2000000)],
    6: [("Accountant", 550000, 1100000), ("Financial Analyst", 850000, 1700000), ("Payroll Specialist", 600000, 1150000), ("Finance Manager", 1800000, 3000000)],
    7: [("HR Executive", 500000, 950000), ("Talent Acquisition Specialist", 650000, 1300000), ("HR Business Partner", 1200000, 2100000), ("HR Manager", 1700000, 2800000)],
    8: [("Support Specialist", 400000, 800000), ("Technical Support Engineer", 600000, 1200000), ("Customer Success Manager", 1000000, 1900000), ("Support Lead", 1200000, 2000000)],
    9: [("Operations Executive", 500000, 950000), ("Supply Chain Analyst", 750000, 1450000), ("Logistics Coordinator", 600000, 1150000), ("Operations Manager", 1600000, 2700000)],
    10: [("Legal Counsel", 1300000, 2500000), ("Compliance Analyst", 800000, 1500000), ("Contract Specialist", 900000, 1650000)],
}

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Arjun", "Rohan", "Karthik", "Nikhil", "Siddharth",
    "Rahul", "Amit", "Suresh", "Manoj", "Deepak", "Harsh", "Varun", "Kunal",
    "Prateek", "Yash", "Tarun", "Akash", "Gaurav", "Nitin", "Sanjay", "Vijay",
    "Mohit", "Ankit", "Farhan", "Sameer", "Daniel", "Samuel", "Raghav", "Dev",
    "Aadhya", "Diya", "Saanvi", "Ananya", "Riya", "Kavya", "Ira", "Navya",
    "Meera", "Bhavya", "Sneha", "Priya", "Pooja", "Neha", "Shreya", "Divya",
    "Isha", "Aditi", "Tanvi", "Nandini", "Simran", "Kriti", "Nisha", "Swati",
    "Pallavi", "Shruti", "Keerthi", "Deepika", "Ayesha", "Zoya", "Maria", "Grace",
]

LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Reddy", "Nair", "Iyer", "Rao", "Kulkarni",
    "Deshmukh", "Joshi", "Mehta", "Gupta", "Agarwal", "Malhotra", "Kapoor",
    "Singh", "Kumar", "Das", "Bose", "Banerjee", "Chatterjee", "Patil", "Jain",
    "Bhat", "Hegde", "Shetty", "Menon", "Pillai", "Subramanian", "Gowda",
    "Naidu", "Choudhary", "Mishra", "Pandey", "Tiwari", "Saxena", "Bansal",
    "Chopra", "Sinha", "Khan", "Siddiqui", "Fernandes", "Thomas", "Mathew",
]

CITIES = ["Bengaluru", "Mumbai", "Hyderabad", "Chennai", "Pune", "Delhi", "Kolkata", "Ahmedabad", "Noida", "Gurugram"]
EMP_STATUS = ["Active", "Active", "Active", "Active", "Active", "Active", "On Leave", "Resigned"]
GENDERS = ["Male", "Female"]
PERF_RATINGS = [1, 2, 3, 4, 5]
PERF_WEIGHTS = [4, 10, 32, 36, 18]

PROJECT_PREFIXES = [
    "Cloud", "AI", "Data", "Customer", "Analytics", "Mobile", "Security",
    "Enterprise", "Smart", "Automation", "Digital", "Insight", "Core", "NextGen",
]
PROJECT_SUFFIXES = [
    "Platform", "Migration", "Dashboard", "Engine", "Portal", "Pipeline",
    "Suite", "Copilot", "Revamp", "Tracker", "Gateway", "Hub", "Optimizer",
]
PROJECT_STATUS = ["Active", "Completed", "On Hold", "Planning"]
PROJECT_WEIGHTS = [40, 35, 10, 15]

CLIENTS = [
    "Acme Corp", "Nova Tech", "Peak Retail", "Orbit Labs", "Vertex Systems",
    "Delta Soft", "Horizon Health", "Summit Finance", "BlueWave Logistics",
    "Astra Energy", "Nimbus Cloud", "Pulse Media", "Zenith Motors",
    "Titan Manufacturing", "Meridian Bank", "Solstice Telecom", "Echo Retail",
    "Aurora Foods", "Keystone Builders", "Cortex Bio",
]

PRODUCTS = [
    "Enterprise SQL Suite", "Cloud Analytics License", "AI Copilot Add-on",
    "Data Warehouse Connector", "Security Audit Package", "BI Reporting Pack",
    "API Integration Tier", "Dedicated Support SLA", "ETL Pipeline Pro",
    "Custom ML Model Build",
]

ORDER_STATUS = ["Completed", "Pending", "Processing", "Cancelled"]
ORDER_WEIGHTS = [65, 15, 12, 8]
REGIONS = ["South", "West", "North", "East"]


def create_schema(cur: sqlite3.Cursor) -> None:
    cur.execute("PRAGMA foreign_keys = OFF;")
    cur.executescript("""
    DROP TABLE IF EXISTS ORDERS;
    DROP TABLE IF EXISTS PROJECTS;
    DROP TABLE IF EXISTS EMPLOYEES;
    DROP TABLE IF EXISTS DEPARTMENTS;

    CREATE TABLE DEPARTMENTS (
        DEPT_ID INTEGER PRIMARY KEY,
        DEPT_NAME TEXT NOT NULL UNIQUE,
        HQ_CITY TEXT NOT NULL,
        ANNUAL_BUDGET INTEGER NOT NULL
    );

    CREATE TABLE EMPLOYEES (
        EMP_ID INTEGER PRIMARY KEY,
        FULL_NAME TEXT NOT NULL,
        GENDER TEXT NOT NULL,
        AGE INTEGER NOT NULL,
        ROLE TEXT NOT NULL,
        DEPT_ID INTEGER NOT NULL,
        SALARY INTEGER NOT NULL,
        HIRE_DATE TEXT NOT NULL,
        CITY TEXT NOT NULL,
        EMAIL TEXT NOT NULL,
        PHONE TEXT NOT NULL,
        PERFORMANCE_RATING INTEGER NOT NULL,
        EMPLOYMENT_STATUS TEXT NOT NULL,
        FOREIGN KEY (DEPT_ID) REFERENCES DEPARTMENTS(DEPT_ID)
    );

    CREATE TABLE PROJECTS (
        PROJECT_ID INTEGER PRIMARY KEY,
        PROJECT_NAME TEXT NOT NULL,
        DEPT_ID INTEGER NOT NULL,
        LEAD_EMP_ID INTEGER NOT NULL,
        START_DATE TEXT NOT NULL,
        END_DATE TEXT NOT NULL,
        BUDGET INTEGER NOT NULL,
        STATUS TEXT NOT NULL,
        FOREIGN KEY (DEPT_ID) REFERENCES DEPARTMENTS(DEPT_ID),
        FOREIGN KEY (LEAD_EMP_ID) REFERENCES EMPLOYEES(EMP_ID)
    );

    CREATE TABLE ORDERS (
        ORDER_ID INTEGER PRIMARY KEY,
        CLIENT_NAME TEXT NOT NULL,
        PRODUCT_NAME TEXT NOT NULL,
        QUANTITY INTEGER NOT NULL,
        UNIT_PRICE REAL NOT NULL,
        TOTAL_AMOUNT REAL NOT NULL,
        ORDER_DATE TEXT NOT NULL,
        STATUS TEXT NOT NULL,
        REGION TEXT NOT NULL,
        SALES_EMP_ID INTEGER NOT NULL,
        FOREIGN KEY (SALES_EMP_ID) REFERENCES EMPLOYEES(EMP_ID)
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
    cur.executemany("INSERT INTO DEPARTMENTS VALUES (?, ?, ?, ?)", DEPARTMENTS)

    # 2. Employees (550 rows)
    start_hire = date(2017, 1, 1)
    employees = []
    dept_emps = {d[0]: [] for d in DEPARTMENTS}
    dept_weights = [22, 14, 14, 8, 8, 7, 5, 10, 8, 4]

    for emp_id in range(1, EMPLOYEE_COUNT + 1):
        dept_id = RNG.choices([d[0] for d in DEPARTMENTS], weights=dept_weights, k=1)[0]
        role, min_sal, max_sal = RNG.choice(DEPT_ROLES[dept_id])
        first = RNG.choice(FIRST_NAMES)
        last = RNG.choice(LAST_NAMES)
        full_name = f"{first} {last}"
        gender = RNG.choice(GENDERS)
        age = RNG.randint(22, 58)
        salary = RNG.randint(min_sal // 10000, max_sal // 10000) * 10000
        hire_date = start_hire + timedelta(days=RNG.randint(0, 3200))
        city = RNG.choice(CITIES)
        email = f"{first}.{last}.{emp_id}@company.example.com".lower()
        phone = f"+91-91000{emp_id:05d}"
        rating = RNG.choices(PERF_RATINGS, weights=PERF_WEIGHTS, k=1)[0]
        status = RNG.choice(EMP_STATUS)

        employees.append((
            emp_id, full_name, gender, age, role, dept_id, salary,
            hire_date.isoformat(), city, email, phone, rating, status,
        ))
        dept_emps[dept_id].append(emp_id)

    cur.executemany(
        "INSERT INTO EMPLOYEES VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        employees,
    )

    # 3. Projects (60 rows)
    projects = []
    used_project_names = set()
    for pid in range(1, PROJECT_COUNT + 1):
        dept_id = RNG.choice([d[0] for d in DEPARTMENTS])
        lead_id = RNG.choice(dept_emps[dept_id])
        while True:
            pname = f"{RNG.choice(PROJECT_PREFIXES)} {RNG.choice(PROJECT_SUFFIXES)} {RNG.randint(1, 9)}"
            if pname not in used_project_names:
                used_project_names.add(pname)
                break
        start = date(2023, 1, 1) + timedelta(days=RNG.randint(0, 900))
        end = start + timedelta(days=RNG.randint(60, 420))
        budget = RNG.randint(10, 120) * 100000
        status = RNG.choices(PROJECT_STATUS, weights=PROJECT_WEIGHTS, k=1)[0]
        projects.append((pid, pname, dept_id, lead_id, start.isoformat(), end.isoformat(), budget, status))

    cur.executemany("INSERT INTO PROJECTS VALUES (?, ?, ?, ?, ?, ?, ?, ?)", projects)

    # 4. Orders (750 rows linked to Sales team)
    sales_ids = dept_emps[3]
    orders = []
    for oid in range(1, ORDER_COUNT + 1):
        client = RNG.choice(CLIENTS)
        product = RNG.choice(PRODUCTS)
        qty = RNG.randint(1, 25)
        unit_price = float(RNG.choice([15000, 25000, 40000, 65000, 95000, 120000, 180000]))
        total = round(qty * unit_price, 2)
        order_date = date(2024, 1, 1) + timedelta(days=RNG.randint(0, 1050))
        status = RNG.choices(ORDER_STATUS, weights=ORDER_WEIGHTS, k=1)[0]
        region = RNG.choice(REGIONS)
        sales_emp_id = RNG.choice(sales_ids)
        orders.append((
            oid, client, product, qty, unit_price, total,
            order_date.isoformat(), status, region, sales_emp_id,
        ))

    cur.executemany("INSERT INTO ORDERS VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", orders)

    conn.commit()
    print(f"Created {DB_PATH} ({DB_PATH.stat().st_size:,} bytes)")
    for table in ["DEPARTMENTS", "EMPLOYEES", "PROJECTS", "ORDERS"]:
        count = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  - {table}: {count} rows")
    conn.close()


if __name__ == "__main__":
    main()
