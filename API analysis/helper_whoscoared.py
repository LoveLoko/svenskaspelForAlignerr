from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
def get_recent_results(driver, league, side, limit=5):

    wait = WebDriverWait(driver, 10)

    try:
        # ✅ 1. Click Fixtures tab
        fixtures_tab = wait.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//a[contains(text(),'Fixtures')]"
            ))
        )
        print("Clicking Fixtures tab")
        fixtures_tab.click()

        # ✅ 2. Wait for dropdown
        dropdown = wait.until(
            EC.presence_of_element_located((By.ID, "team-fixture-tournaments"))
        )

        print("Fixtures page loaded")

        # ✅ 3. Select league
        select = Select(dropdown)

        found = False
        for option in select.options:
            if league.lower() in option.text.lower():
                select.select_by_visible_text(option.text)
                print(f"Selected league: {option.text}")
                found = True
                break

        if not found:
            print(f"League '{league}' not found")

        # ✅ 4. Select Home / Away
        view_buttons = driver.find_elements(
            By.XPATH,
            "//dl[@id='team-fixture-fields']//a"
        )

        for btn in view_buttons:
            text = btn.text.strip().lower()
            if text == side.lower():
                btn.click()
                print(f"Selected view: {side}")
                break

        # ✅ 5. Wait for results to load
        wait.until(
            EC.presence_of_all_elements_located((
                By.XPATH,
                "//a[contains(@class,'box')]"
            ))
        )

        # ✅ 6. Extract results in page order (oldest → newest)
        elements = driver.find_elements(
            By.XPATH,
            "//a[contains(@class,'box')]"
        )

        results = []

        for el in elements:
            try:
                cls = el.get_attribute("class")

                if " w" in cls:
                    results.append("W")
                elif " l" in cls:
                    results.append("L")
                elif " d" in cls:
                    results.append("D")

            except:
                continue

        # ✅ 7. Take last N matches (already newest at the end)
        results = results[-limit:]

        print("Last results:", results)

        return results

    except Exception as e:
        print("Error in get_recent_results:", e)
        return []
    
def get_summary(driver):

    def extract_strength_block(title):
        """Extract Strengths or Weaknesses"""

        data = {}

        try:
            blocks = driver.find_elements(
                By.XPATH,
                f"//h3[contains(.,'{title}')]/following-sibling::div[contains(@class,'grid')][1]//div[contains(@class,'character')]"
            )

            for block in blocks:
                try:
                    name = block.find_element(
                        By.XPATH,
                        ".//div[contains(@class,'iconize')]"
                    ).text.strip()

                    level = block.find_element(
                        By.XPATH,
                        ".//span[contains(@class,'level')]"
                    ).text.strip()

                    data[name] = level

                except:
                    continue

        except:
            pass

        return data


    def extract_playing_style():
        styles = []

        try:
            items = driver.find_elements(
                By.XPATH,
                "//h3[contains(text(),'Style of Play')]/following-sibling::ul[1]/li"
            )

            for item in items:
                text = item.text.strip()
                if text:
                    styles.append(text)

        except:
            pass

        return styles


    try:
        return {
            "strengths": extract_strength_block("Strengths"),
            "weaknesses": extract_strength_block("Weaknesses"),
            "playing_style": extract_playing_style()
        }

    except Exception as e:
        print("Error in get_summary:", e)
        return {}

def handle_popups(driver):
    time.sleep(5)

    # 1. Accept cookies
    try:
        accept_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Accept')]")
        accept_btn.click()
        print("Clicked: Accept cookies")
        time.sleep(2)
    except:
        print("No cookie popup")

    # 2. Close notification popup (X button)
    try:
        close_btn = driver.find_element(By.CLASS_NAME, "webpush-swal2-close")
        close_btn.click()
        print("Closed notification popup")
        time.sleep(1)
    except:
        print("No notification popup")

def open_team_page(team_name, league, side):

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

    try:
        print(f"\nOpening {team_name} | League: {league} | Type: {side}")
        search_url = f"https://www.whoscored.com/Search/?t={team_name}"
        driver.get(search_url)

        handle_popups(driver)

        wait = WebDriverWait(driver, 10)

        # 🎯 find first team result
        first_team_link = wait.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//h2[contains(text(),'Teams')]/following-sibling::table[1]//tr[2]/td[1]/a"
            ))
        )

        print("Clicking:", first_team_link.text)

        # ✅ CLICK instead of returning URL
        first_team_link.click()

        # ⏳ wait for team page to load
        wait.until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        print("Team page opened:", driver.current_url)
        # ✅ collect team profile
        summary = get_summary(driver)

        # 👉 Get recent resutls. Now fetch from FS
        #results= get_recent_results(driver, league, side)

        # ✅ return structured data (important!)
        return {
            "team": team_name,
            "league": league,
            "profile": summary
            #"recent_form": results
        }

    except Exception as e:
        print("Error:", e)
        driver.quit()
        return None
    
def is_valid_team_data(data: dict) -> bool:
    """Check if important fields are present and not empty"""
    if not data:
        return False

    if not data.get("team"):
        return False
    
    if not data.get("league"):
        return False
    
    if not  data.get("profile", {}).get("playing_style", []):
        return False

    return True


def fetch_with_retry(team, league, side, max_retries=3, delay=2):
    """Retry open_team_page if data is incomplete"""
    for attempt in range(max_retries):
        data = open_team_page(team, league, side)

        if is_valid_team_data(data):
            return data

        print(f"[Retry {attempt+1}] Failed for {team}  retrying...")
        time.sleep(delay)

    print(f"[ERROR] Could not fetch valid data for {team} ")
    return None
