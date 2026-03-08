"""
Zopper BI Internship - Data Simulation & Analytics Assignment
Part 1: Simulated Dataset Generation
Part 2: Claims Data Simulation
"""

import pandas as pd
import numpy as np
import random
import os
from datetime import datetime, timedelta

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# ============================================================
# PART 1: SIMULATED DATASET GENERATION
# ============================================================

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# --- Configuration ---
NUM_CUSTOMERS = 10000
CITIES = ["Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai"]

VEHICLE_MODELS = {
    "Sedan":     1000000,   # 10L
    "SUV":       1500000,   # 15L
    "Hatchback":  600000,   # 6L
    "Luxury":    4000000,   # 40L
    "Electric":  2500000,   # 25L
}

# First names and last names for random name generation (no Faker dependency needed)
FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan", "Krishna", "Ishaan",
    "Ananya", "Diya", "Myra", "Sara", "Aadhya", "Isha", "Anvi", "Priya", "Riya", "Kavya",
    "Rohan", "Harsh", "Raj", "Amit", "Suresh", "Pooja", "Neha", "Sneha", "Deepak", "Vikram",
    "Manish", "Rahul", "Gaurav", "Sanjay", "Nisha", "Meera", "Lakshmi", "Geeta", "Sunita", "Rekha",
    "Mohit", "Nikhil", "Pankaj", "Yash", "Kunal", "Simran", "Tanvi", "Shruti", "Divya", "Swati"
]
LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Singh", "Kumar", "Patel", "Reddy", "Nair", "Iyer", "Joshi",
    "Mehta", "Shah", "Desai", "Rao", "Menon", "Pillai", "Srinivasan", "Chatterjee", "Banerjee", "Das",
    "Mishra", "Agarwal", "Jain", "Pandey", "Saxena", "Kapoor", "Malhotra", "Bhat", "Khanna", "Chopra"
]

def generate_random_name():
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"


def generate_random_date(start_date, end_date):
    """Generate a random date between start_date and end_date (inclusive)."""
    delta = (end_date - start_date).days
    random_days = np.random.randint(0, delta + 1)
    return start_date + timedelta(days=random_days)


# ============================================================
# 1. CUSTOMERS TABLE
# ============================================================
print("Generating Customers table...")

customers = pd.DataFrame({
    "Customer_ID": [f"CUST_{i+1:05d}" for i in range(NUM_CUSTOMERS)],
    "Customer_Name": [generate_random_name() for _ in range(NUM_CUSTOMERS)],
    "Age": np.random.randint(18, 71, size=NUM_CUSTOMERS),
    "Gender": np.random.choice(["Male", "Female"], size=NUM_CUSTOMERS),
    "City": np.random.choice(CITIES, size=NUM_CUSTOMERS),
})

print(f"  -> {len(customers)} customers generated")

# ============================================================
# 2. VEHICLES TABLE
# Each customer gets exactly 1 vehicle (assignment doesn't specify otherwise)
# ============================================================
print("Generating Vehicles table...")

purchase_start = datetime(2020, 1, 1)
purchase_end = datetime(2024, 12, 31)

vehicle_models_list = list(VEHICLE_MODELS.keys())
vehicle_prices = list(VEHICLE_MODELS.values())

chosen_models = np.random.choice(vehicle_models_list, size=NUM_CUSTOMERS)
chosen_prices = [VEHICLE_MODELS[m] for m in chosen_models]
purchase_dates = [generate_random_date(purchase_start, purchase_end) for _ in range(NUM_CUSTOMERS)]

vehicles = pd.DataFrame({
    "Vehicle_ID": [f"VEH_{i+1:05d}" for i in range(NUM_CUSTOMERS)],
    "Customer_ID": customers["Customer_ID"].values,
    "Vehicle_Model": chosen_models,
    "Purchase_Price": chosen_prices,
    "Purchase_Date": purchase_dates,
})

print(f"  -> {len(vehicles)} vehicles generated")

# ============================================================
# 3. POLICIES TABLE
# ============================================================
print("Generating Policies table...")

tenures = np.random.choice([1, 4], size=NUM_CUSTOMERS)
premium_rates = np.where(tenures == 1, 0.02, 0.07)
premium_amounts = (vehicles["Purchase_Price"].values * premium_rates).astype(int)

# Calculate Policy End Date
policy_end_dates = []
for i in range(NUM_CUSTOMERS):
    start = vehicles["Purchase_Date"].iloc[i]
    try:
        end = start.replace(year=start.year + tenures[i]) - timedelta(days=1)
    except ValueError:
        # Handle Feb 29 -> non-leap year: fall back to Feb 28
        end = start.replace(year=start.year + tenures[i], day=28) - timedelta(days=1)
    policy_end_dates.append(end)

policies = pd.DataFrame({
    "Policy_ID": [f"POL_{i+1:05d}" for i in range(NUM_CUSTOMERS)],
    "Vehicle_ID": vehicles["Vehicle_ID"].values,
    "Customer_ID": customers["Customer_ID"].values,
    "Policy_Start_Date": vehicles["Purchase_Date"].values,
    "Policy_End_Date": policy_end_dates,
    "Policy_Tenure": tenures,
    "Premium_Amount": premium_amounts,
})

print(f"  -> {len(policies)} policies generated")

# ============================================================
# PART 2: CLAIMS DATA SIMULATION
# ============================================================
print("\nGenerating Claims data...")

# Merge necessary data for eligibility checks
merged = policies.merge(vehicles[["Vehicle_ID", "Purchase_Price"]], on="Vehicle_ID")
merged["Policy_Start_Date"] = pd.to_datetime(merged["Policy_Start_Date"])
merged["Policy_End_Date"] = pd.to_datetime(merged["Policy_End_Date"])

claims_records = []
claim_counter = 0

# --- 2025 Claims: 5% of ALL vehicles ---
print("  Generating 2025 claims...")
year_2025_start = datetime(2025, 1, 1)
year_2025_end = datetime(2025, 12, 31)

# Filter vehicles with active policies in 2025
active_2025 = merged[merged["Policy_End_Date"] >= year_2025_start].copy()

num_claims_2025 = int(len(merged) * 0.05)  # 5% of ALL vehicles
if len(active_2025) >= num_claims_2025:
    claimants_2025 = active_2025.sample(n=num_claims_2025, random_state=42)
else:
    claimants_2025 = active_2025  # all eligible if fewer than 5%

# Distribute claims evenly across 365 days
claim_dates_2025 = []
for i in range(len(claimants_2025)):
    day_offset = int((i / len(claimants_2025)) * 365)
    claim_dates_2025.append(year_2025_start + timedelta(days=day_offset))

vehicles_claimed_2025 = set()
for idx, (_, row) in enumerate(claimants_2025.iterrows()):
    claim_counter += 1
    # Ensure claim date is within active policy period
    claim_date = claim_dates_2025[idx]
    if claim_date > row["Policy_End_Date"]:
        claim_date = row["Policy_End_Date"]
    
    claims_records.append({
        "Claim_ID": f"CLM_{claim_counter:05d}",
        "Customer_ID": row["Customer_ID"],
        "Vehicle_ID": row["Vehicle_ID"],
        "Claim_Amount": int(row["Purchase_Price"] * 0.10),
        "Claim_Date": claim_date,
        "Claim_Type": 1,  # First Claim
    })
    vehicles_claimed_2025.add(row["Vehicle_ID"])

print(f"    -> {len(claimants_2025)} claims in 2025")

# --- 2026 Claims: 10% of vehicles with 4-year tenure, Jan 1 - Feb 28, 2026 ---
print("  Generating 2026 claims...")
year_2026_start = datetime(2026, 1, 1)
year_2026_end = datetime(2026, 2, 28)

# Filter: 4-year tenure AND policy active during Jan-Feb 2026
active_2026 = merged[
    (merged["Policy_Tenure"] == 4) &
    (merged["Policy_End_Date"] >= year_2026_start)
].copy()

num_claims_2026 = int(len(active_2026) * 0.10)
if len(active_2026) >= num_claims_2026:
    claimants_2026 = active_2026.sample(n=num_claims_2026, random_state=123)
else:
    claimants_2026 = active_2026

# Distribute claims evenly across 59 days (Jan 1 - Feb 28)
claim_dates_2026 = []
for i in range(len(claimants_2026)):
    day_offset = int((i / max(len(claimants_2026), 1)) * 59)
    claim_dates_2026.append(year_2026_start + timedelta(days=day_offset))

for idx, (_, row) in enumerate(claimants_2026.iterrows()):
    claim_counter += 1
    claim_date = claim_dates_2026[idx]
    
    # Determine claim type
    claim_type = 2 if row["Vehicle_ID"] in vehicles_claimed_2025 else 1

    claims_records.append({
        "Claim_ID": f"CLM_{claim_counter:05d}",
        "Customer_ID": row["Customer_ID"],
        "Vehicle_ID": row["Vehicle_ID"],
        "Claim_Amount": int(row["Purchase_Price"] * 0.10),
        "Claim_Date": claim_date,
        "Claim_Type": claim_type,
    })

print(f"    -> {len(claimants_2026)} claims in 2026")

claims = pd.DataFrame(claims_records)

# ============================================================
# SAVE ALL DATA TO CSV
# ============================================================
print("\nSaving data to CSV files...")

customers.to_csv(os.path.join(OUTPUT_DIR, "customers.csv"), index=False)
vehicles.to_csv(os.path.join(OUTPUT_DIR, "vehicles.csv"), index=False)
policies.to_csv(os.path.join(OUTPUT_DIR, "policies.csv"), index=False)
claims.to_csv(os.path.join(OUTPUT_DIR, "claims.csv"), index=False)

print(f"\nData saved to: {OUTPUT_DIR}")
print(f"  customers.csv  -> {len(customers)} rows")
print(f"  vehicles.csv   -> {len(vehicles)} rows")
print(f"  policies.csv   -> {len(policies)} rows")
print(f"  claims.csv     -> {len(claims)} rows")
print("\n✅ Data simulation complete!")
