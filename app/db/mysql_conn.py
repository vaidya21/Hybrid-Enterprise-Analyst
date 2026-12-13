import ssl
from sqlalchemy import create_engine, inspect
from app.config import settings

ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"ssl": ssl_context} if "tidbcloud" in settings.DATABASE_URL else {}
)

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
