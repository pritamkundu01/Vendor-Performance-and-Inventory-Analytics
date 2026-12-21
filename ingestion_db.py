import os
import logging
import time
import urllib.parse
import pandas as pd
from sqlalchemy import create_engine

# # 1. Put your password safely inside a standard text string
raw_password = "PKP@s12#21"

# # 2. Safely encode the special '@' character so it works in the URL link
safe_password = urllib.parse.quote_plus(raw_password)

# # 3. Create the engine connection string using the safe password
engine = create_engine(
    f"mysql+pymysql://root:{safe_password}@localhost:3306/inventory"
)

# --- UPDATED PATH ALIGNMENT ---
# Path routing to handle running inside the 'notebooks' folder
log_directory = "../logs"

# Ensure the logs folder physically exists inside the data folder before writing to it
os.makedirs(log_directory, exist_ok=True)

# --- LOGGING CONFIGURATION ---
logging.basicConfig(
    filename=os.path.join(log_directory, "ingestion_db.log"),
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode="a",
    force=True  
)


# =========================================================================
# FUNCTIONS & PIPELINE STEPS
# =========================================================================

def ingest_db(df, table_name, engine):
    """
    Writes a Pandas DataFrame directly into a MySQL table using SQLAlchemy.

    Parameters:
    -----------
    df : pandas.DataFrame
        The data asset loaded from memory to inject into the database.
    table_name : str
        The designated name for the table inside the database schema.
    engine : sqlalchemy.engine.Engine
        The active connection pooling client linked to the target database service.
    """
    df.to_sql(table_name, con=engine, if_exists='replace', index=False)


def load_raw_data():
    """
    Scans the source data folder, loads raw vendor CSV records, tracks processing 
    performance times, and triggers database write operations for each asset.

    Behavior:
    ---------
    - Filters directory items strictly for files containing '.csv'.
    - Tracks start and end times to calculate processing latency.
    - Generates system logs for auditing ingestion milestones and run duration.
    """
    start = time.time()
    
    for file in os.listdir('../data'):
        if '.csv' in file:
            # Read the CSV asset from the data folder
            df = pd.read_csv('../data/' + file) 
            
            # Log data start state
            logging.info(f'Ingesting {file} in db')
            
            # Send file contents to the database ingestion runner
            ingest_db(df, file[:-4], engine) 
            
    end = time.time()
    total_time = (end - start) / 60 
    
    # Audit trail completions logged directly to your file
    logging.info('-------------Ingestion Complete-----------')
    logging.info(f'Total time Taken: {total_time} minutes')


# =========================================================================
# PIPELINE EXECUTION GATEKEEPER
# =========================================================================
if __name__ == '__main__':
    """
    Acts as the standard program entry point execution safeguard pattern.
    """
    load_raw_data()
