from agno.tools import Toolkit
from sqlalchemy import create_engine, text

DB_URL = "postgresql+psycopg://postgres:admin123@localhost:5432/agno_memory"


class LocationToolkit(Toolkit):
    def __init__(self, db_url: str):
        super().__init__(name="location_toolkit")
        self.db_url = db_url
        self.engine = create_engine(db_url)

        # Enregistrement de la méthode Text-to-SQL
        self.register(self.execute_sql_query)

    def execute_sql_query(self, sql_query: str) -> str:
        """
        Executes a raw SQL SELECT query against the 'cowboy_memory_box' table to find geography information.
        Use this tool whenever you need to search or ask questions about country locations, capitals, or specific IDs.
        The table structure is:
        - table name: cowboy_memory_box
        - columns: id (SERIAL), content (TEXT)
        """
        print(f"\n[Toolkit Log] Execution du SQL : {sql_query}")
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(sql_query)).fetchall()
                if not result:
                    return "No records found matching that query."
                return "Query results:\n" + "\n".join(str(row) for row in result)
        except Exception as e:
            return f"SQL Execution Error: {str(e)}"
        










        