import psycopg2
import json
from langchain_ollama import OllamaLLM

# 1. Setup AI & DBs
llm = OllamaLLM(model="llama3.2:3b", temperature=0)
SOURCE_CONFIG = {"host": "localhost", "port": "5431", "user": "user", "password": "password", "database": "legacy_db"}
TARGET_CONFIG = {"host": "localhost", "port": "5432", "user": "user", "password": "password", "database": "modern_db"}

def get_mapping_rules():
    print("🤖 AI is analyzing the schema patterns...")
    prompt = "Return ONLY a JSON object: {'cust_split': ' | ', 'prod_split': ' - '}"
    response = llm.invoke(prompt)
    # Clean up the response in case AI adds markdown backticks
    clean_json = response.replace('```json', '').replace('```', '').strip()
    return json.loads(clean_json)

def run_smart_migration():
    rules = get_mapping_rules()
    c_sep = rules['cust_split']
    p_sep = rules['prod_split']

    try:
        s_conn = psycopg2.connect(**SOURCE_CONFIG)
        t_conn = psycopg2.connect(**TARGET_CONFIG)
        s_cur = s_conn.cursor(); t_cur = t_conn.cursor()

        s_cur.execute("SELECT customer_info, product_details FROM legacy_orders;")
        rows = s_cur.fetchall()

        success_count = 0
        fail_count = 0

        for row in rows:
            try:
                cust_info, prod_info = row
                
                # Dynamic transformation based on AI rules
                name_parts = cust_info.split(c_sep)
                prod_parts = prod_info.split(p_sep)

                # Robust check: ensure we have at least Name and Email
                if len(name_parts) < 2:
                    raise ValueError(f"Bad Customer Data: {cust_info}")

                name, email = name_parts[0], name_parts[1]
                p_name = prod_parts[0]

                t_cur.execute("INSERT INTO customers (full_name, email) VALUES (%s, %s) ON CONFLICT DO NOTHING;", (name, email))
                t_cur.execute("INSERT INTO products (name) VALUES (%s) ON CONFLICT DO NOTHING;", (p_name,))
                
                print(f"✅ Migrated: {name}")
                success_count += 1

            except Exception as row_error:
                print(f"❌ Skipped Row: {row_error}")
                fail_count += 1

        t_conn.commit()
        print(f"\n--- REPORT ---\nSuccess: {success_count}\nFailed: {fail_count}")

    finally:
        s_conn.close(); t_conn.close()

if __name__ == "__main__":
    run_smart_migration()