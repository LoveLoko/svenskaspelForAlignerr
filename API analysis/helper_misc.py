import json
import os

def save_match(home_data_WS, home_data_FS, away_data_WS, away_data_FS, output_file):

    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    # Load existing file if exists
    if os.path.exists(output_file):
        with open(output_file, "r", encoding="utf-8") as f:
            all_games = json.load(f)
    else:
        all_games = {}

    # Determine next game number
    game_number = len(all_games) + 1
    game_key = f"Game{game_number}"

    # ✅ Merge WS + FS here
    formatted_home = format_team_data(home_data_WS, home_data_FS)
    formatted_away = format_team_data(away_data_WS, away_data_FS)

    all_games[game_key] = {
        "home": formatted_home,
        "away": formatted_away
    }

    # Save back
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_games, f, indent=4, ensure_ascii=False)

    print(f"[SAVED] {game_key}")

def format_team_data(data: dict, fs_data: dict = None):
    if not data:
        return None

    recent_form = data.get("recent_form", [])
    
    formatted = {
        "team": data.get("team"),
        "league": data.get("league"),
        "profile": {
            "strengths": data.get("profile", {}).get("strengths", {}),
            "weaknesses": data.get("profile", {}).get("weaknesses", {}),
            "playing_style": data.get("profile", {}).get("playing_style", [])
        },
        "recent_form": list(reversed(recent_form))
    }

    # ✅ Merge FootyStats data
    if fs_data:
        formatted["footystats"] = fs_data

    return formatted

def returnValidName (team, country ):
    if country == 'England':
        if team =='QPR':
            return 'Queens Park Rangers'
        elif team =='Sheff U':
            return 'Sheffield United'
        elif team =='West Brom':
            return 'West Bromwich'
        elif team =='Southampt':
            return 'Southampton'
        elif team =='Huddersfi':
            return 'Huddersfield'
        elif team =='Peterboro':
            return 'Peterborough'
        elif team =='Bristol C':
            return 'Bristol City'
        elif team =='Bristol R':
            return 'Bristol Rovers'
        elif team =='Cambridge':
            return 'Cambridge U'
        elif team =='Shrewsbur':
            return 'Shrewsbury'
        elif team =='MK Dons':
            return 'Milton Keynes Dons'
        elif team =='Man City':
            return 'Manchester City'
        elif team =='Man Utd':
            return 'Manchester United'
        elif team == 'Newcastle United':
            return 'Newcastle'
        elif team == 'Sunderland A':
            return 'Sunderland'
        elif team == 'Leeds United':
            return 'Leeds'
        elif team == 'West Ham United':
            return 'West Ham'
        elif team == 'Tottenham Hotspur':
            return 'Tottenham'
        elif team == 'Wolverhampton Wanderers':
            return 'Wolves'
        elif team == 'Coventry City':
            return 'Coventry'
        elif team == 'Ipswich Town':
            return 'Ipswich'
        elif team == 'Hull City A':
            return 'Hull'
        elif team == 'Derby County':
            return 'Derby'
        elif team == 'Norwich City':
            return 'Norwich'
        elif team == 'Birmingham City':
            return 'Birmingham'
        elif team == 'Swansea City A':
            return 'Swansea'
        elif team == 'Preston North End':
            return 'Preston'
        elif team == 'Stoke City':
            return 'Stoke'
        elif team == 'Blackburn Rovers':
            return 'Blackburn'
        elif team == 'Charlton Athletic':
            return 'Charlton'
        elif team == 'Leicester City':
            return 'Leicester'
        elif team == 'Oxford United':
            return 'Oxford'
        elif team == 'Cardiff City':
            return 'Cardiff'
        elif team == 'Bolton Wanderers':
            return 'Bolton'
        elif team == 'Bradford City A':
            return 'Bradford'
        elif team == 'Luton Town':
            return 'Luton'
        elif team == 'Plymouth Argyle':
            return 'Plymouth'
        elif team == 'Huddersfield Town':
            return 'Huddersfield'
        elif team == 'Wycombe Wanderers':
            return 'Wycombe'
        elif team == 'Mansfield Town':
            return 'Mansfield'
        elif team == 'Wigan Athletic':
            return 'Wigan'
        elif team == 'Doncaster Rovers':
            return 'Doncaster'
        elif team == 'Peterborough United':
            return 'Peterborough'
        elif team == 'Burton Albion':
            return 'Burton'
        elif team == 'Exeter City':
            return 'Exeter'
        elif team == 'Rotherham United':
            return 'Rotherham'
        elif team == 'Northampton Town':
            return 'Northampton'
        elif team == 'Cambridge United':
            return 'Cambridge'
        elif team == 'Notts County':
            return 'Notts'
        elif team == 'Grimsby Town':
            return 'Grimsby'
        elif team == 'Swindon Town':
            return 'Swindon'
        elif team == 'Crewe Alexandra':
            return 'Crewe'
        elif team == 'Oldham Athletic A':
            return 'Oldham'
        elif team == 'Colchester United':
            return 'Colchester'
        elif team == 'Fleetwood Town':
            return 'Fleetwood'
        elif team == 'Accrington Stanley':
            return 'Accrington'
        elif team == 'Cheltenham Town':
            return 'Cheltenham'
        elif team == 'Shrewsbury Town':
            return 'Shrewsbury'
        elif team == 'Tranmere Rovers':
            return 'Tranmere'
        elif team == 'Newport County A':
            return 'Newport'
        elif team == 'Crawley Town':
            return 'Crawley'
        elif team == 'Barrow A':
            return 'Barrow'
        else:
            return team
    else:
        return team

def returnValidNameFS (team, country):
    if country == 'England':
        if team =='Wolves':
            return 'Wolverhampton'
        elif team == 'A Bournemouth':
            return 'Bournemouth'
        elif team =='A Wimbledon':
            return 'Wimbledon'
        else:
            return team
    else:
        return team

def returnValidNameTreated (team):
    if team =='Wolves':
        return 'Wolverhampton'
    elif team == 'A Bournemouth':
        return 'Bournemouth'
    elif team =='A Wimbledon':
        return 'Wimbledon'
    elif team == 'Brighton':
        return 'Brighton & Hove Albion'
    elif team == 'AIK':
        return 'AIK Fotboll'
    elif team == 'Västerås':
        return 'Västerås SK Fotboll'
    elif team == 'HJK Helsi':
        return 'Helsingin Jalkapalloklubi'
    elif team == 'SJK':
        return 'Seinäjoen Jalkapallokerho'
    elif team == 'VPS':
        return 'Vaasan Palloseura'
    elif team == 'KuPS':
        return 'Kuopion Palloseura'
    elif team == 'Ilves':
        return 'Tampereen Ilves'
    elif team == 'TPS':
        return 'Turun Palloseura'
    elif team == 'Vestmanna':
        return 'Ã\x8dB Vestmannaeyja'
    elif team == 'Valur':
        return 'Valur Reykjavik'
    elif team == 'Hödd':
        return 'IL HÃ¸dd'
    elif team == 'Strömsgod':
        return 'StrÃ¸msgodset'
    elif team == 'Göteb':
        return 'GÃ¶teborg'
    elif team == 'Malmö':
        return 'MalmÃ¶'
    elif team == 'Tromsö':
        return 'TromsÃ'
    elif team == 'Vålerenga':
        return 'VÃ¥lerenga'
    elif team == 'Brommapoj':
        return 'Brommapojkarna'
    elif team == 'Sirius':
        return 'Sirius Fotboll'
    elif team == 'Lilleströ':
        return 'LillestrÃ¸m SK'
    elif team == 'KFUM Oslo':
        return 'KFUM Fotball'
    elif team == 'Öster':
        return 'Ã\x96sters'
    else:
        return team

def clean_team_name(name):
    words = name.replace("FC", "").split()

    # remove common prefixes
    if words[0] in ["AFC", "FC"]:
        words = words[1:]

    return " ".join(words)

def save_match_team(data_WS, data_FS, output_path):

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Load existing file if exists
    if os.path.exists(output_path):
        with open(output_path, "r", encoding="utf-8") as f:
            all_teams = json.load(f)
    else:
        all_teams = {}

    # ✅ Merge WS + FS
    formatted_team = format_team_data_team(data_WS, data_FS)

    if not formatted_team:
        return

    team_name = data_WS.get ("team")

    # ✅ Save correctly as dict
    all_teams[team_name] = formatted_team

    # Save back
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_teams, f, indent=4, ensure_ascii=False)

    print(f"[SAVED] {team_name}")

def format_team_data_team(data: dict, fs_data: dict = None):
    if not data:
        return None

    recent_form = data.get("recent_form", [])
    
    formatted = {
        "league": data.get("league"),
        "profile": {
            "strengths": data.get("profile", {}).get("strengths", {}),
            "weaknesses": data.get("profile", {}).get("weaknesses", {}),
            "playing_style": data.get("profile", {}).get("playing_style", [])
        },
        "recent_form": list(reversed(recent_form))
    }

    # ✅ Merge FootyStats data
    if fs_data:
        formatted["footystats"] = fs_data

    return formatted


def save_teams(team, data_FS, output_path):

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Load existing file if exists
    if os.path.exists(output_path):
        with open(output_path, "r", encoding="utf-8") as f:
            all_teams = json.load(f)
    else:
        all_teams = {}


    # ✅ Save correctly as dict
    all_teams[team] = data_FS

    # Save back
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_teams, f, indent=4, ensure_ascii=False)

    print(f"[SAVED] {team}")

def process_Iceland_team_name(team_name):
    names = team_name.split()

    processed = []
    for name in names:
        
        if name == "Víkingur":
            name = 'Víkingur'
            pass

        elif name == "Reykjavik":
            name = 'Reykjavík'

        processed.append(name)

    team_name = " ".join(processed)
    return team_name