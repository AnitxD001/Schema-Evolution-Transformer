import pandas as pd
import psycopg2
import json
import re
import logging
from tqdm import tqdm
from langchain_ollama import OllamaLLM

# --- INITIALIZATION ---
# Initialize Logging
logging.basicConfig(
    filename='transformation_audit.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Initialize AI
llm = OllamaLLM(model="llama3.2:3b", temperature=0)

# Database Configuration
DB_CONFIG = {
    "host": "localhost", 
    "port": "5431", 
    "user": "user", 
    "password": "password", 
    "database": "legacy_db"
}
INPUT_FILE = "college_students_messy.csv"

def run_universal_transformation():
    logging.info("Starting Universal Transformation Process")
    
    # User Input
    print("\n--- UNIVERSAL DATA TRANSFORMER ---")
    user_request = input("Enter requested columns (comma separated): ")
    target_schema = [col.strip() for col in user_request.split(",")]
    logging.info(f"User requested schema: {target_schema}")

    # Load Source File
    try:
        df = pd.read_csv(INPUT_FILE)
        sample_data = df.head(2).to_string()
        logging.info(f"Successfully loaded {INPUT_FILE}")
    except FileNotFoundError:
        logging.error(f"Input file {INPUT_FILE} not found")
        print(f"Error: {INPUT_FILE} not found.")
        return

    # AI Prompt Construction
    prompt = f"""
    [SYSTEM]: You are a Senior Data Engineer. Return ONLY a valid JSON object. 
    Use DOUBLE QUOTES (") for all keys and strings. No single quotes for keys.

    [SAMPLE DATA]: 
    {sample_data}

    [TARGET SCHEMA]: {target_schema}

    [TASK]: 
    1. Identify delimiters in 'student_blob' and 'academic_blob'.
    2. Write PostgreSQL 'split_part' commands to extract the columns.
    3. Use nested split_part for sub-string extraction (e.g., first_name from name).

    [OUTPUT FORMAT]:
    {{
      "mappings": [
        {{"column": "col_name", "sql": "split_part(...)"}}
      ]
    }}
    """

    print("\nAI is analyzing data patterns and architecting SQL logic...")
    response = llm.invoke(prompt)
    logging.info(f"AI Response received: {response}")
    
    # JSON Parsing with fallback
    try:
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if not match:
            raise ValueError("No JSON found")
        mapping_rules = json.loads(match.group().replace("'", '"'))
        logging.info("Successfully parsed AI mapping rules")
    except Exception as e:
        logging.error(f"JSON Parsing Error: {e}")
        print("Error: AI returned invalid formatting. Check transformation_audit.log.")
        return

    # Database Operations
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        # Staging
        cur.execute("DROP TABLE IF EXISTS universal_stage;")
        cols_def = ", ".join([f"{c} TEXT" for c in df.columns])
        cur.execute(f"CREATE TABLE universal_stage ({cols_def});")

        # Progress Bar for Data Seeding
        print("\nUploading data to staging environment:")
        for _, row in tqdm(df.iterrows(), total=len(df), unit="row"):
            cur.execute(f"INSERT INTO universal_stage VALUES ({', '.join(['%s']*len(row))})", tuple(row))

        # Build and Execute Transformation
        select_parts = [f"{m['sql']} AS {m['column']}" for m in mapping_rules['mappings']]
        final_query = f"SELECT {', '.join(select_parts)} FROM universal_stage;"
        logging.info(f"Generated SQL Query: {final_query}")
        
        print("\nExecuting transformation logic...")
        cur.execute(final_query)
        results = cur.fetchall()
        
        # Export
        output_cols = [m['column'] for m in mapping_rules['mappings']]
        structured_df = pd.DataFrame(results, columns=output_cols)
        structured_df.to_csv("structured_output.csv", index=False)
        
        logging.info(f"Successfully exported {len(structured_df)} rows to structured_output.csv")
        print("\n--- TRANSFORMATION SUCCESSFUL ---")
        print(f"Results saved to structured_output.csv")
        print(f"Audit log updated in transformation_audit.log")

    except Exception as db_error:
        logging.error(f"Database Error: {db_error}")
        print(f"Database Error: {db_error}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    run_universal_transformation()