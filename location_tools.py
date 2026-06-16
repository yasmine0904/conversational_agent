from agno.tools import Toolkit
from sqlalchemy import create_engine, text

DB_URL = "postgresql+psycopg://postgres:admin123@localhost:5432/agno_memory"

class LocationToolkit(Toolkit):
    def __init__(self, db_url: str):
        super().__init__(name="location_toolkit")
        self.db_url = db_url
        self.engine = create_engine(db_url)
        
        # Initialisation automatique de la table au chargement du toolkit
        self._init_db()
        
        # Enregistrement de la méthode Text-to-SQL
        self.register(self.execute_sql_query)

    def _init_db(self):
        """Initialise la table et injecte les données géographiques de départ."""
        with self.engine.connect() as conn:
            with conn.begin():
                conn.execute(text("""
                CREATE TABLE IF NOT EXISTS cowboy_memory_box (
                    id SERIAL PRIMARY KEY,
                    content TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """))
        
        check_query = text("SELECT COUNT(*) FROM cowboy_memory_box;")
        initial_facts = [
            "France is located in Western Europe, and its capital city is Paris.",
            "Japan is an island nation located in East Asia, and its capital city is Tokyo.",
            "Canada is located in North America, and its capital city is Ottawa.",
            "Tunisia is located in North Africa, bordering the Mediterranean Sea, and its capital is Tunis.",
            "Italy is a peninsula located in Southern Europe, and its capital city is Rome."
        ]
        
        with self.engine.connect() as conn:
            count = conn.execute(check_query).scalar()
            if count == 0:
                insert_query = text("INSERT INTO cowboy_memory_box (content) VALUES (:info);")
                for fact in initial_facts:
                    conn.execute(insert_query, {"info": fact})
                conn.commit()
                print("[Database] Geography facts initialized.")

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