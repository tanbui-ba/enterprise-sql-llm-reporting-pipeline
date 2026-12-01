```python
import os
import sqlite3
from dotenv import load_dotenv
from google import genai
import pandas as pd

# Tải biến môi trường từ file .env (nếu có)
load_dotenv()


def init_sample_db(db_path: str = "enterprise_sales.db") -> None:
    """Khởi tạo cơ sở dữ liệu SQLite mẫu mô phỏng bảng giao dịch doanh nghiệp."""
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_sales (
                transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_date TEXT NOT NULL,
                region TEXT NOT NULL,
                category TEXT NOT NULL,
                revenue REAL NOT NULL,
                operational_notes TEXT
            )
        """)
        cursor.execute("DELETE FROM daily_sales")

        sample_data = [
            ("2026-11-28", "Toronto", "Software", 12500.0, "Enterprise license renewal for 3 corporate accounts."),
            ("2026-11-28", "Edmonton", "Hardware", 4200.0, "Partial shipment: 2 units backordered, tracking follow-up."),
            ("2026-11-29", "Toronto", "Consulting", 8900.0, "Completed phase-1 data warehouse discovery workshop."),
            ("2026-11-29", "Calgary", "Software", 6400.0, "New client onboarded for expanded analytics tier."),
            ("2026-11-30", "Edmonton", "Consulting", 5100.0, "Additional UAT validation cycle requested by client."),
        ]

        cursor.executemany(
            """
            INSERT INTO daily_sales (sale_date, region, category, revenue, operational_notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            sample_data,
        )
        conn.commit()


def extract_sales_dataframe(
    start_date: str, end_date: str, db_path: str = "enterprise_sales.db"
) -> pd.DataFrame:
    """Truy vấn dữ liệu an toàn bằng tham số (bind variables) và đổ vào Pandas DataFrame."""
    query = """
        SELECT
            sale_date,
            region,
            category,
            revenue,
            operational_notes
        FROM daily_sales
        WHERE sale_date BETWEEN ? AND ?
        ORDER BY sale_date ASC, region ASC
    """
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql_query(query, conn, params=(start_date, end_date))
    return df


def compute_deterministic_kpis(df: pd.DataFrame) -> str:
    """Tính toán chính xác các chỉ số KPI bằng Pandas trước khi gửi cho LLM."""
    if df.empty:
        return "No records found for the selected reporting period."

    total_revenue = df["revenue"].sum()

    by_region = (
        df.groupby("region", as_index=False)["revenue"]
        .sum()
        .sort_values(by="revenue", ascending=False)
    )
    by_region["share_pct"] = (by_region["revenue"] / total_revenue) * 100

    by_category = (
        df.groupby("category", as_index=False)["revenue"]
        .sum()
        .sort_values(by="revenue", ascending=False)
    )

    lines = [f"Total Revenue: ${total_revenue:,.2f} CAD", "\nRevenue by Region:"]
    for _, row in by_region.iterrows():
        lines.append(
            f"  - {row['region']}: ${row['revenue']:,.2f} CAD ({row['share_pct']:.1f}%)"
        )

    lines.append("\nRevenue by Category:")
    for _, row in by_category.iterrows():
        lines.append(f"  - {row['category']}: ${row['revenue']:,.2f} CAD")

    lines.append("\nOperational Notes Log:")
    for _, row in df.iterrows():
        note = row["operational_notes"] or "No notes"
        lines.append(
            f"  - [{row['sale_date']} | {row['region']} | {row['category']}]: {note}"
        )

    return "\n".join(lines)


def generate_executive_briefing(kpi_report_text: str) -> str:
    """Gửi báo cáo KPI đã tính toán cho Gemini API để viết tóm tắt điều hành."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Missing GEMINI_API_KEY environment variable.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are a Senior Data & Business Intelligence Analyst preparing a concise briefing for executive leadership.
Analyze the verified KPI metrics and operational logs below.

Formatting Requirements:
1. Revenue Overview: Summarize total performance and top-performing segments using the exact figures provided.
2. Operational Risks & Anomalies: Highlight delays, shortages, or scope changes mentioned in the logs.
3. Recommended Actions: Provide up to 3 concrete, actionable next steps.

Strict Guardrails:
- Use ONLY the numbers and facts provided below. Do not recalculate or invent figures.
- Keep the tone objective, concise, and executive-ready.

Verified Data:
{kpi_report_text}
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return response.text


def main() -> None:
    db_path = "enterprise_sales.db"
    init_sample_db(db_path)

    df_sales = extract_sales_dataframe("2026-11-28", "2026-11-30", db_path)
    kpi_summary = compute_deterministic_kpis(df_sales)
    executive_briefing = generate_executive_briefing(kpi_summary)

    print("=== DETERMINISTIC KPI SUMMARY (PYTHON / PANDAS) ===")
    print(kpi_summary)
    print("\n=== EXECUTIVE BRIEFING (LLM GENERATED) ===")
    print(executive_briefing)


if __name__ == "__main__":
    main()
