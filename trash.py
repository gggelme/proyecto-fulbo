import requests
import pandas as pd

MATCH_ID = '4947146'
    
HEADERS = {
    'sec-ch-ua-platform': '"Windows"',
    'Referer': 'https://www.fotmob.com/es/matches/barcelona-vs-frankfurt/2ta1eo',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36',
    'x-mas': 'eyJib2R5Ijp7InVybCI6Ii9hcGkvZGF0YS9tYXRjaERldGFpbHM/bWF0Y2hJZD00OTQ3MTQ2IiwiY29kZSI6MTc2NTM5Mzk3NTc4NywiZm9vIjoicHJvZHVjdGlvbjozZWY2ZjBmZDMwZmUyYWRiNmFhMDJiNjg2MjJmYjlkODhhMjRjOTdmIn0sInNpZ25hdHVyZSI6IkVCMkNEMzA3Mjk0MUVBRjNFRUYyNTE4Q0U3OERCNTNBIn0=',
    'sec-ch-ua': '"Brave";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
    'sec-ch-ua-mobile': '?0',    
    }

response = requests.get(
        'https://www.fotmob.com/api/data/matchDetails', 
        params={'matchId': MATCH_ID}, 
        headers=HEADERS
    )

json = response.json()

print(json["content"]["lineup"]["homeTeam"]["starters"])

#'starters', 'subs'

