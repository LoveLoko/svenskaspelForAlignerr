# scraper.py

from utilita.Generate_json import generate_draw_json
from utilita.Get_fetching_number import calculate_week_number
import datetime
import logging
import json

def fetch_draw_json():
    current_date = datetime.datetime.now()
    draw_number = calculate_week_number(current_date)
    return generate_draw_json(draw_number)

def parse_matches_from_json(json_path):
    try:
        with open(json_path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        logging.error(f"Error reading JSON file: {e}")
        return None

    matches = []
    responses = data.get("responses", [])
    if not isinstance(responses, list):
        logging.error("Unexpected JSON structure: 'responses' is missing or not a list")
        return None, None
    for response in responses:
        draw_events = response.get("draw", {}).get("drawEvents", [])
        for event in draw_events:
            desc = event.get("eventDescription", "")
            match_start = event.get("match", {}).get("matchStart", "")
            league = event.get("match", {}).get("league", {}).get("name", "")
            if " - " in desc:
                home, away = map(str.strip, desc.split(" - "))
                matches.append({
                    "home": home,
                    "away": away,
                    "date": match_start,
                    "league": league
                })
    return matches

def get_matches():
    json_path = fetch_draw_json()
    matches = parse_matches_from_json(json_path)
    return matches

if __name__ == "__main__":
    json_path = fetch_draw_json()
    match_list = parse_matches_from_json(json_path)

    for match in match_list:
        print(f"League type: {match['league']}, {match['home']} vs {match['away']} match start: {match['date']}")
