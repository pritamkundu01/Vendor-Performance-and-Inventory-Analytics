"""
Script Name: get_vendor_summary.py
Purpose: 
    Automates the end-to-end ETL (Extract, Transform, Load) pipeline to build 
    the 'vendor_sales_summary' table in MySQL for vendor performance analysis.

Workflow & Functions:
    1. Logging Setup:
       Records execution progress, sample DataFrame previews, and any errors 
       into 'logs/get_vendor_summary.log'.
       
    2. create_vendor_summary(conn):
       - Connects to the MySQL database and runs an optimized SQL CTE query.
       - Aggregates and joins data across three tables: 'purchases', 
         'purchase_prices', 'sales', and 'vendor_invoice'.
       - Returns a combined raw summary DataFrame.
       
    3. clean_data(df):
       - Converts 'Volume' to float and fills missing (NaN) values with 0.
       - Strips extra spaces from 'VendorName' and 'Description'.
       - Calculates four business KPIs: GrossProfit, ProfitMargin, 
         StockTurnover, and SalestoPurchaseRatio.
       - Replaces infinity values (inf/-inf) from division by zero with 0 
         to ensure MySQL compatibility.
       
    4. Main Execution (__main__):
       - Establishes the MySQL connection engine.
       - Runs create_vendor_summary() and clean_data() sequentially.
       - Calls the imported ingest_db() function from 'ingestion_db.py' to 
         save the final table into MySQL.
"""




"""
Script Name: get_vendor_summary.py
Purpose: 
    Automates the end-to-end ETL pipeline to build, clean, and load the 
    'vendor_sales_summary' table into MySQL using the existing connection 
    and ingestion utilities from 'ingestion_db.py'.
"""

import os
import pandas as pd
import numpy as np
import logging
from sqlalchemy import text
from ingestion_db import ingest_db, engine

# --- UPDATED PATH ALIGNMENT & LOGGING ---
# Placed AFTER importing ingestion_db so force=True routes logs to get_vendor_summary.log
log_directory = "../logs"
os.makedirs(log_directory, exist_ok=True)

logging.basicConfig(
    filename=os.path.join(log_directory, "get_vendor_summary.log"),
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode="a",
    force=True
)


# =========================================================================
# FUNCTIONS & PIPELINE STEPS
# =========================================================================

def create_vendor_summary(engine):
    """
    Executes an optimized SQL CTE query to aggregate and merge purchase, 
    sales, and freight records from MySQL into a base summary DataFrame.
    """
    vendor_sales_summary = pd.read_sql_query("""
    WITH FreightSummary AS (
        SELECT 
            VendorNumber, 
            SUM(Freight) AS FreightCost
        FROM vendor_invoice
        GROUP BY VendorNumber
    ),
    PurchaseSummary AS (
        SELECT 
            p.VendorNumber,
            p.VendorName,
            p.Brand,
            p.Description,
            p.PurchasePrice,
            pp.Price AS ActualPrice,
            pp.Volume,
            SUM(p.Quantity) AS TotalPurchaseQuantity,
            SUM(p.Dollars) AS TotalPurchaseDollars
        FROM purchases p
        JOIN purchase_prices pp
            ON p.Brand = pp.Brand
        WHERE p.PurchasePrice > 0
        GROUP BY p.VendorNumber, p.VendorName, p.Brand, p.Description, p.PurchasePrice, pp.Price, pp.Volume
    ),
    SalesSummary AS (
        SELECT 
            VendorNo,
            Brand,
            SUM(SalesQuantity) AS TotalSalesQuantity,
            SUM(SalesDollars) AS TotalSalesDollars,
            SUM(SalesPrice) AS TotalSalesPrice,
            SUM(ExciseTax) AS TotalExciseTax
        FROM sales
        GROUP BY VendorNo, Brand
    )
    SELECT 
        ps.VendorNumber,
        ps.VendorName,
        ps.Brand,
        ps.Description,
        ps.PurchasePrice,
        ps.ActualPrice,
        ps.Volume,
        ps.TotalPurchaseQuantity,
        ps.TotalPurchaseDollars,
        ss.TotalSalesQuantity,
        ss.TotalSalesDollars,
        ss.TotalSalesPrice,
        ss.TotalExciseTax,
        fs.FreightCost
    FROM PurchaseSummary ps
    LEFT JOIN SalesSummary ss
        ON ps.VendorNumber = ss.VendorNo
        AND ps.Brand = ss.Brand
    LEFT JOIN FreightSummary fs
        ON ps.VendorNumber = fs.VendorNumber
    ORDER BY ps.TotalPurchaseDollars DESC;
    """, con=engine)
    
    return vendor_sales_summary


def clean_data(df):
    """
    Standardizes data types, handles missing/infinite values, trims strings, 
    and calculates key vendor profitability and turnover KPIs.
    """
    # Convert Volume to float
    df['Volume'] = df['Volume'].astype('float')
    
    # Fill missing values with 0
    df.fillna(0, inplace=True)
    
    # Strip trailing spaces from text columns
    df['VendorName'] = df['VendorName'].str.strip()
    df['Description'] = df['Description'].str.strip()
    
    # Create calculated business KPI columns
    df['GrossProfit'] = df['TotalSalesDollars'] - df['TotalPurchaseDollars']
    df['ProfitMargin'] = (df['GrossProfit'] / df['TotalSalesDollars']) * 100
    df['StockTurnover'] = df['TotalSalesQuantity'] / df['TotalPurchaseQuantity']
    df['SalestoPurchaseRatio'] = df['TotalSalesDollars'] / df['TotalPurchaseDollars']
    
    # Replace inf and -inf from division by zero so MySQL accepts the rows
    df.replace([np.inf, -np.inf], 0, inplace=True)
    
    return df


# =========================================================================
# PIPELINE EXECUTION GATEKEEPER
# =========================================================================

if __name__ == '__main__':
    logging.info('Creating Vendor Summary Table.....')
    summary_df = create_vendor_summary(engine)
    logging.info(summary_df.head())
    
    logging.info('Cleaning Data.....')
    clean_df = clean_data(summary_df)
    logging.info(clean_df.head())
    
    logging.info('Ingesting data.....')
    ingest_db(clean_df, 'vendor_sales_summary', engine)

    # Add the composite Primary Key right after the table is created
    logging.info('Adding Primary Key.....')
    with engine.begin() as conn:
        conn.execute(text("ALTER TABLE vendor_sales_summary ADD PRIMARY KEY (VendorNumber, Brand);"))
    
    logging.info('Completed')

