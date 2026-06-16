import requests
from agno.tools import Toolkit

class WeatherToolkit(Toolkit):
    def __init__(self):
        super().__init__(name="weather_toolkit")
        self.register(self.get_static_weather)
        self.register(self.get_live_weather)

    def get_static_weather(self, location: str) -> str:
        """
        Obtient la météo statique (simulation) pour une ville donnée.
        """
        print(f"\n[Toolkit Log] Appel de 'get_static_weather' pour : {location}")
        location_lower = location.lower()
        if "paris" in location_lower:
            return "Il fait 22°C avec un ciel partiellement nuageux à Paris."
        elif "tunis" in location_lower:
            return "Il fait magnifiquement chaud et ensoleillé, 32°C à Tunis."
        else:
            return f"Météo simulée pour {location} : 20°C, temps variable."

    def get_live_weather(self, location: str) -> str:
        """
        Obtient la vraie météo en temps réel pour une ville en appelant l'API gratuite Open-Meteo.
        """
        print(f"\n[Toolkit API Log] Appel de 'get_live_weather' pour : {location}")
        try:
            # Étape A : Géocodage (Ville -> Coordonnées)
            geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={location}&count=1&language=fr&format=json"
            geo_response = requests.get(geo_url).json()
            
            if not geo_response.get("results"):
                return f"Désolé, je n'ai pas trouvé la ville : {location}."
                
            result = geo_response["results"][0]
            lat, lon, nom_ville = result["latitude"], result["longitude"], result["name"]
            
            # Étape B : Météo en direct
            weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
            weather_response = requests.get(weather_url).json()
            
            current = weather_response["current_weather"]
            return f"Météo réelle à {nom_ville} : Il fait {current['temperature']}°C avec un vent de {current['windspeed']} km/h."
        except Exception as e:
            return f"Erreur API météo : {str(e)}"