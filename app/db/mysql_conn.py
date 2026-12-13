from sqlalchemy import create_engine, inspect
from app.config import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

def get_db_schema_description() -> str:
    inspector = inspect(engine)
    schema_lines = [
        "Note: All monetary columns (amount, requested_amount) are in Indian Rupees (INR / ₹)."
    ]

    for table_name in inspector.get_table_names():
        columns = inspector.get_columns(table_name)
        col_list = [f"{col['name']} ({col['type']})" for col in columns]
        schema_lines.append(f"Table `{table_name}`: {', '.join(col_list)}")

    return "\n".join(schema_lines)
