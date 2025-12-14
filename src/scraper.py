# Archivo: src/scraper.py
import requests

class MatchFetcher:
    def __init__(self, headers):
        """
        Inicializa el fetcher con los headers de seguridad.
        """
        self.headers = headers
        self.base_url = 'https://www.fotmob.com/api/data/matchDetails'

    def get_stats_json(self, match_id):
        """
        Realiza la petición HTTP y devuelve el diccionario (JSON) crudo.
        """
        params = {'matchId': match_id}
        print(f"⏳ Conectando a FotMob (ID: {match_id})...")
        
        try:
            response = requests.get(self.base_url, params=params, headers=self.headers)
            response.raise_for_status() # Lanza error si falla (403, 404, etc)
            print("✅ JSON descargado correctamente.")
            return response.json()
        except requests.exceptions.HTTPError as e:
            print(f"❌ Error HTTP: {e}")
            raise # Re-lanzamos el error para que el main se entere