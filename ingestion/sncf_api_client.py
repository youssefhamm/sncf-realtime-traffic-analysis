import requests
import json
from datetime import datetime
import os

# clé API à définir dans ton .env
API_KEY = os.getenv("0e6e1a2c-52e9-46a9-8e94-b148d8b73c6d")
BASE_URL = "https://api.sncf.com/v1/coverage/sncf/stop_areas"


def fetch_sncf_data():
    response = requests.get(BASE_URL, auth=(API_KEY, ""))
    if response.status_code == 200:
        data = response.json()
        print(
            f"[{datetime.now()}] Données reçues : {len(data.get('stop_areas', []))} gares.")
        return data
    else:
        print(f"Erreur {response.status_code}: {response.text}")
        return None
