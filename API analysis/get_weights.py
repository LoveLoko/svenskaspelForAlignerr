import json
import datetime
import copy
import random

# -----------------------
# LOAD DATA
# -----------------------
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

country = 'Finland'
league = 'Veikkausliiga'

# -----------------------
# CONFIG
# -----------------------

# Need to have at least 1 violation otherwise overfit is possible
LEAGUE_CONFIGS = {
        'England': {
            "League Two": {
                "LR_WEIGHTS": 0.01,  # step size for updating global weights (Form/Defense/Attack/Home/Odds)
                "LR_INDIVIDUAL": 0.02, # step size for updating per-team margin (i_margin)
                "EPSILON": 0.092, # tolerance for accepting small errors / convergence threshold
                "ITERATIONS": 100000, # max number of optimization steps
                "MIN_WEIGHT": 0.01,  # lower bound for any weight (prevents zeroing features)
                "REG": 0.00062,  # regularization strength (penalizes large weights/margins)
                "DRAW_THRESHOLD": 0.12, # max score difference to classify a match as draw
                "WIN_EPS": 0.01, # minimum required score advantage to count as a win
                "MARGIN_RANGE": 0.2  # allowed range for per-team margin: [-range, +range]
            },

            "League One": {
                "LR_WEIGHTS": 0.01,
                "LR_INDIVIDUAL": 0.02,
                "EPSILON": 0.092,
                "ITERATIONS": 100000,
                "MIN_WEIGHT": 0.01,
                "REG": 0.00062,
                "DRAW_THRESHOLD": 0.12,
                "WIN_EPS": 0.01,
                "MARGIN_RANGE": 0.2
            },
            "Championship": {
                "LR_WEIGHTS": 0.01,
                "LR_INDIVIDUAL": 0.02,
                "EPSILON": 0.05,
                "ITERATIONS": 100000,
                "MIN_WEIGHT": 0.016,
                "REG": 0.0005,
                "DRAW_THRESHOLD": 0.07,
                "WIN_EPS": 0.05,
                "MARGIN_RANGE": 0.2
            },
            "Premier League": {
                "LR_WEIGHTS": 0.01,
                "LR_INDIVIDUAL": 0.02,
                "EPSILON": 0.03,
                "ITERATIONS": 100000,
                "MIN_WEIGHT": 0.02,
                "REG": 0.0005,
                "DRAW_THRESHOLD": 0.04,
                "WIN_EPS": 0.05,
                "MARGIN_RANGE": 0.2
            }
        },
    
    'Sweden': {
         'Superettan': {
                "LR_WEIGHTS": 0.01,
                "LR_INDIVIDUAL": 0.02,
                "EPSILON": 0.05,
                "ITERATIONS": 100000,
                "MIN_WEIGHT": 0.02,
                "REG": 0.0005,
                "DRAW_THRESHOLD": 0.02,
                "WIN_EPS": 0.05,
                "MARGIN_RANGE": 0.2
            },
        'Allsvenskan': {
                "LR_WEIGHTS": 0.01,  # step size for updating global weights (Form/Defense/Attack/Home/Odds)
                "LR_INDIVIDUAL": 0.02, # step size for updating per-team margin (i_margin)
                "EPSILON": 0.15, # tolerance for accepting small errors / convergence threshold
                "ITERATIONS": 100000, # max number of optimization steps
                "MIN_WEIGHT": 0.05,  # lower bound for any weight (prevents zeroing features)
                "REG": 0.00062,  # regularization strength (penalizes large weights/margins)
                "DRAW_THRESHOLD": 0.02, # max score difference to classify a match as draw
                "WIN_EPS": 0.07, # minimum required score advantage to count as a win
                "MARGIN_RANGE": 0.25  # allowed range for per-team margin: [-range, +range]
            },
        'Ettan North': {
                "LR_WEIGHTS": 0.01,
                "LR_INDIVIDUAL": 0.02,
                "EPSILON": 0.04,
                "ITERATIONS": 100000,
                "MIN_WEIGHT": 0.02,
                "REG": 0.0005,
                "DRAW_THRESHOLD": 0.009,
                "WIN_EPS": 0.045,
                "MARGIN_RANGE": 0.2
            },
        'Ettan South': {
                "LR_WEIGHTS": 0.01,
                "LR_INDIVIDUAL": 0.02,
                "EPSILON": 0.1,
                "ITERATIONS": 100000,
                "MIN_WEIGHT": 0.01,
                "REG": 0.0005,
                "DRAW_THRESHOLD": 0.04,
                "WIN_EPS": 0.07,
                "MARGIN_RANGE": 0.20
            }
    },
    'Finland': {
         'Veikkausliiga': {
                "LR_WEIGHTS": 0.01,
                "LR_INDIVIDUAL": 0.02,
                "EPSILON": 0.01,
                "ITERATIONS": 150000,
                "MIN_WEIGHT": 0.04,
                "REG": 0.0005,
                "DRAW_THRESHOLD": 0.005,
                "WIN_EPS": 0.07,
                "MARGIN_RANGE": 0.2
            }
    },
    'Iceland': {
         'Úrvalsdeild': {
                "LR_WEIGHTS": 0.01,
                "LR_INDIVIDUAL": 0.02,
                "EPSILON": 0.01,
                "ITERATIONS": 100000,
                "MIN_WEIGHT": 0.04,
                "REG": 0.0005,
                "DRAW_THRESHOLD": 0.005,
                "WIN_EPS": 0.07,
                "MARGIN_RANGE": 0.2
            }
    },
    'Norway': {
         '1st Division': {
                "LR_WEIGHTS": 0.01,
                "LR_INDIVIDUAL": 0.02,
                "EPSILON": 0.01,
                "ITERATIONS": 100000,
                "MIN_WEIGHT": 0.04,
                "REG": 0.0005,
                "DRAW_THRESHOLD": 0.005,
                "WIN_EPS": 0.07,
                "MARGIN_RANGE": 0.2
            },
         'Eliteserien': {
                "LR_WEIGHTS": 0.01,
                "LR_INDIVIDUAL": 0.02,
                "EPSILON": 0.004,
                "ITERATIONS": 150000,
                "MIN_WEIGHT": 0.12,
                "REG": 0.0005,
                "DRAW_THRESHOLD": 0.001,
                "WIN_EPS": 0.15,
                "MARGIN_RANGE": 0.2
            }
    },
    'Ireland': {
         'Premier': {
                "LR_WEIGHTS": 0.01,
                "LR_INDIVIDUAL": 0.02,
                "EPSILON": 0.05,
                "ITERATIONS": 100000,
                "MIN_WEIGHT": 0.05,
                "REG": 0.0005,
                "DRAW_THRESHOLD": 0.005,
                "WIN_EPS": 0.08,
                "MARGIN_RANGE": 0.2
            }
    }
}

config = LEAGUE_CONFIGS.get(country, {}).get(league)

if config is None:
    raise ValueError(f"No config found for league: {league}")

LR_WEIGHTS = config["LR_WEIGHTS"]
LR_INDIVIDUAL = config["LR_INDIVIDUAL"]
EPSILON = config["EPSILON"]
ITERATIONS = config["ITERATIONS"]
MIN_WEIGHT = config["MIN_WEIGHT"]
REG = config["REG"]

DRAW_THRESHOLD = config["DRAW_THRESHOLD"]
WIN_EPS = config["WIN_EPS"]
MARGIN_RANGE = config["MARGIN_RANGE"]

json_path = fr"C:\myRepo\svenskaspelForAlignerr\League_Info\{current_year}\Week{week_number}\ChatGPT_prediction_for_{league}_updated.txt"

with open(json_path, "r") as f:
    data = json.load(f)

teams_data = {t["team"]: t for t in data["teams"]}

def compute_total_violations(params):
    total = 0

    for m in matches:
        A, B = m["A"], m["B"]
        gA, gB = m["gameA"], m["gameB"]

        sA = compute_score(A, gA, params)
        sB = compute_score(B, gB, params)
        D = sA - sB

        resultA = gA["result"]
        resultB = gB["result"]

        if resultA == "NotWin" and resultB == "NotWin":
            if abs(D) >= EPSILON:
                total += 1
        elif resultA == "Win":
            if D <= 0:
                total += 1
        elif resultB == "Win":
            if D >= 0:
                total += 1

    return total

def train(params, LR_WEIGHTS, LR_INDIVIDUAL, ITERATIONS):
    best_params = None
    best_violations = float("inf")
    params = copy.deepcopy(params)

    for it in range(ITERATIONS):
        total_violations = 0

        for m in matches:
            A, B = m["A"], m["B"]
            gA, gB = m["gameA"], m["gameB"]

            sA = compute_score(A, gA, params)
            sB = compute_score(B, gB, params)
            D = sA - sB

            resultA = gA["result"]
            resultB = gB["result"]

            fA = get_features(A, gA)
            fB = get_features(B, gB)

            violated = False

            # DRAW
            if resultA == "NotWin" and resultB == "NotWin":
                if abs(D) >= EPSILON:
                    violated = True
                    total_violations += 1
                    direction = 1 if D > 0 else -1

                    for k in fA:
                        params[A][f"w_{k}"] -= LR_WEIGHTS * direction * fA[k]
                        params[B][f"w_{k}"] += LR_WEIGHTS * direction * fB[k]

                    params[A]["individual"] -= LR_INDIVIDUAL * direction
                    params[B]["individual"] += LR_INDIVIDUAL * direction

            # A WINS
            elif resultA == "Win":
                if D <= 0:
                    violated = True
                    total_violations += 1

                    for k in fA:
                        params[A][f"w_{k}"] += LR_WEIGHTS * fA[k]
                        params[B][f"w_{k}"] -= LR_WEIGHTS * fB[k]

                    params[A]["individual"] += LR_INDIVIDUAL
                    params[B]["individual"] -= LR_INDIVIDUAL

            # B WINS
            elif resultB == "Win":
                if D >= 0:
                    violated = True
                    total_violations += 1

                    for k in fA:
                        params[A][f"w_{k}"] -= LR_WEIGHTS * fA[k]
                        params[B][f"w_{k}"] += LR_WEIGHTS * fB[k]

                    params[A]["individual"] -= LR_INDIVIDUAL
                    params[B]["individual"] += LR_INDIVIDUAL

            # CLAMP
            if violated:
                for team_name in [A, B]:
                    p = params[team_name]

                    for k in ["w_form", "w_def", "w_att", "w_odds", "w_home"]:
                        p[k] = max(MIN_WEIGHT, min(1, p[k]))

                    p["individual"] = max(0, min(0.15, p["individual"]))

        # REGULARIZATION
        for team in params:
            for k in ["w_form","w_def","w_att","w_odds","w_home"]:
                params[team][k] -= REG * (params[team][k] - 0.5)

        # TRACK BEST
        current_violations = compute_total_violations(params)
        if current_violations < best_violations:
            best_violations = current_violations
            best_params = copy.deepcopy(params)

        if it % 2000 == 0:
            print(f"Iteration {it}, total_violations: {total_violations}, current_violations:{current_violations}, best: {best_violations}")

        if total_violations == 0:
            print(f"✅ Converged at iteration {it}")
            break

    return best_params, best_violations

# -----------------------
# INIT PARAMETERS (deterministic)
# -----------------------
params = {}

for team in sorted(teams_data):  # sorted = deterministic
    params[team] = {
        "w_form": 0.5,
        "w_def": 0.5,
        "w_att": 0.5,
        "w_odds": 0.5,
        "w_home": 0.5,
        "individual": 0.05
    }

# -----------------------
# FEATURES
# -----------------------
def get_features(team_name, game):
    t = teams_data[team_name]
    return {
        "form": t["Form Score"],
        "def": t["Defense Score"],
        "att": t["Attack Score"],
        "odds": game["odds_to_win"],
        "home": t["Home Advantage"] if game["side"] == "Home" else 0
    }

# -----------------------
# SCORE
# -----------------------
def compute_score(team_name, game, params):
    p = params[team_name]
    f = get_features(team_name, game)

    return (
        f["form"] * p["w_form"]
        + f["def"] * p["w_def"]
        + f["att"] * p["w_att"]
        + f["odds"] * p["w_odds"]
        + f["home"] * p["w_home"]
        + p["individual"]
    )

# -----------------------
# BUILD MATCHES (deterministic)
# -----------------------
matches = []
seen = set()

for team in sorted(teams_data):
    games = list(teams_data[team]["games"].values())[:5]

    for g in games:
        opp = g["opponent_team"]
        if opp not in teams_data:
            continue

        reverse = None
        for og in teams_data[opp]["games"].values():
            if og["opponent_team"] == team:
                reverse = og
                break

        if reverse is None:
            continue

        key = tuple(sorted([
            (team, g["game"]),
            (opp, reverse["game"])
        ]))
        if key in seen:
            continue

        seen.add(key)

        matches.append({
            "A": team,
            "B": opp,
            "gameA": g,
            "gameB": reverse
        })

# sort matches → deterministic order
matches.sort(key=lambda x: (x["A"], x["B"]))

print(f"Total matches: {len(matches)}")

print("\n🚀 STAGE 1 TRAINING\n")

params_stage1, best1 = train(
    params,
    LR_WEIGHTS,
    LR_INDIVIDUAL,
    ITERATIONS
)

print(f"\n🏆 Stage 1 best violations: {best1}")

print("\n🔧 STAGE 2 (REFINEMENT)\n")

params_stage2 = copy.deepcopy(params_stage1)

# reset individual
#for team in params_stage2:
#    params_stage2[team]["individual"] = 0.0

# reduce step size to 10%
# Stage2 doesnot work
#LR_WEIGHTS_2 = LR_WEIGHTS * 0.01
#LR_INDIVIDUAL_2 = LR_INDIVIDUAL * 0.01

#params_final, best2 = train(
#    params_stage2,
#    LR_WEIGHTS_2,
#    LR_INDIVIDUAL_2,
#    ITERATIONS*5
#)
#print(f"\n🏆 Stage 2 best violations: {best2}")

# -----------------------
# OUTPUT
# -----------------------
params = params_stage2
random.shuffle(matches)
print("Violations after shuffle:", compute_total_violations(params))
print("\nFinal parameters:\n")
for team, p in params.items():
    print(team, {k: round(v, 4) for k, v in p.items()})

# -----------------------
# SAVE DATA
# -----------------------

output_data = copy.deepcopy(data)

for team in output_data["teams"]:
    name = team["team"]
    if name in params:
        team["weights"] = {
            k: round(v, 4) for k, v in params[name].items()
        }

output_path = fr"C:\myRepo\svenskaspelForAlignerr\League_Info\{current_year}\Week{week_number}\ChatGPT_prediction_for_{league}_final.txt"

with open(output_path, "w") as f:
    json.dump(output_data, f, indent=4)

print(f"\n💾 Saved final model to:\n{output_path}")