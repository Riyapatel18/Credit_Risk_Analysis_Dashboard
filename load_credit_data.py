import pandas as pd
from sqlalchemy import create_engine, text
import mysql.connector
import os

# -----------------------------
# CONFIGURATION
# -----------------------------

DB_NAME = "credit_risk"
TABLE_NAME = "loan_data"
CSV_PATH = "../data/credit_risk_realistic_50k.csv"

MYSQL_USER = "root"
MYSQL_PASSWORD = "root"
MYSQL_HOST = "localhost"

# -----------------------------
# STEP 1: CREATE DATABASE IF NOT EXISTS
# -----------------------------

print("Connecting to MySQL server...")

connection = mysql.connector.connect(
    host=MYSQL_HOST,
    user=MYSQL_USER,
    password=MYSQL_PASSWORD
)

cursor = connection.cursor()
cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
print(f"Database '{DB_NAME}' checked/created.")

cursor.close()
connection.close()

# -----------------------------
# STEP 2: CONNECT TO DATABASE
# -----------------------------

engine = create_engine(
    f"mysql+mysqlconnector://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}/{DB_NAME}"
)

print("Connected to database.")

# -----------------------------
# STEP 3: READ CSV
# -----------------------------

print("Reading CSV file...")

df = pdf = pd.read_csv(CSV_PATH)

# Convert date column
df["loan_start_date"] = pd.to_datetime(df["loan_start_date"]).dt.date

print(f"CSV loaded successfully. Total rows: {len(df)}")

# -----------------------------
# STEP 4: CREATE TABLE WITH CONTROLLED SCHEMA
# -----------------------------

create_table_query = f"""
CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
    customer_id BIGINT,
    age INT,
    annual_income DECIMAL(15,2),
    loan_amount DECIMAL(15,2),
    loan_term_months INT,
    interest_rate DECIMAL(5,2),
    employment_type VARCHAR(50),
    credit_score INT,
    region VARCHAR(50),
    loan_status VARCHAR(20),
    loan_to_income_ratio DECIMAL(6,3),
    loan_start_date DATE,
    product_type VARCHAR(50)
);
"""

with engine.connect() as conn:
    conn.execute(text(create_table_query))
    print(f"Table '{TABLE_NAME}' checked/created.")

# -----------------------------
# STEP 5: TRUNCATE OLD DATA
# -----------------------------

with engine.connect() as conn:
    conn.execute(text(f"TRUNCATE TABLE {TABLE_NAME}"))
    print("Old data cleared.")

# -----------------------------
# STEP 6: INSERT DATA
# -----------------------------

# -----------------------------
# STEP 6: INSERT DATA (Without to_sql)
# -----------------------------

print("Inserting data into MySQL...")

connection = mysql.connector.connect(
    host=MYSQL_HOST,
    user=MYSQL_USER,
    password=MYSQL_PASSWORD,
    database=DB_NAME
)

cursor = connection.cursor()

insert_query = f"""
INSERT INTO {TABLE_NAME} (
customer_id, age, annual_income, loan_amount,
loan_term_months, interest_rate, employment_type,
credit_score, region, loan_status,
loan_to_income_ratio, loan_start_date, product_type
)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

data_tuples = [
    tuple(row)
    for row in df.itertuples(index=False, name=None)
]

cursor.executemany(insert_query, data_tuples)

connection.commit()

print("Data inserted successfully.")

cursor.close()
connection.close()


# -----------------------------
# STEP 7: VALIDATION
# -----------------------------

with engine.connect() as conn:
    result = conn.execute(text(f"SELECT COUNT(*) FROM {TABLE_NAME}"))
    row_count = list(result)[0][0]

print(f"Final row count in database: {row_count}")

print("ETL Pipeline Completed Successfully.")