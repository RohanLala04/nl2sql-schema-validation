"""
Create a sample medical clinic database for the NL2SQL pipeline.

Schema covers 5 query categories:
  1. Financial  — loans, payments
  2. HR/Staff   — employees, licenses, certifications
  3. Operations — procedures, treatments performed
  4. Insurance  — patient insurance coverage
  5. Scheduling — appointments, upcoming visits
"""

import sqlite3
import os


DDL = """
CREATE TABLE IF NOT EXISTS staff (
    staff_id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    role TEXT NOT NULL,
    license_number TEXT,
    license_expiry DATE,
    hire_date DATE NOT NULL,
    salary REAL
);

CREATE TABLE IF NOT EXISTS patients (
    patient_id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    date_of_birth DATE,
    phone TEXT,
    insurance_company TEXT,
    insurance_policy_number TEXT
);

CREATE TABLE IF NOT EXISTS appointments (
    appointment_id INTEGER PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES patients(patient_id),
    staff_id INTEGER NOT NULL REFERENCES staff(staff_id),
    appointment_date DATE NOT NULL,
    appointment_time TEXT NOT NULL,
    status TEXT DEFAULT 'scheduled',
    notes TEXT
);

CREATE TABLE IF NOT EXISTS procedures (
    procedure_id INTEGER PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES patients(patient_id),
    staff_id INTEGER NOT NULL REFERENCES staff(staff_id),
    procedure_name TEXT NOT NULL,
    procedure_date DATE NOT NULL,
    cost REAL NOT NULL,
    insurance_covered REAL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS loans (
    loan_id INTEGER PRIMARY KEY,
    description TEXT NOT NULL,
    principal REAL NOT NULL,
    interest_rate REAL NOT NULL,
    start_date DATE NOT NULL,
    term_months INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS loan_payments (
    payment_id INTEGER PRIMARY KEY,
    loan_id INTEGER NOT NULL REFERENCES loans(loan_id),
    payment_date DATE NOT NULL,
    amount REAL NOT NULL,
    principal_portion REAL NOT NULL,
    interest_portion REAL NOT NULL
);
"""

SEED_DATA = """
-- Staff
INSERT INTO staff VALUES (1, 'Sarah', 'Chen', 'Dentist', 'DDS-2019-4421', '2026-03-15', '2019-06-01', 145000);
INSERT INTO staff VALUES (2, 'Michael', 'Rodriguez', 'Dentist', 'DDS-2020-5587', '2027-08-20', '2020-01-15', 140000);
INSERT INTO staff VALUES (3, 'Emily', 'Thompson', 'Hygienist', 'RDH-2021-3302', '2026-11-30', '2021-03-01', 78000);
INSERT INTO staff VALUES (4, 'James', 'Park', 'Hygienist', 'RDH-2018-1190', '2025-06-15', '2018-09-01', 82000);
INSERT INTO staff VALUES (5, 'Lisa', 'Martinez', 'Receptionist', NULL, NULL, '2022-05-15', 48000);
INSERT INTO staff VALUES (6, 'David', 'Kim', 'Oral Surgeon', 'OMS-2017-7743', '2026-12-31', '2017-04-01', 195000);
INSERT INTO staff VALUES (7, 'Anna', 'Nguyen', 'Orthodontist', 'ORTHO-2020-6618', '2027-02-28', '2020-07-01', 175000);
INSERT INTO staff VALUES (8, 'Robert', 'Wilson', 'Hygienist', 'RDH-2023-4456', '2028-01-15', '2023-02-01', 72000);
INSERT INTO staff VALUES (9, 'Maria', 'Garcia', 'Office Manager', NULL, NULL, '2016-11-01', 65000);
INSERT INTO staff VALUES (10, 'Kevin', 'Brown', 'Dental Assistant', 'DA-2022-8890', '2027-05-31', '2022-08-01', 42000);

-- Patients
INSERT INTO patients VALUES (1, 'John', 'Smith', '1985-03-22', '555-0101', 'Blue Cross', 'BC-998712');
INSERT INTO patients VALUES (2, 'Jane', 'Doe', '1990-07-14', '555-0102', 'Aetna', 'AE-445623');
INSERT INTO patients VALUES (3, 'Bob', 'Jones', '1978-11-03', '555-0103', 'United Health', 'UH-332198');
INSERT INTO patients VALUES (4, 'Alice', 'Williams', '1995-01-28', '555-0104', 'Cigna', 'CI-776543');
INSERT INTO patients VALUES (5, 'Charlie', 'Davis', '1982-09-17', '555-0105', 'Blue Cross', 'BC-112387');
INSERT INTO patients VALUES (6, 'Diana', 'Miller', '2000-04-05', '555-0106', 'Aetna', 'AE-889901');
INSERT INTO patients VALUES (7, 'Edward', 'Taylor', '1970-12-30', '555-0107', 'Delta Dental', 'DD-554432');
INSERT INTO patients VALUES (8, 'Fiona', 'Anderson', '1988-06-19', '555-0108', 'MetLife', 'ML-667788');
INSERT INTO patients VALUES (9, 'George', 'Thomas', '1965-08-11', '555-0109', 'United Health', 'UH-221144');
INSERT INTO patients VALUES (10, 'Hannah', 'Jackson', '2002-02-14', '555-0110', 'Cigna', 'CI-998877');
INSERT INTO patients VALUES (11, 'Ivan', 'White', '1992-05-25', '555-0111', 'Blue Cross', 'BC-334455');
INSERT INTO patients VALUES (12, 'Julia', 'Harris', '1975-10-08', '555-0112', 'Delta Dental', 'DD-112233');

-- Appointments (mix of past, today-ish, and future)
INSERT INTO appointments VALUES (1, 1, 1, '2025-01-10', '09:00', 'completed', 'Regular checkup');
INSERT INTO appointments VALUES (2, 2, 3, '2025-01-15', '10:30', 'completed', 'Cleaning');
INSERT INTO appointments VALUES (3, 3, 2, '2025-02-20', '14:00', 'completed', 'Root canal consultation');
INSERT INTO appointments VALUES (4, 4, 1, '2025-03-05', '11:00', 'completed', 'Filling');
INSERT INTO appointments VALUES (5, 5, 4, '2025-04-12', '09:30', 'completed', 'Cleaning');
INSERT INTO appointments VALUES (6, 6, 7, '2025-05-18', '13:00', 'completed', 'Braces adjustment');
INSERT INTO appointments VALUES (7, 7, 6, '2025-06-22', '15:00', 'completed', 'Wisdom tooth extraction');
INSERT INTO appointments VALUES (8, 8, 3, '2025-07-30', '10:00', 'completed', 'Cleaning');
INSERT INTO appointments VALUES (9, 1, 1, '2025-08-14', '09:00', 'completed', 'Follow-up');
INSERT INTO appointments VALUES (10, 9, 2, '2025-09-20', '11:30', 'completed', 'Crown fitting');
INSERT INTO appointments VALUES (11, 10, 1, '2025-10-05', '14:30', 'completed', 'Regular checkup');
INSERT INTO appointments VALUES (12, 2, 3, '2025-11-12', '10:00', 'completed', 'Cleaning');
INSERT INTO appointments VALUES (13, 11, 4, '2025-12-01', '09:00', 'completed', 'Cleaning');
INSERT INTO appointments VALUES (14, 3, 6, '2025-12-15', '13:30', 'completed', 'Root canal');
INSERT INTO appointments VALUES (15, 5, 1, '2026-01-08', '10:00', 'scheduled', 'Regular checkup');
INSERT INTO appointments VALUES (16, 12, 3, '2026-01-20', '14:00', 'scheduled', 'Cleaning');
INSERT INTO appointments VALUES (17, 4, 7, '2026-02-05', '11:00', 'scheduled', 'Braces consultation');
INSERT INTO appointments VALUES (18, 8, 2, '2026-02-18', '09:30', 'scheduled', 'Cavity filling');
INSERT INTO appointments VALUES (19, 1, 1, '2026-03-10', '10:00', 'scheduled', 'Regular checkup');
INSERT INTO appointments VALUES (20, 6, 4, '2026-03-25', '15:00', 'scheduled', 'Cleaning');
INSERT INTO appointments VALUES (21, 9, 6, '2026-04-12', '13:00', 'scheduled', 'Implant consultation');
INSERT INTO appointments VALUES (22, 10, 3, '2026-05-01', '10:30', 'scheduled', 'Cleaning');
INSERT INTO appointments VALUES (23, 7, 2, '2026-06-15', '14:00', 'scheduled', 'Follow-up');

-- Procedures performed (all in the past)
INSERT INTO procedures VALUES (1, 1, 1, 'Dental Exam', '2025-01-10', 150.00, 120.00);
INSERT INTO procedures VALUES (2, 2, 3, 'Teeth Cleaning', '2025-01-15', 200.00, 160.00);
INSERT INTO procedures VALUES (3, 3, 2, 'Root Canal', '2025-03-10', 1200.00, 840.00);
INSERT INTO procedures VALUES (4, 4, 1, 'Composite Filling', '2025-03-05', 350.00, 245.00);
INSERT INTO procedures VALUES (5, 5, 4, 'Teeth Cleaning', '2025-04-12', 200.00, 160.00);
INSERT INTO procedures VALUES (6, 6, 7, 'Braces Adjustment', '2025-05-18', 300.00, 150.00);
INSERT INTO procedures VALUES (7, 7, 6, 'Wisdom Tooth Extraction', '2025-06-22', 800.00, 560.00);
INSERT INTO procedures VALUES (8, 8, 3, 'Teeth Cleaning', '2025-07-30', 200.00, 180.00);
INSERT INTO procedures VALUES (9, 1, 1, 'Dental Exam', '2025-08-14', 150.00, 120.00);
INSERT INTO procedures VALUES (10, 9, 2, 'Crown Placement', '2025-09-20', 1500.00, 900.00);
INSERT INTO procedures VALUES (11, 10, 1, 'Dental Exam', '2025-10-05', 150.00, 120.00);
INSERT INTO procedures VALUES (12, 2, 3, 'Teeth Cleaning', '2025-11-12', 200.00, 160.00);
INSERT INTO procedures VALUES (13, 11, 4, 'Teeth Cleaning', '2025-12-01', 200.00, 160.00);
INSERT INTO procedures VALUES (14, 3, 6, 'Root Canal', '2025-12-15', 1200.00, 840.00);
INSERT INTO procedures VALUES (15, 5, 1, 'Dental X-Ray', '2025-04-12', 100.00, 80.00);

-- Loans
INSERT INTO loans VALUES (1, 'Equipment Loan - Digital X-Ray Machine', 300000.00, 5.5, '2023-01-15', 60);
INSERT INTO loans VALUES (2, 'Office Renovation Loan', 150000.00, 4.8, '2024-06-01', 36);

-- Loan Payments (equipment loan - monthly payments)
INSERT INTO loan_payments VALUES (1, 1, '2023-02-15', 5737.05, 4362.05, 1375.00);
INSERT INTO loan_payments VALUES (2, 1, '2023-03-15', 5737.05, 4382.04, 1355.01);
INSERT INTO loan_payments VALUES (3, 1, '2023-04-15', 5737.05, 4402.12, 1334.93);
INSERT INTO loan_payments VALUES (4, 1, '2023-05-15', 5737.05, 4422.30, 1314.75);
INSERT INTO loan_payments VALUES (5, 1, '2023-06-15', 5737.05, 4442.57, 1294.48);
INSERT INTO loan_payments VALUES (6, 1, '2023-07-15', 5737.05, 4462.94, 1274.11);
INSERT INTO loan_payments VALUES (7, 1, '2023-08-15', 5737.05, 4483.40, 1253.65);
INSERT INTO loan_payments VALUES (8, 1, '2023-09-15', 5737.05, 4503.96, 1233.09);
INSERT INTO loan_payments VALUES (9, 1, '2023-10-15', 5737.05, 4524.62, 1212.43);
INSERT INTO loan_payments VALUES (10, 1, '2023-11-15', 5737.05, 4545.37, 1191.68);
INSERT INTO loan_payments VALUES (11, 1, '2023-12-15', 5737.05, 4566.23, 1170.82);
INSERT INTO loan_payments VALUES (12, 1, '2024-01-15', 5737.05, 4587.18, 1149.87);
INSERT INTO loan_payments VALUES (13, 1, '2024-02-15', 5737.05, 4608.24, 1128.81);
INSERT INTO loan_payments VALUES (14, 1, '2024-03-15', 5737.05, 4629.39, 1107.66);
INSERT INTO loan_payments VALUES (15, 1, '2024-04-15', 5737.05, 4650.65, 1086.40);
INSERT INTO loan_payments VALUES (16, 1, '2024-05-15', 5737.05, 4672.01, 1065.04);
INSERT INTO loan_payments VALUES (17, 1, '2024-06-15', 5737.05, 4693.47, 1043.58);
INSERT INTO loan_payments VALUES (18, 1, '2024-07-15', 5737.05, 4715.04, 1022.01);
INSERT INTO loan_payments VALUES (19, 1, '2024-08-15', 5737.05, 4736.71, 1000.34);
INSERT INTO loan_payments VALUES (20, 1, '2024-09-15', 5737.05, 4758.49, 978.56);
INSERT INTO loan_payments VALUES (21, 1, '2024-10-15', 5737.05, 4780.38, 956.67);
INSERT INTO loan_payments VALUES (22, 1, '2024-11-15', 5737.05, 4802.37, 934.68);
INSERT INTO loan_payments VALUES (23, 1, '2024-12-15', 5737.05, 4824.48, 912.57);
INSERT INTO loan_payments VALUES (24, 1, '2025-01-15', 5737.05, 4846.69, 890.36);
INSERT INTO loan_payments VALUES (25, 1, '2025-02-15', 5737.05, 4869.02, 868.03);
INSERT INTO loan_payments VALUES (26, 1, '2025-03-15', 5737.05, 4891.46, 845.59);
INSERT INTO loan_payments VALUES (27, 1, '2025-04-15', 5737.05, 4914.01, 823.04);
INSERT INTO loan_payments VALUES (28, 1, '2025-05-15', 5737.05, 4936.68, 800.37);
INSERT INTO loan_payments VALUES (29, 1, '2025-06-15', 5737.05, 4959.47, 777.58);
INSERT INTO loan_payments VALUES (30, 1, '2025-07-15', 5737.05, 4982.37, 754.68);
"""


def create_database(db_path: str = "clinic.db"):
    """Create and populate the sample clinic database."""
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    conn.executescript(DDL)
    conn.executescript(SEED_DATA)
    conn.commit()

    # Print summary
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    tables = [r[0] for r in cursor.fetchall()]
    print(f"Created {db_path} with {len(tables)} tables:")
    for t in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {t}")
        count = cursor.fetchone()[0]
        print(f"  {t}: {count} rows")

    conn.close()


if __name__ == "__main__":
    create_database()
