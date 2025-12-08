import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from webdriver_manager.microsoft import EdgeChromiumDriverManager

# CONFIGURATION
# This URL points to the NPFL 2024/2025 matches page on Soccerway
# We will grab what is visible (usually recent results)
URL = "https://int.soccerway.com/national/nigeria/premier-league/20242025/regular-season/r82054/matches/"

def scrape_with_edge():
    print("🌍 Launching Microsoft Edge Automation...")
    
    options = Options()
    # options.add_argument("--headless") # Keep this commented out so you can see it working
    
    # This automatically finds the right Edge driver for your computer
    driver = webdriver.Edge(service=Service(EdgeChromiumDriverManager().install()), options=options)
    
    try:
        print(f"   Navigating to {URL}...")
        driver.get(URL)
        
        # Give it time to load the page and any popups
        time.sleep(8) 
        
        # Cookie Popup Handler (Soccerway often has one)
        try:
            # Try to find a generic "Agree" or "Accept" button just in case
            buttons = driver.find_elements(By.TAG_NAME, "button")
            for btn in buttons:
                if "agree" in btn.text.lower() or "accept" in btn.text.lower():
                    btn.click()
                    time.sleep(2)
                    break
        except:
            pass # If no popup, just continue

        matches = []
        
        # Soccerway table rows for matches usually have class 'match'
        # We look for the table row <tr> with class="match"
        rows = driver.find_elements(By.CSS_SELECTOR, "tr.match")
        
        print(f"   Found {len(rows)} match rows. Parsing...")
        
        current_date = "Unknown"
        
        for row in rows:
            try:
                # 1. THE DATE
                # Soccerway has a weird structure where the date is sometimes in a header row above.
                # But typically, the 'date' cell in the row contains the timestamp (e.g., "16/11/24")
                try:
                    date_cell = row.find_element(By.CSS_SELECTOR, "td.date")
                    date_text = date_cell.text.strip()
                    if date_text:
                        current_date = date_text # Update date if present
                except:
                    pass # Keep using the last known date if cell is empty

                # 2. THE STATUS/SCORE
                # We only want finished games. They usually have a score like "2 - 1"
                score_cell = row.find_element(By.CSS_SELECTOR, "td.score-time")
                score_text = score_cell.text.strip()
                
                if " - " not in score_text:
                    continue # Skip fixtures that haven't played yet
                
                # 3. THE TEAMS
                home_cell = row.find_element(By.CSS_SELECTOR, "td.team-a")
                home_team = home_cell.text.strip()
                
                away_cell = row.find_element(By.CSS_SELECTOR, "td.team-b")
                away_team = away_cell.text.strip()
                
                # 4. PARSE OUTCOME
                h_goals, a_goals = score_text.split(" - ")
                h_goals = int(h_goals)
                a_goals = int(a_goals)
                
                if h_goals > a_goals: outcome = "Home Win"
                elif a_goals > h_goals: outcome = "Away Win"
                else: outcome = "Draw"
                
                # Clean up the date (Add year if missing, Soccerway format is usually DD/MM/YY)
                
                matches.append({
                    'Date': current_date,
                    'Home_Team': home_team,
                    'Away_Team': away_team,
                    'Home_Goals': h_goals,
                    'Away_Goals': a_goals,
                    'Outcome': outcome
                })
                
            except Exception as e:
                continue
                
        # Save results
        if matches:
            df = pd.DataFrame(matches)
            df.to_csv('npfl_chronological_data.csv', index=False)
            print(f"✅ Successfully scraped {len(df)} ordered matches.")
            print("\n👀 Preview:")
            print(df.head())
        else:
            print("❌ No matches found. The page structure might have changed or loaded slowly.")
            
    except Exception as e:
        print(f"❌ Critical Error: {e}")
        
    finally:
        print("🔒 Closing Browser...")
        driver.quit()

if __name__ == "__main__":
    scrape_with_edge()