import os
import time
import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains  # Import ActionChains
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException

# === CONFIG ===
headless = False  # Set to True to run without showing browser

# === File location ===
current_year = datetime.datetime.now().year
week_number = datetime.datetime.now().isocalendar()[1]
output_dir = fr"C:\myRepo\svenskaspelForAlignerr\data\{current_year}\Week{week_number}"
input_file = os.path.join(output_dir, "All_combinations_postTreated.txt")

# === Read combinations from file ===
with open(input_file, 'r') as f:
    combinations = [line.strip().split(',') for line in f if line.strip()]

print(f"📂 Loaded {len(combinations)} combinations.")

# === Setup Selenium WebDriver ===
chrome_options = Options()
if headless:
    chrome_options.add_argument("--headless")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
driver.maximize_window()

# === Open Svenskaspel ===
driver.get("https://spela.svenskaspel.se/stryktipset")

# === Wait for manual login ===
input("🔐 Please login manually using BankID and press ENTER here when you're done...")

# === Helper to map outcome to testid and aria-label ===
def get_button_identifiers(choice):
    outcome_map = {'1': 0, 'X': 1, '2': 2}
    return outcome_map.get(choice.upper())

def select_combination(combo):
    for match_index, outcome in enumerate(combo):
        print(f"Processing match {match_index + 1} with combination '{outcome}'")
        try:
            testid_index = get_button_identifiers(outcome)
            if testid_index is None:
                print(f"⚠️ Invalid outcome '{outcome}' at match {match_index + 1}")
                continue

            data_testid = f"0_{match_index}_{testid_index}"
            xpath = f"//label[@data-testid='{data_testid}']"

            label = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, xpath))
            )

            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", label)
            time.sleep(0.3)
            driver.execute_script("arguments[0].click();", label)

            print(f"✅ Selected '{outcome}' for match {match_index + 1}")

        except Exception as e:
            print(f"❌ Error at match {match_index + 1} with outcome '{outcome}': {e}")
            break

# === Reset selections if needed ===
def reset_selections_if_needed():
    try:
        selected_buttons = driver.find_elements(By.XPATH, "//button[@class='btn-bet btn-bet-stryktipset btn-bet-300 btn-bet-selected']")
        if selected_buttons:
            print("❌ Some selections are still active after pressing 'Nej tack'. Waiting or retrying.")
            reset_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Rensa kupong']"))
            )
            driver.execute_script("arguments[0].click();", reset_button)
            print("✅ All selections have been reset.")
            time.sleep(2)  # Wait for reset action
    except Exception as e:
        print(f"❌ Failed to reset selections: {e}")

# === Double click overlay button using JavaScript and ActionChains ===
def double_click_overlay_button(button_text, primary=True):
    try:
        # Construct XPath based on button text and class
        button_xpath = f"//button[@class='dialog-button dialog-button-{ 'primary' if primary else 'secondary'}' and text()='{button_text}']"
        
        # Wait for the button to be visible and interactive
        button = WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located((By.XPATH, button_xpath))
        )

        # Scroll button into view using JavaScript
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", button)
        
        # Double-click the button using ActionChains
        actions = ActionChains(driver)
        actions.move_to_element(button).double_click().perform()  # Perform double-click
        print(f"✅ Double-clicked overlay button: '{button_text}'")
        
        # Small delay to ensure the next dialog can load properly
        time.sleep(2)

    except Exception as e:
        print(f"❌ Failed to double-click overlay button '{button_text}': {e}")

# === Submit the first combination ===
first_combo = combinations[0]
print(f"➡️ Submitting first combination: {first_combo}")
select_combination(first_combo)

def click_till_betalning_if_present():
    try:
        till_betalning_btn = WebDriverWait(driver, 2).until(
            EC.element_to_be_clickable((By.ID, "payButton"))
        )
        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            till_betalning_btn
        )
        driver.execute_script("arguments[0].click();", till_betalning_btn)
        print("✅ Clicked 'Till betalning' button.")
        time.sleep(2)

    except TimeoutException:
        print("ℹ️ 'Till betalning' button not present (2s timeout), continuing.")

    except Exception as e:
        print(f"⚠️ Found 'Till betalning' but failed to click: {e}")

# === Press 'Betala' in the first dialog (first confirmation) ===
def press_betala_button_in_dialog():
    try:
        betala_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='Betala']"))
        )
        driver.execute_script("arguments[0].click();", betala_button)
        print("✅ Pressed 'Betala' in dialog.")
        time.sleep(2)  # Wait for the next dialog
    except Exception as e:
        print(f"❌ Failed to press 'Betala' in the dialog: {e}")

click_till_betalning_if_present() # after combination try to find "Tll betaling"

press_betala_button_in_dialog()  # First confirmation

# Overlay buttons: Second Betala, Okej, Nej tack
double_click_overlay_button("Betala")  # Second Betala confirmation
double_click_overlay_button("Okej")    # Final confirmation
double_click_overlay_button("Nej tack", primary=False)  # Decline Topptipset

# === Reset selections if needed after pressing 'Nej tack' ===
reset_selections_if_needed()

# === Wait for user confirmation ===
while True:
    user_input = input("❗ Type 'yes' to continue to next combo, or 'no' to quit: ").lower()
    if user_input == 'yes':
        break
    elif user_input == 'no':
        print("❌ Operation cancelled by user.")
        driver.quit()
        exit()
    else:
        print("Please type 'yes' or 'no'.")

# === Submit remaining combinations ===
for i, combo in enumerate(combinations[1:], start=2):
    print(f"\n➡️ Submitting combination #{i}: {combo}")
    select_combination(combo)

    #after combination try to find "Tll betaling"
    click_till_betalning_if_present()
    # Handle dialogs after each combination submission
    press_betala_button_in_dialog()
    
    # Overlay buttons: Second Betala, Okej, Nej tack
    double_click_overlay_button("Betala")  # Second Betala confirmation
    double_click_overlay_button("Okej")    # Final confirmation
    double_click_overlay_button("Nej tack", primary=False)  # Decline Topptipset

    # Reset selections if needed after pressing 'Nej tack'
    reset_selections_if_needed()

print("\n🎉 All combinations processed.")
driver.quit()
