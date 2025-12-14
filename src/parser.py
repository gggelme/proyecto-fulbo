import pandas as pd

class MatchParser:
    def __init__(self):
        """
        Inicializa el parser. Ya no guardamos datos aquí.
        Ahora funciona como una caja de herramientas reutilizable.
        """
        pass

    def parse_player_stats(self, json_data):
        """
        Recibe un JSON, busca 'playerStats' y genera un DataFrame plano.
        """
        # Extraemos content y stats directamente del argumento json_data
        content = json_data.get('content', {})
        stats = content.get('playerStats', {})
        
        if not stats:
            print("⚠️ No se encontraron estadísticas de jugadores en este JSON.")
            return pd.DataFrame()

        full_dataset = []
        players_ids = list(stats.keys())

        for player_id in players_ids:
            # Diccionario crudo del jugador específico
            current_player = stats[str(player_id)]
            # 1. Extraer datos fijos (Identificación)
            player_dict = {
                # OJO: Sacamos matchId del json_data que recibimos como argumento
                "match_id": json_data.get("general", {}).get("matchId"),
                "player_id": player_id,
                "name": current_player.get("name"),
                "teamName": current_player.get("teamName"),
                "teamId": current_player.get("teamId"),
                "position": current_player.get("usualPosition"),
                "isGk": current_player.get("isGoalkeeper")
            }

            # 2. Iterar sobre las categorías de estadísticas
            categories_list = current_player.get("stats", [])
            
            for category in categories_list:
                stats_dict = category.get("stats", {})
                
                # 3. Iterar sobre cada estadística individual
                for stat_name, stat_info in stats_dict.items():
                    valor_real = stat_info.get("stat", {}).get("value")
                    player_dict[stat_name] = valor_real
            
            full_dataset.append(player_dict)

        return pd.DataFrame(full_dataset)

    # A futuro podrás agregar aquí métodos como:
    def parse_match_stats(self, json_data):
        """
        PARSER 2: Estadísticas generales de los equipos (Posesión, Tiros, etc).
        Implementa la lógica de Periods -> All -> stats.
        """
        content = json_data.get('content', {})
        stats_data = content.get('stats', {})
        
        # Buscamos stats -> Periods -> All -> stats
        stats_all = stats_data.get('Periods', {}).get('All', {}).get('stats', [])
        
        if not stats_all:
            print("⚠️ No se encontraron estadísticas generales del partido.")
            return pd.DataFrame()

        # Obtenemos el ID del partido para que la tabla tenga referencia
        match_id = json_data.get("general", {}).get("matchId")
        
        rows = []

        # Recorremos categorías (Top stats, Attack, etc.)
        for category in stats_all:
            category_name = category.get('title')
            items = category.get('stats', [])

            
            
            # Recorremos cada estadística (Posesión, Córners, etc.)
            for item in items:
                # Saltamos los que son solo títulos
                if item.get('type') == 'title':
                    continue
                
                stat_name = item.get('title')
                values = item.get('stats') # Lista [Local, Visitante]

                print(f"values     {values}")

                # Validamos que tenga los dos valores
                if values and isinstance(values, list) and len(values) == 2:
                    row = {
                        "match_id": match_id,       # CLAVE para tu base de datos
                        "Categoria": category_name,
                        "Estadistica": stat_name,
                        "Local": values[0],
                        "Visitante": values[1]
                    }
                    rows.append(row)

        return pd.DataFrame(rows)
    

    def parse_match_info(self, json_data):
        """
        PARSER 3: Información general del partido (Fecha, Torneo, Ronda).
        Extrae datos de content -> matchFacts -> infoBox.
        """
        content = json_data.get('content', {})
        match_facts = content.get('matchFacts', {})
        info_box = match_facts.get('infoBox', {})
        
        if not info_box:
            print("⚠️ No se encontró información general (infoBox).")
            return pd.DataFrame()

        # Navegación segura a los diccionarios internos
        tournament = info_box.get('Tournament', {})
        match_date = info_box.get('Match Date', {})

        # Construimos la fila única
        row = {
            "match_id": match_facts.get("matchId"),
            "utc_time": match_date.get("utcTime"),
            "league_name": tournament.get("leagueName"),
            "round_name": tournament.get("roundName"),
            "round_number": tournament.get("round")
        }

        return pd.DataFrame([row])
    
    def parse_identifiers_info(self, json_data):
        """
        PARSER 4: Identificadores básicos + Info Torneo.
        Extrae datos de:
        1. header -> teams (IDs, Nombres, Scores)
        2. content -> table (IDs Torneo, País, etc)
        """
        # --- PARTE 1: Equipos y Resultado ---
        header = json_data.get('header', {})
        teams = header.get('teams', [])
        general = json_data.get('general', {})
        
        if not teams or len(teams) < 2:
            return pd.DataFrame()

        home_team = teams[0]
        away_team = teams[1]

        # --- PARTE 2: Info de la Tabla/Torneo ---
        content = json_data.get('content', {})
        table = content.get('table', {}) # Aquí está la info nueva

        row = {
            # Identificadores del Partido
            "match_id": general.get("matchId"),
            
            # Local
            "home_team_id": home_team.get("id"),
            "home_team_name": home_team.get("name"),
            "home_score": home_team.get("score"),
            
            # Visitante
            "away_team_id": away_team.get("id"),
            "away_team_name": away_team.get("name"),
            "away_score": away_team.get("score"),

            # Info del Torneo (Desde 'table')
            "league_id": table.get("leagueId"),
            "tournament_name": table.get("tournamentNameForUrl"),
            "country_code": table.get("countryCode"),
            
            # Explicación parentLeagueId: Es el ID histórico del torneo (ej: Champions League general),
            # mientras que leagueId suele ser específico de la temporada actual.
            "parent_league_id": table.get("parentLeagueId") 
        }

        return pd.DataFrame([row])
    

    def parse_lineup_data(self, json_data):
        """
        PARSER 6: Lineup Completo (Starters + Subs).
        Extrae datos biográficos (Edad, País, Valor Mercado) de la sección lineup.
        """
        content = json_data.get('content', {})
        lineup = content.get('lineup', {})
        
        if not lineup:
            print("⚠️ No se encontró la sección 'lineup'.")
            return pd.DataFrame()

        general = json_data.get("general", {})
        match_id = general.get("matchId")
        
        rows = []

        # Recorremos Local (homeTeam) y Visitante (awayTeam)
        for team_side in ['homeTeam', 'awayTeam']:
            team_data = lineup.get(team_side, {})
            team_id = team_data.get('id')
            
            # Recorremos Titulares (starters) y Suplentes (subs / bench)
            # Agrego 'bench' por seguridad, ya que a veces la API usa ese nombre en lugar de 'subs'
            for category in ['starters', 'subs']:
                players_list = team_data.get(category, [])
                
                # Si la lista está vacía o la clave no existe, seguimos
                if not players_list:
                    continue

                for p in players_list:
                    row = {
                        "match_id": match_id,
                        "team_id": team_id,
                        
                        # Datos solicitados
                        "player_id": p.get("id"),
                        "age": p.get("age"),
                        "name": p.get("name"),
                        "position_id": p.get("positionId"),
                        "country_name": p.get("countryName"),
                        "country_code": p.get("countryCode"),
                        "market_value": p.get("marketValue"),
                    }
                    rows.append(row)

        return pd.DataFrame(rows)
    

    
