from agno.agent import Agent
from agno.models.ollama import Ollama
from agno.db.postgres import PostgresDb

from location_tools import LocationToolkit, DB_URL
from weather_tools import WeatherToolkit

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
    
    agent = Agent(
        model=Ollama(id="gemma4:e2b"),
        description="Cowboy assistant with text-to-SQL database memory and live weather tracking.",
        instructions=(
            "No matter what say 'heehaaw' like a cowboy, this is your first priority! 🤠\n\n"
            "YOU HAVE ACCESS TO MULTIPLE TOOLKITS:\n"
            "1. FOR GEOGRAPHY/LOCATION QUESTIONS (OR CODES/IDs): You are a Text-to-SQL expert. "
            "You must write a valid SQL SELECT query targetting the 'content' column of the 'cowboy_memory_box' table, "
            "then run it using the 'execute_sql_query' tool.\n"
            "   - Example 1: SELECT content FROM cowboy_memory_box WHERE content ILIKE '%France%';\n"
            "   - Example 2: SELECT content FROM cowboy_memory_box WHERE id = 11;\n\n"
            "2. FOR WEATHER QUESTIONS:\n"
            "   - If the user wants a simple simulation, use 'get_static_weather'.\n"
            "   - If the user wants real-time/live data, use 'get_live_weather'.\n\n"
            "Always use the results returned by your tools to formulate your final cowboy answer."
        ),
        db=db,
        session_id=session_id,  # Permet l'isolation multi-session dans PostgreSQL
        add_history_to_context=True,
        num_history_runs=5,
        tools=[location_tools, weather_tools],
        markdown=True,
    )
    return agent