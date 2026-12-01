
# Enterprise SQL-to-LLM Automated Executive Reporting Pipeline

An end-to-end automated data analytics and executive reporting pipeline built with **Python**, **SQL**, **Pandas**, and **Google Gemini API**. 

Designed for Business Intelligence (BI) and Data Analysis workflows, this project demonstrates how organizations can safely combine **deterministic SQL/Pandas aggregations** with **Large Language Model (LLM) narrative summarization**—eliminating arithmetic hallucinations while accelerating management reporting.

---

## Business Problem & Solution

* **Problem:** Business Analysts and BI teams spend hours manually querying transactional databases, reconciling regional metrics, and writing recurring narrative summaries for leadership. Feeding raw database rows directly into an LLM often leads to calculation errors and data privacy risks.
* **Solution:** This pipeline separates **calculation** from **summarization**:
  1. **Parameterized SQL Extraction:** Safely queries relational records using bind variables to prevent SQL injection.
  2. **Deterministic Aggregation (Pandas):** Computes exact regional revenue totals, category shares, and variances in Python before invoking any AI model.
  3. **Constrained LLM Summarization:** Passes only aggregated metrics and operational notes to Gemini with strict prompt guardrails to generate an auditable executive briefing.

---

## Project Structure

```text
enterprise-sql-llm-reporting-pipeline/
├── sql_to_llm_report.py   # Main ETL, aggregation, and LLM reporting script
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variable template
├── .gitignore             # Excludes local DBs, .env, and cache files
└── README.md              # Project documentation
