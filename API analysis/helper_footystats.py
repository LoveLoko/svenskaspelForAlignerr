from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
import time
import random
import re


def open_team_page_FS(team, url, side, Update_prediction, collect_only):

    print(f"[DEBUG] {team} → Opening {url}")

    options = Options()
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(options=options)
    driver.get(url)

    wait = WebDriverWait(driver, 10)

    # ✅ Handle cookies (if present)
    try:
        cookie_btn = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, '//button[contains(text(), "Accept")]'))
        )
        cookie_btn.click()
    except:
        print("[DEBUG] No cookie popup found")

    # find team
    rows = wait.until(
        EC.presence_of_all_elements_located((By.XPATH, '//td[contains(@class, "team")]'))
    )

    team_found = False

    for row in rows:
        try:
            link = row.find_element(By.TAG_NAME, "a")
            team_name = link.text.strip()

            if team.lower() in team_name.lower():
                driver.execute_script("arguments[0].click();", link)
                team_found = True
                break
        except:
            continue

    if not team_found:
        print(f"[ERROR] Team not found: {team}")
        return None
    
    if Update_prediction == False:

        # 🔥 IMPORTANT: summary is ONLY from page content (no team injected)
        summary = get_team_summary(driver, side)

        driver.quit()

        return summary
    else: 
        wait = WebDriverWait(driver, 10)

        results_tab = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 'a[data-uid="results"]')))

        results_tab.click()

        WebDriverWait(driver, 10).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "div.matchData")) > 0
)

        if collect_only:
            return driver  # or just return None if you prefer

        return get_last_played_results(driver, team, url)

def get_team_summary(driver, side):

    wait = WebDriverWait(driver, 10)

    print(f"[DEBUG] Extracting summary + stats for {side} team...")

    try:
        # -----------------------
        # ✅ SUMMARY
        # -----------------------
        summary_text = None

        try:
            summary_element = wait.until(
                EC.presence_of_element_located(
                    (By.XPATH, '//p[contains(text(), "This season in")]')
                )
            )

            full_text = summary_element.text.strip()

            if "," in full_text:
                summary_text = full_text.split(",", 1)[1].strip()
            else:
                summary_text = full_text

        except Exception as e:
            print("[ERROR] Failed to extract summary:", e)

        # -----------------------
        # ✅ TABLE STATS
        # -----------------------
        table = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, '//table[contains(@class, "comparison-table-table")]')
            )
        )

        rows = table.find_elements(By.XPATH, './/tbody/tr')

        side_index = 2 if side == "home" else 3
        
        # For indevidual teams
        if side == "Overall":
            side_index = 1

        stats = {}

        targets = {
            "xG Scored": "xG For / Match",
            "xG Conceded": "xG Against / Match",
            "Scored": "Scored / Match",
            "Conceded": "Conceded / Match",
            "Possession AVG": "Possession AVG",
            "Shots": "Shots Taken / Match"
        }

        for row in rows:
            cols = row.find_elements(By.TAG_NAME, "td")
            if len(cols) < 4:
                continue

            label = cols[0].text.strip()

            for key, target in targets.items():
                if target.lower() in label.lower():
                    value = cols[side_index].text.strip()
                    stats[key] = value

        print(f"[DEBUG] Summary: {summary_text}")
        print(f"[DEBUG] Stats ({side}): {stats}")

        # -----------------------
        # ✅ HOME ADVANTAGE
        # -----------------------
        home_advantage = None

        try:
            home_adv_element = wait.until(
                EC.presence_of_element_located(
                    (By.XPATH, '//p[contains(text(), "Home Advantage")]//span')
                )
            )
            home_advantage = home_adv_element.text.strip()

        except Exception as e:
            print("[ERROR] Failed to extract Home Advantage:", e)

        # -----------------------
        # ✅ LAST RESULTS (L5)
        # -----------------------
        last_results = []

        try:
            last_results_elements = wait.until(
                EC.presence_of_all_elements_located(
                    (By.XPATH, '//div[contains(@class,"club-data-table-row") and .//div[text()="Overall"]]//div[@class="l5"]//a')
                )
            )

            last_results = [el.text.strip() for el in last_results_elements if el.text.strip()]

        except Exception as e:
            print("[ERROR] Failed to extract Last Results:", e)
        # -----------------------
        # ✅ FINAL STRUCTURE
        # -----------------------
        return {
            "summary": summary_text,
            f"statistics_at_{side}": stats,
            "home_advantage": home_advantage,
            "last_results": last_results
        }

    except Exception as e:
        print("[ERROR] Failed to extract team summary + stats:", e)
        return None

    
def is_valid_team_data(data: dict) -> bool:
    """Check if important fields are present and not empty"""
    if not data:
        return False

    if not data.get("team"):
        return False

    if not data.get("recent_form"):
        return False
    
    if not data.get("league"):
        return False
    
    if not data.get("profile", {}).get("strengths", {}):
        return False
    
    if not  data.get("profile", {}).get("playing_style", []):
        return False

    return True


def fetch_with_retry_FS(team, url, side, Update_prediction, max_retries=3, delay=2):
    """Retry open_team_page_FS if data is missing"""
    for attempt in range(max_retries):
        data = open_team_page_FS(team, url, side, Update_prediction, False)

        print(data)

        if data:
            return data

        print(f"[Retry {attempt+1}] Failed for {team}  retrying...")
        time.sleep(delay)

    print(f"[ERROR] Could not fetch valid data for {team} ")
    return None

def scrape_england_fs(link):
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")

    driver = webdriver.Chrome(service=Service(), options=chrome_options)

    try:
        driver.get(link)

        wait = WebDriverWait(driver, 10)
        elements = wait.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "a.hover-modal-ajax-team")
            )
        )

        teams = []

        for el in elements:
            team_name = el.text.strip()

            if team_name:
                teams.append(team_name)   # ✅ full name instead of split

        return teams

    finally:
        driver.quit()

def get_last_played_results(driver, team, league_url):

    wait = WebDriverWait(driver, 10)

    results = []

    # ============================================
    # STEP 1: COLLECT VALID MATCH INDEXES
    # ============================================

    matches = driver.find_elements(By.CSS_SELECTOR, "div.matchData")

    valid_indexes = []

    for idx, match in enumerate(matches):

        try:
            # ONLY finished matches contain this
            match.find_element(By.CSS_SELECTOR, "span.ft.black")

            valid_indexes.append(idx)

            print(f"[DEBUG] Valid finished match index: {idx}")

            if len(valid_indexes) == 6:
                break

        except:
            continue

    print("[DEBUG] MATCH INDEXES:", valid_indexes)

    # ============================================
    # STEP 2: PROCESS IN BATCHES
    # ============================================

    BATCH_SIZE = 3

    for batch_start in range(0, len(valid_indexes), BATCH_SIZE):

        print(f"[DEBUG] Processing batch {batch_start // BATCH_SIZE + 1}")

        # ============================================
        # RESTART SESSION AFTER FIRST BATCH
        # ============================================

        if batch_start != 0:

            print("[DEBUG] Restarting session")

            driver.quit()

            driver = open_team_page_FS(
                team,
                league_url,
                "Overall",
                True,
                True
            )

            wait = WebDriverWait(driver, 10)

            wait.until(
                lambda d: len(
                    d.find_elements(By.CSS_SELECTOR, "div.matchData")
                ) > 0
            )

            time.sleep(3)

        # ============================================
        # GET CURRENT BATCH
        # ============================================

        batch_indexes = valid_indexes[
            batch_start: batch_start + BATCH_SIZE
        ]

        print("[DEBUG] BATCH INDEXES:", batch_indexes)

        # ============================================
        # OPEN EACH MATCH
        # ============================================

        for index in batch_indexes:

            try:

                print(f"[DEBUG] Opening match index {index}")

                time.sleep(random.uniform(2, 4))

                # IMPORTANT:
                # RE-FETCH ELEMENTS EVERY TIME
                matches = driver.find_elements(
                    By.CSS_SELECTOR,
                    "div.matchData"
                )

                match = matches[index]

                # GET CLICKABLE LINK
                link = match.find_element(
                    By.CSS_SELECTOR,
                    "div.scoreline a"
                )

                href = link.get_attribute("href")

                print("[DEBUG] CLICKING:", href)

                # SCROLL TO ELEMENT
                driver.execute_script(
                    "arguments[0].scrollIntoView({block:'center'});",
                    link
                )

                time.sleep(1)

                # REAL CLICK
                driver.execute_script(
                    "arguments[0].click();",
                    link
                )

                # WAIT FOR PAGE CHANGE
                wait.until(
                    lambda d: d.current_url != league_url
                )

                time.sleep(random.uniform(9, 12))

                print("[DEBUG] CURRENT URL:", driver.current_url)

                # ============================================
                # SCRAPE MATCH DATA
                # ============================================

                opponent, side = get_team_and_side(driver, team)

                print(f"[DEBUG] Home/Away parsed")

                result = get_match_outcome(driver, side)
                odds = get_odds_to_win(driver, team)

                results.append({
                    "game": len(results) + 1,
                    "opponent_team": opponent,
                    "side": side,
                    "result": result,
                    "odds_to_win": odds
                })

                print(f"[DEBUG] SUCCESS game {len(results)}")

                # ============================================
                # GO BACK
                # ============================================

                driver.back()

                wait.until(
                    lambda d: len(
                        d.find_elements(By.CSS_SELECTOR, "div.matchData")
                    ) > 0
                )

                time.sleep(random.uniform(9, 12))

            except Exception as e:

                print(f"[ERROR] Failed on index {index}: {e}")

                try:
                    driver.back()

                    wait.until(
                        lambda d: len(
                            d.find_elements(
                                By.CSS_SELECTOR,
                                "div.matchData"
                            )
                        ) > 0
                    )

                except:
                    pass
                continue
    return results

def get_team_and_side(driver, team_name):

    try:
        teams = WebDriverWait(driver, 15).until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "a[href*='/clubs/']")
            )
        )

    except:
        print("[ERROR] Team elements not found (timeout)")
        return None, None

    if len(teams) < 2:
        print("[ERROR] Team elements not found")
        return None, None

    # ONLY TAKE LAST LINE (= team name)
    home_team = teams[0].text.strip().split("\n")[-1]
    away_team = teams[1].text.strip().split("\n")[-1]

    print(f"[DEBUG] Home: {home_team} | Away: {away_team}")

    if is_same_team(team_name, home_team):
        return away_team, "Home"

    elif is_same_team(team_name, away_team):
        return home_team, "Away"

    else:
        print("[WARNING] Team mismatch!")
        return None, None

def get_match_outcome(driver, side):
    wait = WebDriverWait(driver, 10)

    # locate score element
    score_element = wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "p.ac.fs14e.bold")
        )
    )

    score_text = score_element.text.strip()  # e.g. "0 - 2"

    print(f"[DEBUG] Score: {score_text}, Side: {side}")

    # parse score
    home_goals, away_goals = map(int, score_text.split("-"))

    # determine result
    if side == "Home":
        is_win = home_goals > away_goals
    elif side == "Away":
        is_win = away_goals > home_goals
    else:
        print("⚠️ Unknown side")
        return "NotWin"

    return "Win" if is_win else "NotWin"

def get_odds_to_win(driver, team_name):
    rows = driver.find_elements(By.CSS_SELECTOR, "table.stats-to-odds-table tbody tr")
    team_name = odsTeamName(team_name)
    normalized_team = normalize_team_name(team_name)
    print(f"[DEBUG] Searching odds for: '{normalized_team}'")

    for row in rows:
        try:
            cols = row.find_elements(By.TAG_NAME, "td")

            market = cols[0].text.strip()   # e.g. "AFC Wimbledon Win"
            stats_raw = cols[1].text.strip()

            normalized_market = normalize_team_name(market)

            print(f"[DEBUG] Market row: '{market}' | normalized: '{normalized_market}' | Odds raw: '{stats_raw}'")
            target_team = simplify_team_name(team_name)
            market_team = simplify_team_name(market)

            # 🔥 FIX HERE (works for BOTH cases)
            if ("win" in normalized_market  and (target_team.startswith(market_team)
                or market_team.startswith(target_team))):
                    odds_percent = stats_raw.replace(" ", "")
                    print(f"[DEBUG] FOUND odds: {odds_percent}")
                    return odds_percent

        except Exception as e:
            print(f"[DEBUG] Error: {e}")
            continue

    print("⚠️ Odds not found")
    return None

def is_same_team(a, b):
    a = a.lower()
    b = b.lower()
    return a in b or b in a

def resolve_team_name(scraped_name, valid_teams):
    scraped = scraped_name.lower()
    #print (scraped_name)
    #print (valid_teams)
    for team in valid_teams:
        team_lower = team.lower()

        if team_lower in scraped or scraped in team_lower:
            return team

    print(f"[WARNING] Could not resolve team: {scraped_name}")
    return scraped_name


def normalize_team_name(name):
    print(f"DEBUG name normalize: {name}")
    if name == 'Hamarkameratene Fotball':
        name = 'HamKam'

    name = name.lower()

    # remove common football suffixes
    remove_words = [
        "fc",
        "fk",
        "cf",
        "afc",
        "sc",
        "sk",
        "bk",
        "ik",
        "Fotball",
        'ff',
        'if',
        'ifk',
        'BoIS',
        'is',
        'ac',
        'umf',
        'il',
        'ik'
    ]

    for word in remove_words:
        name = re.sub(rf"\b{word}\b", "", name)

    # remove punctuation
    name = re.sub(r"[^a-z0-9\s]", "", name)

    # collapse spaces
    name = " ".join(name.split())

    # remove trailing s
    if name.endswith("s"):
        name = name[:-1]

    return name.strip()

def simplify_team_name(name):

    name = normalize_team_name(name)

    remove_words = {
        "fc", "ff", "fk", "if",
        "ifk", "sk", "win"
    }

    parts = [
        p for p in name.split()
        if p not in remove_words
    ]

    return " ".join(parts).strip()

def odsTeamName (team):
        if team =='Seinäjoen Jalkapallokerho':
            return 'SJK'
        elif team == 'Tampereen Ilves':
            return 'Ilves'
        elif team =='Vaasan Palloseura':
            return 'VPS'
        elif team == 'Turun Palloseura':
            return 'TPS'
        elif team =='Helsingin Jalkapalloklubi':
            return 'HJK'
        elif team =='Kuopion Palloseura':
            return 'KuPS'
        elif team == 'ÍB Vestmannaeyja':
            return 'ÍBV'
        else:
            return team
