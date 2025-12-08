import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from webdriver_manager.microsoft import EdgeChromiumDriverManager

# CONFIGURATION
# We are scraping the last 2 full seasons to get a solid "Form Guide"
SEASON_URLS = [
    # 2024/2025 (Current)
    "https://int.soccerway.com/national/nigeria/premier-league/20242025/regular-season/r82054/matches/",
    # 2023/2024 (Last Season)
    "https://int.soccerway.com/national/nigeria/premier-league/20232024/regular-season/r76985/matches/"
]

def scrape_all_seasons():
    print("🌍 Launching Edge Automation (Hotspot Mode)...")
    
    options = Options()
    # options.add_argument("--headless") # Keep visible so you can see progress
    
    # This will download the driver using your Hotspot
    try:
        service = Service(EdgeChromiumDriverManager().install())
        driver = webdriver.Edge(service=service, options=options)
    except Exception as e:
        print(f"❌ Connection Error: {e}")
        print("   👉 Make sure you are connected to your Hotspot!")
        return

    all_matches = []

    try:
        for url in SEASON_URLS:
            print(f"\n🔄 Navigating to Season URL: {url}...")
            driver.get(url)
            time.sleep(10) # Give it time to load on mobile data
            
            # Cookie Popup Handler
            try:
                buttons = driver.find_elements(By.TAG_NAME, "button")
                for btn in buttons:
                    if "agree" in btn.text.lower() or "accept" in btn.text.lower():
                        btn.click(); time.sleep(2); break
            except: pass

            # Find Match Rows
            rows = driver.find_elements(By.CSS_SELECTOR, "tr.match")
            print(f"   Found {len(rows)} matches. Extracting...")
            
            current_date = "Unknown"
            count = 0
            
            for row in rows:
                try:
                    # 1. Date (Soccerway puts date in previous headers or current row)
                    try:
                        date_cell = row.find_element(By.CSS_SELECTOR, "td.date")
                        if date_cell.text.strip():
                            current_date = date_cell.text.strip()
                    except: pass

                    # 2. Score/Status
                    score_cell = row.find_element(By.CSS_SELECTOR, "td.score-time")
                    score_text = score_cell.text.strip()
                    if " - " not in score_text: continue # Skip upcoming games

                    # 3. Teams
                    home = row.find_element(By.CSS_SELECTOR, "td.team-a").text.strip()
                    away = row.find_element(By.CSS_SELECTOR, "td.team-b").text.strip()

                    # 4. Outcome
                    h_goals, a_goals = map(int, score_text.split(" - "))
                    if h_goals > a_goals: outcome = "Home Win"
                    elif a_goals > h_goals: outcome = "Away Win"
                    else: outcome = "Draw"

                    all_matches.append({
                        'Date': current_date,
                        'Home_Team': home,
                        'Away_Team': away,
                        'Home_Goals': h_goals,
                        'Away_Goals': a_goals,
                        'Outcome': outcome
                    })
                    count += 1
                except: continue
            print(f"   ✅ Extracted {count} matches from this season.")

        # SAVE MASTER FILE
        if all_matches:
            df = pd.DataFrame(all_matches)
            
            # Basic Cleaning
            df['Home_Team'] = df['Home_Team'].str.replace(' FC', '').str.strip()
            df['Away_Team'] = df['Away_Team'].str.replace(' FC', '').str.strip()
            
            df.to_csv('npfl_chronological_data.csv', index=False)
            print(f"\n💾 SUCCESS! Saved {len(df)} matches to 'npfl_chronological_data.csv'.")
            print(df.head())
        else:
            print("❌ No matches found. Check your internet connection.")

    finally:
        driver.quit()

if __name__ == "__main__":
    scrape_all_seasons()