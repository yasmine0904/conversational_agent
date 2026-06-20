from agno.tools import Toolkit
from sqlalchemy import create_engine, text


class GeoRelationalToolkit(Toolkit):
    def __init__(self, db_url: str):
        super().__init__(name="geo_relational_toolkit")
        self.db_url = db_url
        self.engine = create_engine(db_url)
        self.register(self.execute_relational_query)

    def execute_relational_query(self, sql_query: str) -> str:
        """
        Executes a raw SQL SELECT query against the relational geography schema.
        Use this tool whenever the question involves linking a country to its location/region
        (e.g. "which region is Tunisia in?", "list all countries in South America").

        Schema:
        - countries(id SERIAL PRIMARY KEY, country TEXT)
        - locations(id SERIAL PRIMARY KEY, location TEXT)
        - country_locations(id SERIAL PRIMARY KEY, country_id INTEGER FK -> countries.id,
                             location_id INTEGER FK -> locations.id)

        To answer "what region is France in", join like:
        SELECT c.country, l.location
        FROM country_locations cl
        JOIN countries c ON cl.country_id = c.id
        JOIN locations l ON cl.location_id = l.id
        WHERE c.country ILIKE '%France%';

        To answer "which countries are in South America":
        SELECT c.country
        FROM country_locations cl
        JOIN countries c ON cl.country_id = c.id
        JOIN locations l ON cl.location_id = l.id
        WHERE l.location ILIKE '%South America%';
        """
        print(f"\n[Toolkit Log] Execution du SQL relationnel : {sql_query}")
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(sql_query)).fetchall()
                if not result:
                    return "No records found matching that query."
                return "Query results:\n" + "\n".join(str(row) for row in result)
        except Exception as e:
            return f"SQL Execution Error: {str(e)}"