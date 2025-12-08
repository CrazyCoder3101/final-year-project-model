import requests
from bs4 import BeautifulSoup
import pandas as pd
import os

# 1. KILL PROXY SETTINGS (Just in case)
for k in ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy']:
    if k in os.environ:
        del os.environ[k]

# 2. TARGET URLs (Static Pages)
URLS = [
    # 2024/2025 Season
    "https://www.worldfootball.net/all_matches/nga-premier-league-2024-2025/",
    # 2023/2024 Season
    "https://www.worldfootball.net/all_matches/nga-premier-league-2023-2024/"
]

def scrape_worldfootball():
    print("🚀 Launching WorldFootball.net Scraper...")
    
    # User-Agent to look like a real laptop
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    all_matches = []

    for url in URLS:
        print(f"\n🌍 Connecting to: {url}...")
        try:
            response = requests.get(url, headers=headers, timeout=15)
            
            if response.status_code != 200:
                print(f"   ❌ Error: Status Code {response.status_code}")
                continue
                
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # The matches are in a table with class "standard_tabelle"
            tables = soup.find_all("table", {"class": "standard_tabelle"})
            
            if not tables:
                print("   ❌ No data table found.")
                continue
                
            # Usually the match table is the first one
            rows = tables[0].find_all("tr")
            print(f"   found {len(rows)} rows. Parsing...")
            
            current_date = "Unknown"
            
            for row in rows:
                cols = row.find_all("td")
                if not cols: continue # Skip headers
                
                # WorldFootball Table Structure:
                # Col 0: Date (sometimes empty if same as previous)
                # Col 1: Time
                # Col 2: Home Team
                # Col 3: "-" (Separator)
                # Col 4: Away Team
                # Col 5: Score (e.g. "2:1")
                
                if len(cols) < 6: continue
                
                # 1. DATE HANDLING
                date_text = cols[0].text.strip()
                if date_text:
                    current_date = date_text # Update date
                
                # 2. EXTRACT TEAMS
                home = cols[2].text.strip()
                away = cols[4].text.strip()
                
                # 3. SCORE HANDLING
                score_text = cols[5].text.strip()
                
                # Clean score (remove (HT) info if present)
                score_text = score_text.split(" ")[0] # "2:1 (1:0)" -> "2:1"
                
                if ":" not in score_text: 
                    continue # Skip if no score
                
                try:
                    h_goals, a_goals = map(int, score_text.split(":"))
                    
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
                except:
                    continue
                    
            print(f"   ✅ Extracted valid matches from this season.")

        except Exception as e:
            print(f"   ❌ Error: {e}")

    # SAVE
    if all_matches:
        df = pd.DataFrame(all_matches)
        
        # CLEANING: WorldFootball names might differ slightly
        # e.g. "Remo Stars FC" -> "Remo Stars"
        df['Home_Team'] = df['Home_Team'].str.replace(' FC', '').str.strip()
        df['Away_Team'] = df['Away_Team'].str.replace(' FC', '').str.strip()
        
        output = 'npfl_chronological_data.csv'
        df.to_csv(output, index=False)
        print("\n" + "="*50)
        print(f"🎉 SUCCESS! Saved {len(df)} matches to '{output}'")
        print("="*50)
        print(df.head())
    else:
        print("\n❌ Failed to scrape. The site might be blocked or changed.")

if __name__ == "__main__":
    scrape_worldfootball()