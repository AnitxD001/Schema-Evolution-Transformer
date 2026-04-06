from langchain_ollama import OllamaLLM
import json

# 1. Use the smaller, faster model (llama3.2)
llm = OllamaLLM(model="llama3.2:3b", temperature=0)

def get_ai_mapping():
    prompt = """
    [SYSTEM]: You are a SQL Migration Expert. Return ONLY valid JSON.
    
    [CONTEXT]: 
    SOURCE: 'legacy_orders' (customer_info: "Name | Email | Phone", product_details: "Product - Price - Category")
    TARGET: 'customers' (full_name, email, phone), 'products' (name, price, category)

    [TASK]: Provide SQL 'split_part' commands for mapping.
    [OUTPUT]: 
    {
      "mappings": [
        {"target_table": "customers", "target_col": "full_name", "sql": "split_part(customer_info, ' | ', 1)"},
        {"target_table": "customers", "target_col": "email", "sql": "split_part(customer_info, ' | ', 2)"},
        {"target_table": "products", "target_col": "name", "sql": "split_part(product_details, ' - ', 1)"}
      ]
    }
    """
    
    print("Connecting to local Llama3.2 (Optimized)...")
    try:
        response = llm.invoke(prompt)
        return response
    except Exception as e:
        return f"Still having trouble: {e}"

if __name__ == "__main__":
    print("--- PHASE 2: SEMANTIC MAPPING (RETRY) ---")
    plan = get_ai_mapping()
    print("\n--- AI GENERATED PLAN ---")
    print(plan)