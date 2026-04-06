import psycopg2
import json
import sys

def get_metadata(port, db_name):
    try:
        config = {
            "host": "localhost",
            "port": port,
            "user": "user",
            "password": "password",
            "database": db_name,
            "connect_timeout": 5
        }
        print(f"Connecting to {db_name} on port {port}...")
        conn = psycopg2.connect(**config)
        cur = conn.cursor()
        
        # This query is the 'heart' of the discovery phase
        query = """
        SELECT table_name, column_name, data_type 
        FROM information_schema.columns 
        WHERE table_schema = 'public';
        """
        cur.execute(query)
        rows = cur.fetchall()
        
        if not rows:
            print(f"Warning: No tables found in {db_name}. Did the SQL injection work?")
            return {}

        schema = {}
        for table, col, dtype in rows:
            if table not in schema: schema[table] = []
            schema[table].append({"column": col, "type": dtype})
        
        cur.close()
        conn.close()
        return schema

    except Exception as e:
        print(f"Error connecting to {db_name}: {e}")
        return None

if __name__ == "__main__":
    print("--- STARTING INTROSPECTION ---")
    
    source = get_metadata("5431", "legacy_db")
    target = get_metadata("5432", "modern_db")
    
    if source and target:
        print("\n--- SOURCE METADATA ---")
        print(json.dumps(source, indent=2))
        
        print("\n--- TARGET METADATA ---")
        print(json.dumps(target, indent=2))
    else:
        print("\nFailed to retrieve metadata from one or both databases.")