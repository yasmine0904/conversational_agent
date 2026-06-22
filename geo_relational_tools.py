from agno.tools import Toolkit
from sqlalchemy import create_engine, text

class GeoRelationalToolkit(Toolkit):
    def __init__(self, db_url: str):
        super().__init__(name="geo_relational_toolkit")
        self.db_url = db_url
        self.engine = create_engine(db_url)
        self.register(self.execute_relational_query)
        self.register(self.list_tables)
        self.register(self.describe_table)

    def execute_relational_query(self, sql_query: str) -> str:
        """Executes a raw SQL SELECT query against the relational geography database."""
        print(f"\n[Toolkit Log] Execution du SQL relationnel : {sql_query}")
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(sql_query)).fetchall()
                if not result:
                    return "No records found matching that query."
                return "Query results:\n" + "\n".join(str(row) for row in result)
        except Exception as e:
            return f"SQL Execution Error: {str(e)}"

    def list_tables(self) -> str:
        """Lists all tables available in the public schema."""
        print("\n[Toolkit Log] Listing available tables")
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = 'public' ORDER BY table_name;"
                )).fetchall()
                if not result:
                    return "No tables found in the public schema."
                tables = [row[0] for row in result]
                return "Available tables:\n" + "\n".join(f"- {t}" for t in tables)
        except Exception as e:
            return f"SQL Execution Error: {str(e)}"

    def describe_table(self, table_name: str) -> str:
        """Describes a table's columns/types and shows a few example rows. Pass the exact table name."""
        print(f"\n[Toolkit Log] Describing table: {table_name}")
        try:
            with self.engine.connect() as conn:
                # Validate the table actually exists before using its name directly
                # in a query below — table/column identifiers can't be parameter-bound,
                # so this whitelist check is what keeps it injection-safe.
                valid_tables = {
                    row[0] for row in conn.execute(text(
                        "SELECT table_name FROM information_schema.tables "
                        "WHERE table_schema = 'public';"
                    )).fetchall()
                }
                if table_name not in valid_tables:
                    return (
                        f"Table '{table_name}' not found. "
                        f"Available tables: {', '.join(sorted(valid_tables))}"
                    )

                columns = conn.execute(
                    text(
                        "SELECT column_name, data_type FROM information_schema.columns "
                        "WHERE table_schema = 'public' AND table_name = :table_name "
                        "ORDER BY ordinal_position;"
                    ),
                    {"table_name": table_name},
                ).fetchall()
                columns_str = "\n".join(f"- {col} ({dtype})" for col, dtype in columns)

                # Safe to interpolate here: table_name was just checked against the
                # real table list above.
                sample_rows = conn.execute(
                    text(f'SELECT * FROM "{table_name}" LIMIT 5;')
                ).fetchall()
                sample_str = (
                    "\n".join(str(row) for row in sample_rows)
                    if sample_rows else "(table is empty)"
                )

                return (
                    f"Table: {table_name}\n\n"
                    f"Columns:\n{columns_str}\n\n"
                    f"Example rows:\n{sample_str}"
                )
        except Exception as e:
            return f"SQL Execution Error: {str(e)}"