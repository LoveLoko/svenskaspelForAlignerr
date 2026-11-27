from helper_whoscoared import fetch_with_retry
from helper_misc import returnValidName, returnValidNameFS, clean_team_name, save_match_team, process_Iceland_team_name
from helper_footystats import fetch_with_retry_FS, scrape_england_fs, resolve_team_name
import datetime
import json
import copy
import os


def main():
    current_year = datetime.datetime.now().year
    week_number = datetime.datetime.now().isocalendar()[1]
    
    #input country
    country = 'Finland'
    league = 'Veikkausliiga'

    json_path = fr"C:\myRepo\svenskaspelForAlignerr\League_Info\{current_year}\Week{week_number}\ChatGPT_prediction_for_{league}.txt"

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

    # load original
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # deep copy
    updated_data = copy.deepcopy(data)

    valid_teams = [t["team"] for t in data["teams"]]
    print (valid_teams)

    for team_data in updated_data["teams"]:
        team_name = team_data["team"]
        
        if country == 'Iceland':
            team_name = process_Iceland_team_name(team_name)
        
        print("\nProcessing team:")
        print(f"{team_name}")
    
        last_results_and_odds = fetch_with_retry_FS(team_name, links_fs[country][league], "Overall", True)
        print (last_results_and_odds)

        for game in last_results_and_odds:
            game["odds_to_win"] = 1 / float(game["odds_to_win"])
            if game["opponent_team"]:
                game["opponent_team"] = resolve_team_name(game["opponent_team"], valid_teams)

        # attach results
        team_data["games"] = {
            "game1": last_results_and_odds[0],
            "game2": last_results_and_odds[1],
            "game3": last_results_and_odds[2],
            "game4": last_results_and_odds[3],
            "game5": last_results_and_odds[4],
            "game6": last_results_and_odds[5],
            #"game7": last_results_and_odds[6],
            #"game8": last_results_and_odds[7]
        }
    # build new file path
    base, ext = os.path.splitext(json_path)
    updated_path = f"{base}_updated{ext}"

    # save
    with open(updated_path, "w", encoding="utf-8") as f:
        json.dump(updated_data, f, indent=2)
    
    print(f"\n✅ Updated file saved to: {updated_path}")

if __name__ == "__main__":
    main()