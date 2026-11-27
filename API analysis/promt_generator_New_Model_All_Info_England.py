import json
import openai
import datetime
import os
from utilita.Get_fetching_number import calculate_week_number
from pathlib import Path

### flattening data for AI readability
def simplify_team(team_name, team, country):
    if country == 'England':
        return {
            "team": team_name,
            "strengths": team.get("profile", {}).get("strengths", {}),
            "weaknesses": team.get("profile", {}).get("weaknesses", {}),
            "playing_style": team.get("profile", {}).get("playing_style", []),
            "footystats": team.get("footystats", {})}
    else:
        return {
        "team": team_name,
        "summary": team.get("summary", {}),
        "statistics_at_Overall": team.get("statistics_at_Overall", {}),
        "home_advantage": team.get("home_advantage", {}),
        "last_results": team.get("last_results", {})}

#Dynamic folder
current_date = datetime.datetime.now()
draw_number = calculate_week_number (current_date)
current_year = datetime.datetime.now().year
week_number = datetime.datetime.now().isocalendar()[1]
# -- Configuration --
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
LEAGUE_FILE = fr"C:\myRepo\svenskaspelForAlignerr\League_Info\{current_year}\Week{week_number}\Snap_{league}.json"

API_KEY = Path(r"C:\myRepo\keys\open_api_key.txt").read_text().strip()

# Initialize OpenAI client
client = openai.OpenAI(api_key=API_KEY)

# Load match data
with open(LEAGUE_FILE, "r", encoding="utf-8") as f:
    teams = json.load(f)

teams_list = []

for team_name, team_data in teams.items():

    if not team_data:
        print(f"[ERROR] Missing data for {team_name}")
        continue

    team_data = simplify_team(team_name, team_data, country)

    teams_list.append({
        "team": team_name,
        "data": team_data
    })
teams_list = sorted(teams_list, key=lambda x: x["team"])

prompt = f"""
You are an expert football data analyst.

Your task:
Evaluate each team and assign the following scores (0-1):

- Form Score
- Defense Score
- Attack Score
- Home Advantage

These scores must be consistent and comparable across all teams.
Before assigning scores, internally compare all teams to establish a consistent baseline.

---

====================
SCORING GUIDELINES
====================

1. FORM SCORE (0-1)

- Convert recent_form (W/D/L) into performance trend
- Consider consistency and momentum
- Adjust for overall team strength (from summary and stats)

---

2. DEFENSE SCORE (0-1)

Evaluate using:
- xG conceded vs goals conceded
- Defensive strengths and weaknesses
- Ability to prevent chances

Interpretation:
- High score = limits chances and performs efficiently
- Low score = allows many chances or underperforms defensively

---

3. ATTACK SCORE (0-1)

Evaluate using:
- xG scored vs goals scored
- Attacking strengths
- Playing style (chance creation, shot volume)

Interpretation:
- High score = consistent and efficient chance creation + finishing
- Low score = weak or inefficient attack

---

4. HOME ADVANTAGE (0-1)

Evaluate using:
- home vs away performance (from summary)
- home_advantage value
- consistency at home

---

====================
IMPORTANT RULES
====================

- Use ALL available structured data:
  strengths, weaknesses, playing_style, recent_form, footystats

- Use "summary" only for context (not as primary data)

- Scores must be:
  - relative to league-level performance
  - internally consistent across teams

- Avoid extreme values unless clearly justified by data

---

====================
OUTPUT
====================

Return ONLY valid JSON.

Format:
{{
  "teams": [
    {{
      "team": "string",
      "Form Score": float,
      "Defense Score": float,
      "Attack Score": float,
      "Home Advantage": float
    }}
  ]
}}

Rules:
- Scores must be between 0 and 1
- Round to 2 decimal places
- No explanations
- No extra text

---

DATA:
{json.dumps(teams_list, separators=(',', ':'))}
"""
print (prompt)



#with open(r"C:\Users\artem\Desktop\svenskaspelForAlignerr\API analysis\test\test_output.txt", "w") as file:
#    file.write(prompt)
#Call OpenAI API
response = client.chat.completions.create(
    model="gpt-4.1",
    temperature=0,
    top_p=1,                # ✅ remove sampling variance
    frequency_penalty=0,    # ✅ no variation
    presence_penalty=0,     # ✅ no variation
    messages=[
        {"role": "system", "content": "You are an expert football data analyst. Always return valid JSON."},
        {"role": "user", "content": prompt}
    ],
    max_tokens=3000
)

# Extract GPT response text
response_text = response.choices[0].message.content

# Create dynamic path
output_dir = fr"C:\myRepo\svenskaspelForAlignerr\League_Info\{current_year}\Week{week_number}"
os.makedirs(output_dir, exist_ok=True)

# Set file path and write response
output_file = os.path.join(output_dir, f"ChatGPT_prediction_for_{league}.txt")
with open(output_file, "w", encoding="utf-8") as f:
    f.write(response_text)

print(f"✅ Full GPT response saved to:\n{output_file}")
