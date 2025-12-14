import pandas as pd
from src.scraper import MatchFetcher
from src.parser import MatchParser

# Configuración visual para la terminal
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
pd.set_option('display.max_rows', None)

def main():
    # 1. CONFIGURACIÓN
    MATCH_ID = '4196578'
    
    HEADERS = {
        'sec-ch-ua-platform': '"Windows"',
        'Referer': 'https://www.fotmob.com/es/matches/barcelona-vs-frankfurt/2ta1eo',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36',
        'x-mas': 'eyJib2R5Ijp7InVybCI6Ii9hcGkvZGF0YS9tYXRjaERldGFpbHM/bWF0Y2hJZD00OTQ3MTQ2IiwiY29kZSI6MTc2NTM5Mzk3NTc4NywiZm9vIjoicHJvZHVjdGlvbjozZWY2ZjBmZDMwZmUyYWRiNmFhMDJiNjg2MjJmYjlkODhhMjRjOTdmIn0sInNpZ25hdHVyZSI6IkVCMkNEMzA3Mjk0MUVBRjNFRUYyNTE4Q0U3OERCNTNBIn0=',
        'sec-ch-ua': '"Brave";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
        'sec-ch-ua-mobile': '?0',
    }

    try:
        # --- PASO 1: FETCH (Traer datos) ---
        fetcher = MatchFetcher(headers=HEADERS) 
        
        # Obtenemos el JSON (este sirve tanto para stats como para info general)
        json_data_stats = fetcher.get_stats_json(MATCH_ID)

        # --- PASO 2: PARSE (Analizar datos) ---
        # Instanciamos el parser VACÍO
        parser = MatchParser()
        
        # Le pasamos el JSON específico a la función específica
        df_players = parser.parse_player_stats(json_data_stats)
        df_match_stats = parser.parse_match_stats(json_data_stats)
        df_match_info = parser.parse_match_info(json_data_stats)
        df_identifiers = parser.parse_identifiers_info(json_data_stats)
        df_lineups = parser.parse_lineup_data(json_data_stats)
        print(df_lineups)
        
    except Exception as e:
        print(f"❌ Ocurrió un error en el flujo principal: {e}")

if __name__ == "__main__":
    main()