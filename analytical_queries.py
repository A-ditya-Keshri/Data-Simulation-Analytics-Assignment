"""
Zopper BI Internship - Data Simulation & Analytics Assignment
Part 3: Analytical Queries
Part 4: Bonus Questions

Uses SQLite to run all queries on the generated CSV data.
"""

import pandas as pd
import sqlite3
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

def load_data_to_sqlite():
    """Load all CSV files into an in-memory SQLite database."""
    conn = sqlite3.connect(":memory:")
    
    customers = pd.read_csv(os.path.join(DATA_DIR, "customers.csv"))
    vehicles = pd.read_csv(os.path.join(DATA_DIR, "vehicles.csv"))
    policies = pd.read_csv(os.path.join(DATA_DIR, "policies.csv"))
    claims = pd.read_csv(os.path.join(DATA_DIR, "claims.csv"))
    
    customers.to_sql("customers", conn, index=False, if_exists="replace")
    vehicles.to_sql("vehicles", conn, index=False, if_exists="replace")
    policies.to_sql("policies", conn, index=False, if_exists="replace")
    claims.to_sql("claims", conn, index=False, if_exists="replace")
    
    print(f"Loaded: {len(customers)} customers, {len(vehicles)} vehicles, "
          f"{len(policies)} policies, {len(claims)} claims")
    
    return conn


def run_query(conn, title, sql):
    """Execute a query and print results."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}")
    print(f"\nSQL:\n{sql.strip()}\n")
    result = pd.read_sql_query(sql, conn)
    print(result.to_string(index=False))
    print()
    return result


def main():
    conn = load_data_to_sqlite()

    # ==================================================================
    # PART 3: ANALYTICAL QUERIES
    # ==================================================================
    print("\n" + "#"*70)
    print("#  PART 3: ANALYTICAL QUERIES")
    print("#"*70)

    # Query 1: Total premium collected during 2024
    run_query(conn, "Q1: Total Premium Collected During 2024", """
        SELECT 
            SUM(p.Premium_Amount) AS Total_Premium_2024
        FROM policies p
        WHERE strftime('%Y', p.Policy_Start_Date) = '2024'
    """)

    # Query 2: Total claim cost per year with monthly breakdown
    run_query(conn, "Q2: Total Claim Cost by Year and Month", """
        SELECT 
            strftime('%Y', c.Claim_Date) AS Claim_Year,
            strftime('%m', c.Claim_Date) AS Claim_Month,
            COUNT(*) AS Num_Claims,
            SUM(c.Claim_Amount) AS Total_Claim_Cost
        FROM claims c
        GROUP BY Claim_Year, Claim_Month
        ORDER BY Claim_Year, Claim_Month
    """)

    # Query 3: Top 3 cities with highest claim-to-premium ratio
    run_query(conn, "Q3: Top 3 Cities by Claim-to-Premium Ratio", """
        SELECT 
            cust.City,
            SUM(cl.Claim_Amount) AS Total_Claims,
            SUM(p.Premium_Amount) AS Total_Premiums,
            ROUND(CAST(SUM(cl.Claim_Amount) AS FLOAT) / SUM(p.Premium_Amount), 4) AS Claim_to_Premium_Ratio
        FROM claims cl
        JOIN customers cust ON cl.Customer_ID = cust.Customer_ID
        JOIN policies p ON cl.Vehicle_ID = p.Vehicle_ID
        GROUP BY cust.City
        ORDER BY Claim_to_Premium_Ratio DESC
        LIMIT 3
    """)

    # Query 4: Average claim amount per vehicle model
    run_query(conn, "Q4: Average Claim Amount by Vehicle Model", """
        SELECT 
            v.Vehicle_Model,
            COUNT(cl.Claim_ID) AS Num_Claims,
            ROUND(AVG(cl.Claim_Amount), 2) AS Avg_Claim_Amount
        FROM claims cl
        JOIN vehicles v ON cl.Vehicle_ID = v.Vehicle_ID
        GROUP BY v.Vehicle_Model
        ORDER BY Avg_Claim_Amount DESC
    """)

    # Query 5: Customer segment (age group) with highest claims
    run_query(conn, "Q5: Claims by Customer Age Segment", """
        SELECT 
            CASE 
                WHEN cust.Age BETWEEN 18 AND 30 THEN '18-30'
                WHEN cust.Age BETWEEN 31 AND 50 THEN '31-50'
                WHEN cust.Age BETWEEN 51 AND 70 THEN '51-70'
            END AS Age_Group,
            COUNT(cl.Claim_ID) AS Total_Claims,
            SUM(cl.Claim_Amount) AS Total_Claim_Amount
        FROM claims cl
        JOIN customers cust ON cl.Customer_ID = cust.Customer_ID
        GROUP BY Age_Group
        ORDER BY Total_Claims DESC
    """)

    # ==================================================================
    # PART 4: BONUS QUESTIONS
    # ==================================================================
    print("\n" + "#"*70)
    print("#  PART 4: BONUS QUESTIONS")
    print("#"*70)

    # Bonus 1: Predict expected claim amount for March 2026
    run_query(conn, "BONUS Q1: Predicted Claim Amount for March 2026", """
        SELECT 
            SUM(Claim_Amount) AS Total_Claims_Jan_Feb_2026,
            COUNT(*) AS Num_Claims_Jan_Feb_2026,
            ROUND(SUM(Claim_Amount) / 59.0, 2) AS Avg_Daily_Claim_Amount,
            ROUND((SUM(Claim_Amount) / 59.0) * 31, 2) AS Predicted_March_2026_Claim
        FROM claims
        WHERE Claim_Date >= '2026-01-01' AND Claim_Date <= '2026-02-28'
    """)

    # Bonus 2: Additional revenue if 4-year premium increased by 10%
    run_query(conn, "BONUS Q2: Additional Revenue from 10% Premium Increase on 4-Year Policies", """
        SELECT 
            SUM(Premium_Amount) AS Current_4yr_Premium,
            ROUND(SUM(Premium_Amount) * 0.10, 2) AS Additional_Revenue_10pct
        FROM policies
        WHERE Policy_Tenure = 4
    """)

    # Bonus 3: Loss Ratio (Total Claims / Total Premiums)
    run_query(conn, "BONUS Q3: Loss Ratio (Total Claims / Total Premiums)", """
        SELECT 
            (SELECT SUM(Claim_Amount) FROM claims) AS Total_Claims,
            (SELECT SUM(Premium_Amount) FROM policies) AS Total_Premiums,
            ROUND(
                CAST((SELECT SUM(Claim_Amount) FROM claims) AS FLOAT) / 
                (SELECT SUM(Premium_Amount) FROM policies), 
                4
            ) AS Loss_Ratio
    """)

    conn.close()
    print("\n✅ All analytical queries completed!")


if __name__ == "__main__":
    main()
