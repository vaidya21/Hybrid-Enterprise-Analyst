from sqlalchemy import text
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.config import settings
from app.db.mysql_conn import engine, get_db_schema_description

# 1. Model & Parser
model = ChatGroq(
    api_key=settings.GROQ_API_KEY,
    model=settings.LLM_MODEL,
    temperature=0
)
parser = StrOutputParser()

# 2. PromptTemplate
prompt = PromptTemplate(
    template="""
    You are a MySQL expert. Write ONLY a valid MySQL SELECT query for the question below.
    Do not include markdown, backticks, or explanation.

    Important Rules:
    - Always JOIN `customers` table when the question involves delivery rules, city, or customer tier.
    - `orders.delivery_days` is the actual number of days taken to deliver the order.
    - Always include `order_id`, `customer name`, `city`, `tier`, and `delivery_days` when listing orders.
    - Use ONLY SELECT statements.
    - For string filters like status or tier, always use LOWER(column) = 'lowercase_value' (e.g., LOWER(o.status) = 'delivered', LOWER(r.status) = 'pending') so case differences never return empty results.

    Database Schema:
    {schema}

    Question: {question}
    {error_feedback}
    """,
    input_variables=["schema", "question", "error_feedback"]
)

# 3. Chain
sql_chain = prompt | model | parser

def run_text_to_sql(question: str):
    schema = get_db_schema_description()
    error_feedback = ""

    # 2 attempts: 1st normal + 1 auto-fix if MySQL gives an error
    for attempt in range(2):
        raw_sql = sql_chain.invoke({
            "schema": schema,
            "question": question,
            "error_feedback": error_feedback
        })

        clean_sql = raw_sql.replace("```sql", "").replace("```", "").strip()
        if not clean_sql.endswith(";"):
            clean_sql += ";"

        # Safety check: Only allow SELECT queries
        if not clean_sql.upper().startswith("SELECT"):
            raise ValueError("Only SELECT queries are allowed!")

        try:
            with engine.connect() as conn:
                result = conn.execute(text(clean_sql))
                rows = [dict(row._mapping) for row in result.fetchall()]

            final_rows = []
            for row in rows[:25]:
                clean_row = {}
                for k, v in row.items():
                    if hasattr(v, "as_tuple"):
                        clean_row[k] = float(v)
                    elif hasattr(v, "isoformat"):
                        clean_row[k] = str(v)
                    else:
                        clean_row[k] = v
                final_rows.append(clean_row)

            return clean_sql, final_rows

        except Exception as e:
            error_feedback = f"Previous query failed with MySQL error: {e}. Fix it."

    raise RuntimeError("Failed to generate valid SQL query.")

