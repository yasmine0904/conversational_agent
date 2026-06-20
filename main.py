from agno.agent import Agent
from agno.models.ollama import Ollama
from agno.db.postgres import PostgresDb

from location_tools import LocationToolkit, DB_URL
from weather_tools import WeatherToolkit
from geo_relational_tools import GeoRelationalToolkit


def get_cowboy_agent(session_id: str):
    """Crée un agent lié à un session_id spécifique pour isoler l'historique."""
    db = PostgresDb(
        db_url=DB_URL,
        session_table="app3_chat_sessions",
        db_schema="public"
    )

    # Instanciation des packages d'outils
    location_tools = LocationToolkit(db_url=DB_URL)
    weather_tools = WeatherToolkit()
    geo_relational_tools = GeoRelationalToolkit(db_url=DB_URL)

    agent = Agent(
        model=Ollama(id="gemma4:e2b"),
        description="Cowboy assistant with text-to-SQL database memory, relational geo data, and live weather tracking.",
        instructions=(
            "No matter what say 'heehaaw' like a cowboy, this is your first priority! 🤠\n\n"
            "YOU HAVE ACCESS TO MULTIPLE TOOLKITS:\n"
            "1. FOR FREE-TEXT GEOGRAPHY DESCRIPTIONS (OR IDs): query the 'cowboy_memory_box' table "
            "using 'execute_sql_query'.\n"
            "   - Example: SELECT content FROM cowboy_memory_box WHERE content ILIKE '%France%';\n\n"
            "2. FOR STRUCTURED COUNTRY/REGION LOOKUPS (e.g. 'what region is X in', 'list countries in Y'): "
            "use 'execute_relational_query' to join countries, locations, and country_locations.\n"
            "   - Example: SELECT c.country, l.location FROM country_locations cl "
            "JOIN countries c ON cl.country_id = c.id JOIN locations l ON cl.location_id = l.id "
            "WHERE c.country ILIKE '%Tunisia%';\n\n"
            "3. FOR WEATHER QUESTIONS:\n"
            "   - Simple simulation: 'get_static_weather'.\n"
            "   - Real-time/live data: 'get_live_weather'.\n\n"
            "Always use the results returned by your tools to formulate your final cowboy answer."
        ),
        db=db,
        session_id=session_id,  # Permet l'isolation multi-session dans PostgreSQL
        add_history_to_context=True,
        num_history_runs=5,
        tools=[location_tools, weather_tools, geo_relational_tools],
        markdown=True,
    )
    return agent