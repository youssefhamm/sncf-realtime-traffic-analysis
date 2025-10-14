import requests
import json
from datetime import datetime
import os

# 🔑 Ta clé API SNCF
API_KEY = "8639e66a-4940-463a-9d6e-be2ee601844d"

# 🔗 URL de l'API (exemple : liste des gares)
url = "https://api.sncf.com/v1/coverage/sncf/stop_areas"

# 📁 Chemin du dossier où stocker les fichiers
output_dir = "data_files"

# Vérifier si le dossier existe, sinon le créer
os.makedirs(output_dir, exist_ok=True)

# 📩 Requête API
response = requests.get(url, auth=(API_KEY, ""))

if response.status_code == 200:
    data = response.json()

    # 🕒 Générer un nom de fichier unique avec timestamp
    filename = f"sncf_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    filepath = os.path.join(output_dir, filename)

    # 💾 Sauvegarder dans le dossier
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print(f"Données sauvegardées dans {filepath}")
else:
    print("Erreur:", response.status_code)
