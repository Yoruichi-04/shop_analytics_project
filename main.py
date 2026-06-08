from faker import Faker
import random
import pandas as pd
from sqlalchemy import create_engine
import matplotlib.pyplot as plt

fake = Faker()

# ======================
# 1. DATABASE CONNECTION
# ======================
engine = create_engine(
    "postgresql+psycopg2://postgres:123@localhost:5432/shop_analytics"
)

print("Connected to DB 😎")

# ======================
# 2. GENERATE PATIENTS
# ======================
patients = []
for _ in range(200):
    patients.append((
        fake.name(),
        random.choice(["Male", "Female"]),
        fake.date_of_birth(minimum_age=18, maximum_age=80)
    ))

df_patients = pd.DataFrame(
    patients,
    columns=["full_name", "gender", "birth_date"]
)

df_patients.to_sql("patients", engine, if_exists="append", index=False)
print("Patients inserted")

# ======================
# 3. GENERATE DOCTORS
# ======================
specialties = ["Cardiologist", "Dentist", "Therapist", "Surgeon", "Neurologist"]

doctors = []
for _ in range(20):
    doctors.append((
        fake.name(),
        random.choice(specialties)
    ))

df_doctors = pd.DataFrame(
    doctors,
    columns=["full_name", "specialty"]
)

df_doctors.to_sql("doctors", engine, if_exists="append", index=False)
print("Doctors inserted")

# ======================
# 4. GENERATE APPOINTMENTS (1000 rows)
# ======================
appointments = []

for _ in range(1000):
    appointments.append((
        random.randint(1, 200),
        random.randint(1, 20),
        fake.date_between(start_date="-1y", end_date="today"),
        random.choice(["done", "cancelled", "pending"]),
        random.randint(5000, 30000)
    ))

df_app = pd.DataFrame(
    appointments,
    columns=["patient_id", "doctor_id", "appointment_date", "status", "price"]
)

df_app.to_sql("appointments", engine, if_exists="append", index=False)
print("Appointments inserted (1000 rows)")

# ======================
# 5. LOAD DATA FROM DB
# ======================
df = pd.read_sql("SELECT * FROM appointments", engine)

df["appointment_date"] = pd.to_datetime(df["appointment_date"])

print("Data loaded from DB")

# ======================
# 6. ANALYTICS
# ======================

# rolling mean
df = df.sort_values("appointment_date")
df["rolling_price"] = df["price"].rolling(30).mean()

# pivot
pivot = df.pivot_table(
    index="appointment_date",
    values="price",
    aggfunc="sum"
)

pivot["pct_change"] = pivot["price"].pct_change()

print("Analytics done")

# ======================
# 7. VISUALIZATION
# ======================

# LINE CHART
plt.figure()
plt.plot(pivot.index, pivot["price"])
plt.title("Revenue Over Time")
plt.savefig("dashboard_line.png")

# BAR CHART
top_docs = df["doctor_id"].value_counts().head(5)
plt.figure()
top_docs.plot(kind="bar")
plt.title("Top Doctors")
plt.savefig("dashboard_bar.png")

# PIE CHART
status_counts = df["status"].value_counts()
plt.figure()
status_counts.plot(kind="pie", autopct="%1.1f%%")
plt.title("Status Distribution")
plt.savefig("dashboard_pie.png")

# SCATTER
plt.figure()
plt.scatter(df["doctor_id"], df["price"])
plt.title("Doctor vs Price")
plt.savefig("dashboard_scatter.png")

# HISTOGRAM
plt.figure()
plt.hist(df["price"], bins=20)
plt.title("Price Distribution")
plt.savefig("dashboard_hist.png")

print("All graphs saved 😎")

# ======================
# DONE
# ======================
print("PROJECT FINISHED 🚀")