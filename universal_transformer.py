import pandas as pd
import psycopg2
import json
import re
import logging
import os
from tqdm import tqdm
from langchain_ollama import OllamaLLM

# --- CONFIGURATION ---
DB_CONFIG = {
    "host": "localhost", 
    "port": "5431", 
    "user": "user", 
    "password": "password", 
    "database": "legacy_db"
}
INPUT_FILE = "college_students_messy.csv"
LOG_FILE = "transformation_audit.log"

# Initialize AI
llm = OllamaLLM(model="llama3.2:3b", temperature=0)

def clear_audit_log():
    """Wipes the log file at the start of every session."""
    with open(LOG_FILE, 'w') as f:
        f.write("--- TRANSFORMATION AUDIT START ---\n")
    print("Professional Audit Log Initialized.")

# Setup Logging
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def get_sql_for_column(column_name, sample_row):
    blob_map = {
        "first_name": "student_blob", "last_name": "student_blob",
        "email_id": "student_blob", "phone_number": "student_blob",
        "department": "academic_blob", "roll_no": "academic_blob",
        "semester": "academic_blob"
    }
    source_blob = blob_map.get(column_name.lower(), "student_blob")

    prompt = f"""
    [SYSTEM]: You are a SQL string parser. 
    [TASK]: Provide ONLY the PostgreSQL 'split_part' logic to extract {column_name} from the column '{source_blob}'.
    - student_blob format: "Name | Email | Phone"
    - academic_blob format: "Dept - Roll: XXX - Sem: X"

    [STRICT]: Do NOT include 'SELECT', 'AS', 'FROM', or semicolons. 
    Return ONLY the function call.
    Example: split_part({source_blob}, ' | ', 1)
    """
    
    response = llm.invoke(prompt).strip()
    logging.info(f"Raw AI Response for {column_name}: {response}")

    # --- AGGRESSIVE CLEANING ---
    # 1. Remove Markdown code blocks
    logic = re.sub(r'```sql|```', '', response).strip()
    
    # 2. Remove "SELECT " from the start
    logic = re.sub(r'(?i)^SELECT\s+', '', logic)
    
    # 3. Remove everything from " AS " onwards (aliases)
    logic = re.sub(r'(?i)\s+AS\s+.*', '', logic)
    
    # 4. Remove everything from " FROM " onwards (table names)
    logic = re.sub(r'(?i)\s+FROM\s+.*', '', logic)
    
    # 5. Strip semicolons and whitespace
    logic = logic.replace(';', '').strip()

    # Final Check: If the AI failed and returned nothing, provide a safe NULL
    if "split_part" not in logic.lower():
        logging.warning(f"AI failed to provide logic for {column_name}. Using NULL.")
        return "NULL"

    return logic

def run_universal_transformation():
    clear_audit_log()
    
    print("\n--- UNIVERSAL DATA TRANSFORMER ---")
    user_request = input("Enter requested columns (e.g. first_name, last_name, email_id, department): ")
    target_schema = [col.strip() for col in user_request.split(",")]

    try:
        df = pd.read_csv(INPUT_FILE)
        sample_row = df.iloc[0].to_dict()
    except Exception as e:
        print(f"File Error: {e}")
        return

    # Phase 1: AI Reasoning
    mappings = []
    print("\nAI is generating transformation logic for each column...")
    for col in tqdm(target_schema, desc="Architecting Schema"):
        sql_logic = get_sql_for_column(col, sample_row)
        mappings.append({"column": col, "sql": sql_logic})
        logging.info(f"Mapped {col} -> {sql_logic}")

    # Phase 2: Database Operations
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        # Setup Staging
        cur.execute("DROP TABLE IF EXISTS universal_stage;")
        cur.execute("CREATE TABLE universal_stage (id TEXT, student_blob TEXT, academic_blob TEXT);")

        print("\nSeeding 100 records into Docker Staging:")
        for _, row in tqdm(df.iterrows(), total=len(df), unit="row"):
            cur.execute("INSERT INTO universal_stage VALUES (%s, %s, %s)", tuple(row))

        # Build Global Transformation Query
        select_parts = [f"{m['sql']} AS {m['column']}" for m in mappings]
        final_query = f"SELECT {', '.join(select_parts)} FROM universal_stage;"
        
        print("\nExecuting Final SQL Query...")
        logging.info(f"Final Query: {final_query}")
        cur.execute(final_query)
        results = cur.fetchall()
        
        # Export to CSV
        structured_df = pd.DataFrame(results, columns=target_schema)
        structured_df.to_csv("structured_output.csv", index=False)
        
        print("\n--- TRANSFORMATION SUCCESSFUL ---")
        print(f"Generated {len(structured_df)} clean records in 'structured_output.csv'")
        print("\nPreview of extracted data:")
        print(structured_df.head(5))
        
    except Exception as db_err:
        print(f"Database Error: {db_err}")
        logging.error(f"Database Error: {db_err}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    run_universal_transformation()