# Zopper BI Internship – Data Simulation & Analytics

## Overview

This project simulates a synthetic insurance dataset and performs business intelligence analytics using **Python** and **SQL (SQLite)**.

## Data Generation Logic

### 1. Customers Table (10,000 rows)
- **Customer_ID**: Unique identifier (`CUST_00001` to `CUST_10000`)
- **Customer_Name**: Randomly generated from Indian first/last name pools
- **Age**: Uniformly distributed between 18–70
- **Gender**: Randomly assigned (Male/Female)
- **City**: Randomly chosen from Mumbai, Delhi, Bangalore, Hyderabad, Chennai

### 2. Vehicles Table (10,000 rows)
- Each customer owns exactly one vehicle
- **Vehicle_Model**: Randomly assigned from 5 models with fixed prices:
  - Sedan (₹10L), SUV (₹15L), Hatchback (₹6L), Luxury (₹40L), Electric (₹25L)
- **Purchase_Date**: Uniformly distributed between Jan 1, 2020 – Dec 31, 2024

### 3. Policies Table (10,000 rows)
- Each vehicle has exactly one policy
- **Policy_Tenure**: Randomly 1 year or 4 years
- **Premium_Amount**: 2% of purchase price for 1-year, 7% for 4-year tenure
- **Policy_End_Date**: Calculated as start date + tenure

### 4. Claims Table
- **2025 Claims**: 5% of all vehicles file a claim (distributed evenly across 365 days)
  - Only vehicles with active policies are eligible
- **2026 Claims (Jan–Feb)**: 10% of vehicles with 4-year tenure file a claim (distributed across 59 days)
  - Vehicles that claimed in 2025 can claim again (Claim_Type = 2)
- **Claim_Amount**: 10% of vehicle's purchase price

## Assumptions
1. Each customer owns exactly one vehicle (1:1 mapping)
2. Each vehicle has exactly one insurance policy
3. Purchase dates are uniformly distributed across the 5-year range
4. Vehicle models are equally likely to be assigned
5. Policy tenure (1 or 4 years) is assigned with equal probability
6. Claims are distributed as evenly as possible across the specified date ranges
7. Claim eligibility strictly requires an active policy at the claim date
8. Random seed is set to 42 for reproducibility

## Key Insights

### From Analytical Queries
1. **Premium Collection**: Total premiums collected in 2024 reflect the portfolio's annual revenue
2. **Claims Distribution**: 2025 claims span the full year while 2026 claims are concentrated in Jan-Feb
3. **City-wise Risk**: Claim-to-premium ratio identifies cities with higher insurance risk
4. **Vehicle Risk**: Luxury and Electric vehicles have the highest claim amounts due to their higher prices
5. **Demographics**: The 31-50 age group typically has the most claims due to being the largest segment

### From Bonus Analysis
- **March 2026 Prediction**: Extrapolated from average daily claim amounts in Jan-Feb 2026
- **Revenue Impact**: A 10% premium increase on 4-year policies would significantly boost revenue
- **Loss Ratio**: Measures the overall profitability of the insurance portfolio (Total Claims / Total Premiums)

## How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate synthetic data
python data_simulation.py

# 3. Run analytical queries
python analytical_queries.py
```

## Project Structure
```
zopper_bi_assignment/
├── data_simulation.py       # Part 1 & 2: Data generation
├── analytical_queries.py    # Part 3 & 4: SQL analytics
├── requirements.txt         # Dependencies
├── README.md                # This file
└── data/                    # Generated CSV files
    ├── customers.csv
    ├── vehicles.csv
    ├── policies.csv
    └── claims.csv
```

## Tech Stack
- **Python 3.8+**
- **pandas** – Data manipulation
- **NumPy** – Random number generation
- **SQLite** – SQL query execution (built-in, no setup required)
