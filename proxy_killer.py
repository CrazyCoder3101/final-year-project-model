import requests
from bs4 import BeautifulSoup
import pandas as pd
import os

# 1. KILL PROXIES (The Magic Step)
# This forces Python to ignore any school/network proxies stuck in memory
for k in ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy']:
    if k in os.environ:
        del os.environ[k]
        print(f"   ✂️  Cut proxy connection: {k}")

# CONFIGURATION
URLS = [
    "https://int.soccerway.com/national/nigeria/premier-league/20242025/regular-season/r82054/matches/",
    "https://int.soccerway.com/national/nigeria/premier-league/20232024/regular-season/r76985/matches/"
]

def direct_scrape():
    print("🚀 Launching Direct Request (Proxy-Free)...")
    
    # Fake being a real browser to avoid being blocked
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    all_matches = []

    for url in URLS:
        print(f"\n🌍 Connecting to: {url}...")
        try:
            response = requests.get(url, headers=headers, timeout=15)
            
            if response.status_code != 200:
                print(f"   ❌ Server blocked us. Status Code: {response.status_code}")
                continue
                
            print("   ✅ Connected! Parsing HTML...")
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find rows
            rows = soup.select("tr.match")
            print(f"      Found {len(rows)} matches.")
            
            current_date = "Unknown"
            count = 0
            
            for row in rows:
                try:
                    # 1. DATE
                    # Soccerway structure is tricky. Sometimes date is in a separate row.
                    # We check if this row has a date cell
                    date_cell = row.select_one("td.date")
                    if date_cell and date_cell.text.strip():
                        current_date = date_cell.text.strip()
                    
                    # 2. TEAMS
                    home_cell = row.select_one("td.team-a")
                    away_cell = row.select_one("td.team-b")
                    
                    if not home_cell or not away_cell: continue
                    
                    home = home_cell.text.strip()
                    away = away_cell.text.strip()
                    
                    # 3. SCORE
                    score_cell = row.select_one("td.score-time")
                    score_text = score_cell.text.strip()
                    
                    if " - " not in score_text: continue # Skip unplayed
                    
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
            
            print(f"      ✅ Extracted {count} valid matches.")

        except Exception as e:
            print(f"   ❌ Network Error: {e}")

    # SAVE
    if all_matches:
        df = pd.DataFrame(all_matches)
        
        # Clean Names
        df['Home_Team'] = df['Home_Team'].str.replace(' FC', '').str.strip()
        df['Away_Team'] = df['Away_Team'].str.replace(' FC', '').str.strip()
        
        df.to_csv('npfl_chronological_data.csv', index=False)
        print("\n" + "="*50)
        print(f"🎉 SUCCESS! Saved {len(df)} matches to 'npfl_chronological_data.csv'")
        print("="*50)
        print(df.head())
    else:
        print("\n❌ Failed. If this failed, Soccerway is blocking the script completely.")

if __name__ == "__main__":
    direct_scrape()