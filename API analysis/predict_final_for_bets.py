from scraper import get_matches
import datetime
from utilita.Get_fetching_number import calculate_week_number
from helper_misc import returnValidNameTreated
import json
import difflib
from pathlib import Path

ETTAN_TEAM_TO_LEAGUE = {
    "IF Karlst": "Ettan North",
    "Gefle": "Ettan North",
    "Järfälla": "Ettan North",
    "Arlanda": "Ettan North",
    "Stocksund": "Ettan North",
    "Sollentun": "Ettan North",

    "Trollhätt": "Ettan South",
    "Kristians": "Ettan South",
    "Åtvidaber": "Ettan South",
    "Eskilsmin": "Ettan South"
}

def normalize_league(match):
    league = match["league"]

    if league != "Ettan, Sverige":
        return league

    for team in (match["home"], match["away"]):
        if team in ETTAN_TEAM_TO_LEAGUE:
            return ETTAN_TEAM_TO_LEAGUE[team]

    print(
        f"WARNING: Unknown Ettan teams: "
        f"{match['home']} vs {match['away']}"
    )
    return None

# Clean unicode escape sequences recursively
def clean_unicode(obj):
    if isinstance(obj, str):
        return obj.encode("utf-8").decode("unicode_escape")
    elif isinstance(obj, dict):
        return {clean_unicode(k): clean_unicode(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_unicode(item) for item in obj]
    return obj

def resolve_team_name(raw_name, valid_names, threshold=0.6):
    match = difflib.get_close_matches(raw_name, valid_names, n=1, cutoff=threshold)

    if match:
        return match[0]
    else:
        return None

def calculate_score(team_data, is_home, odds):
    w = team_data["weights"]

    score = (
        team_data["Form Score"] * w["w_form"] +
        team_data["Defense Score"] * w["w_def"] +
        team_data["Attack Score"] * w["w_att"] +
        (team_data["Home Advantage"] * w["w_home"] if is_home else 0) +
        odds * w["w_odds"] +
        w["individual"]
    )
    return score

def main():
    current_year = datetime.datetime.now().year
    week_number = datetime.datetime.now().isocalendar()[1]
    current_date = datetime.datetime.now()
    draw_number = calculate_week_number (current_date)

    links_fs = {
        'England':{
            'Premier League': 'https://footystats.org/england/premier-league',
            'Championship': 'https://footystats.org/england/championship',
            'League One': 'https://footystats.org/england/efl-league-one',
            'League Two': 'https://footystats.org/england/efl-league-two'
            },
        'Norway':{
            'Eliteserien' : 'https://footystats.org/norway/eliteserien',
            '1st Division' : 'https://footystats.org/norway/first-division'},
        'Sweden':{
            'Superettan' : 'https://footystats.org/sweden/superettan',
            'Allsvenskan' : 'https://footystats.org/sweden/allsvenskan',
            'Ettan North' : 'https://footystats.org/sweden/ettan-north',
            'Ettan South' : 'https://footystats.org/sweden/ettan-south'},
        'Finland':{
            'Veikkausliiga' : 'https://footystats.org/finland/veikkausliiga'},
        'Iceland':{
            'Úrvalsdeild' : 'https://footystats.org/iceland/urvalsdeild'},
        'Ireland':{
            'Premier Division' : 'https://footystats.org/republic-of-ireland/premier-division'},
    }

    #get current games
    isManual = False
    if not isManual:
        matches = get_matches()
        print (matches)
        # get odds
        odds_file = fr"C:\myRepo\svenskaspelForAlignerr\data\{current_year}\Week{week_number}\{draw_number}.txt"
    else: 
        matches = [{'home': 'IFK Göteb', 'away': 'Brommapoj', 'date': '2026-07-17T19:00:00+02:00', 'league': 'Allsvenskan'}, {'home': 'Mjällby', 'away': 'Västerås', 'date': '2026-07-17T19:00:00+02:00', 'league': 'Allsvenskan'}, {'home': 'AIK', 'away': 'GAIS', 'date': '2026-07-18T15:00:00+02:00', 'league': 'Allsvenskan'}, {'home': 'Hammarby', 'away': 'Degerfors', 'date': '2026-07-19T16:30:00+02:00', 'league': 'Allsvenskan'}, {'home': 'Halmstad', 'away': 'Häcken', 'date': '2026-07-19T16:30:00+02:00', 'league': 'Allsvenskan'}, {'home': 'Elfsborg', 'away': 'Sirius', 'date': '2026-07-19T16:30:00+02:00', 'league': 'Allsvenskan'}, {'home': 'Kalmar', 'away': 'Malmö', 'date': '2026-07-20T19:00:00+02:00', 'league': 'Allsvenskan'}, {'home': 'Örgryte', 'away': 'Djurgårde', 'date': '2026-07-20T19:00:00+02:00', 'league': 'Allsvenskan'}]
        odds_file = fr"C:\myRepo\topptipset\data\2026-07-17\4216.txt"
        

    with open(odds_file, "r") as f:
        odds_lines = [line.strip().split("\t") for line in f]
    # convert to float
    odds_data = [(float(o[0]), float(o[2])) for o in odds_lines]

    supported_leagues = {
    league
    for country in links_fs.values()
    for league in country.keys()}

    print(f"Supported leagues: {supported_leagues}")


    results_with_diff = []
    results_for_main = []

    for i, match in enumerate(matches):

        league = normalize_league(match)
        
        if league is None:
            continue

        # Skip unsupported leagues
        if league not in supported_leagues:
            print(f"Skipping unsupported league: {league}")
            continue

        json_file = fr"C:\myRepo\svenskaspelForAlignerr\League_Info\{current_year}\Week{week_number}\ChatGPT_prediction_for_{league}_final.txt"

        with open(json_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        data = clean_unicode(data)

        team_lookup = {team["team"]: team for team in data["teams"]}

        home_team = returnValidNameTreated(match["home"])
        away_team = returnValidNameTreated(match["away"])

        valid_names = list(team_lookup.keys())
        
        resolved_home = resolve_team_name(home_team, valid_names)
        resolved_away = resolve_team_name(away_team, valid_names)
        
        if not resolved_home or not resolved_away:
            print(valid_names)
            print(f"Unresolved team: {home_team} vs {away_team}")
            continue

        home_data = team_lookup[resolved_home]
        away_data = team_lookup[resolved_away]

        home_odds, away_odds = odds_data[i]

        home_score = calculate_score(home_data, True, home_odds)
        away_score = calculate_score(away_data, False, away_odds)

        if home_score > away_score:
            outcome = 2
        else:
            outcome = 0

        diff = abs(home_score - away_score)

        results_with_diff.append({
            "game_index": i,
            "outcome": outcome,
            "diff": diff
        })

        results_for_main.append((i, outcome))

    results_sorted = sorted(
        results_with_diff,
        key=lambda x: x["diff"],
        reverse=True)

    final_result = [
        {"game_index": r["game_index"], "outcome": r["outcome"]}
        for r in results_sorted]

    print(final_result)
    result = set(results_for_main)
    print (f"Results for model {result}")


if __name__ == "__main__":
    main()