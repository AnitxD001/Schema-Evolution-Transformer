import psycopg2

# DB Configurations
SOURCE_CONFIG = {"host": "localhost", "port": "5431", "user": "user", "password": "password", "database": "legacy_db"}
TARGET_CONFIG = {"host": "localhost", "port": "5432", "user": "user", "password": "password", "database": "modern_db"}

def run_migration():
    try:
        # 1. Connect to both
        s_conn = psycopg2.connect(**SOURCE_CONFIG)
        t_conn = psycopg2.connect(**TARGET_CONFIG)
        s_cur = s_conn.cursor()
        t_cur = t_conn.cursor()

        print("--- STARTING DATA MIGRATION ---")

        # 2. Get the messy data from Source
        s_cur.execute("SELECT customer_info, product_details FROM legacy_orders;")
        rows = s_cur.fetchall()

        for row in rows:
            cust_info, prod_info = row
            
            # 3. Apply the AI's Transformation Logic (Hardcoded from Phase 2 for now)
            # In a full system, you'd parse the JSON from mapper.py dynamically
            name = cust_info.split(' | ')[0]
            email = cust_info.split(' | ')[1]
            p_name = prod_info.split(' - ')[0]

            # 4. Insert into Target
            t_cur.execute(
                "INSERT INTO customers (full_name, email) VALUES (%s, %s) ON CONFLICT DO NOTHING;",
                (name, email)
            )
            t_cur.execute(
                "INSERT INTO products (name) VALUES (%s) ON CONFLICT DO NOTHING;",
                (p_name,)
            )
            print(f"Migrated: {name} | {p_name}")

        t_conn.commit()
        print("\n--- MIGRATION SUCCESSFUL ---")

    except Exception as e:
        print(f"Migration Failed: {e}")
    finally:
        s_conn.close()
        t_conn.close()

if __name__ == "__main__":
    run_migration()