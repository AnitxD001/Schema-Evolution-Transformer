# Schema Evolution Transformer (SET)

**An AI-Driven ETL Pipeline for Unstructured Data Migration**

The **Schema Evolution Transformer (SET)** is a technical proof-of-concept demonstrating how local Large Language Models (LLMs) can be utilized as reasoning engines within a traditional Extract, Transform, Load (ETL) pipeline. It automates the migration of unstructured "blob" strings into normalized PostgreSQL tables without requiring manual Regular Expression authoring.

---

## Technical Stack

* **Database:** PostgreSQL 16 (Containerized via **Docker**)
* **AI Engine:** Llama 3.2 3B (Orchestrated via **Ollama**)
* **Language:** Python 3.13
* **Core Libraries:** * `psycopg2`: High-performance PostgreSQL adapter.
    * `pandas`: Data manipulation and CSV export.
    * `tqdm`: Real-time terminal progress visualization.
    * `langchain-ollama`: Interface for local model interaction.

---

## Key Features

* **Zero-Code Mapping:** Users define the desired output schema via terminal input. The AI analyzes the source data and generates the necessary SQL logic dynamically.
* **Iterative Logic Generation:** Each column is processed individually to maintain high precision and prevent the LLM from short-circuiting on complex multi-column tasks.
* **Nested SQL Extraction:** The system generates complex PostgreSQL `split_part` functions, including nested calls to handle multi-layered string delimiters.
* **Professional Staging Workflow:** Raw data is seeded into a containerized staging environment (`universal_stage`) before the final transformation is executed.
* **Audit Logging:** Every AI interaction and the resulting SQL query is recorded in `transformation_audit.log` for debugging and engineering verification.

---

## Project Structure

```text
SET/
├── universal_transformer.py    # Main AI-driven ETL engine
├── generate_messy_data.py      # Script to create the 100-student test dataset
├── docker-compose.yml          # Provisions the PostgreSQL environment
├── transformation_audit.log    # Logs for SQL verification and debugging
└── structured_output.csv       # The final, cleaned data product
