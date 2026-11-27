import json
import datetime
from collections import defaultdict



def build_matches_min_5(data, min_games=5):
    all_matches = []
    seen_matches = set()

    # =========================
    # STEP 1: build UNIQUE matches only
    # =========================
    for team_data in data["teams"]:
        team_name = team_data["team"]

        for game in team_data["games"].values():
            opponent = game["opponent_team"]
            game_number = game["game"]

            match_key = tuple(sorted([team_name, opponent]))

            # 🔥 ONLY uniqueness check (NO game_number here)
            if match_key in seen_matches:
                continue

            seen_matches.add(match_key)

            home_team = team_name if game["side"] == "Home" else opponent
            away_team = opponent if game["side"] == "Home" else team_name

            all_matches.append({
                "game_number": game_number,
                "team1": team_name,
                "team2": opponent,
                "home_team": home_team,
                "away_team": away_team
            })

    # Sort for deterministic order
    all_matches.sort(key=lambda x: x["game_number"])

    # =========================
    # STEP 2: enforce min games properly
    # =========================
    selected = []
    team_counts = defaultdict(int)
    round_counters = defaultdict(int)

    def can_add(m):
        t1, t2 = m["team1"], m["team2"]

        # allow only if someone still needs games
        return team_counts[t1] < min_games or team_counts[t2] < min_games

    for m in all_matches:
        if not can_add(m):
            continue

        t1, t2 = m["team1"], m["team2"]

        game_number = m["game_number"]
        match_index = round_counters[game_number]
        round_counters[game_number] += 1

        m = m.copy()
        m["match_id"] = f"{game_number}.{match_index}"

        selected.append(m)

        team_counts[t1] += 1
        team_counts[t2] += 1

    # =========================
    # STEP 3: repair missing teams (strict guarantee)
    # =========================
    for m in all_matches:
        t1, t2 = m["team1"], m["team2"]

        if team_counts[t1] >= min_games and team_counts[t2] >= min_games:
            continue

        if any(x["team1"] == t1 and x["team2"] == t2 for x in selected):
            continue

        game_number = m["game_number"]
        match_index = round_counters[game_number]
        round_counters[game_number] += 1

        m = m.copy()
        m["match_id"] = f"{game_number}.{match_index}"

        selected.append(m)

        team_counts[t1] += 1
        team_counts[t2] += 1

    # Final sort
    selected.sort(key=lambda x: (x["game_number"], float(x["match_id"].split(".")[1])))

    return selected

def verify_team_games(matches):
    team_counts = defaultdict(int)

    for m in matches:
        team_counts[m["team1"]] += 1
        team_counts[m["team2"]] += 1

    for team, count in sorted(team_counts.items()):
        print(f"{team}: {count}")

    print("\nTeams with LESS than 5 games:")
    for team, count in team_counts.items():
        if count < 5:
            print(f"{team}: {count}")

def main():
    current_year = datetime.datetime.now().year
    week_number = datetime.datetime.now().isocalendar()[1]
    links_fs = {
        'England':{
            'Premier League': 'https://footystats.org/england/premier-league',
            'Championship': 'https://footystats.org/england/championship',
            'League One': 'https://footystats.org/england/efl-league-one',
            'League Two': 'https://footystats.org/england/efl-league-two'
            },
        'Norway':{
            'Eliteserien' : 'https://footystats.org/norway/eliteserien'},
        'Sweden':{
            'Superettan' : 'https://footystats.org/sweden/superettan',
            'Allsvenskan' : 'https://footystats.org/sweden/allsvenskan'}
    }

    league = 'Allsvenskan'

    json_path = fr"C:\myRepo\svenskaspelForAlignerr\League_Info\{current_year}\Week{week_number}\ChatGPT_prediction_for_{league}_updated.txt"

    with open(json_path, "r") as f:
        data = json.load(f)

    matches = build_matches_min_5(data)
    verify_team_games(matches)
    print(f"\n Total matches:{len(matches)}")
    
    # Print result table
    #for m in matches:
    #    print(m)

if __name__ == "__main__":
    main()