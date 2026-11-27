import requests
import os
import json
import time
import logging

# Logging setup
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# API Base URL
BASE_URL = "https://api.spela.svenskaspel.se"

# Save Path
SAVE_PATH = r'C:\myRepo\svenskaspelForAlignerr\scripts\json'
os.makedirs(SAVE_PATH, exist_ok=True)

def generate_api_url(draw_number):
    """Generate the API URL for a given draw number."""
    timestamp = int(time.time() * 1000)  # Current time in milliseconds
    url = (
        f"{BASE_URL}/multifetch?"
        f"urls=/draw/1/stryktipset/draws/{draw_number}%7C"
        f"%2Fdraw%2F1%2Fjackpot%2Fdraws%3Fproduct%3Dstryktipset%26drawNumber%3D{draw_number}"
        f"&_={timestamp}"
    )
    return url

def fetch_and_save_data(url, draw_number):
    """Fetch data from the API and save it as a JSON file."""
    logging.info(f"🔗 Fetching data from: {url}")
    file_path = os.path.join(SAVE_PATH, f'multifetch_draw_{draw_number}.json')
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        with open(file_path, 'w', encoding='utf-8') as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
        
        logging.info(f"✅ Data saved to {file_path}")
    except requests.exceptions.RequestException as e:
        logging.error(f"❌ Error fetching draw {draw_number}: {e}")
    
    return file_path

def generate_draw_json(draw_number):
    """Fetch and generate a JSON file for a given draw number."""
    url = generate_api_url(draw_number)
    return fetch_and_save_data(url, draw_number)

##### Debug #####
draw_number = 4550

url = generate_api_url(draw_number)
print(url)

response = requests.get(url)

print(response.status_code)
print(response.text[:500])
