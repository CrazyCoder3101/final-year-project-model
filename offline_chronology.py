import pandas as pd
from bs4 import BeautifulSoup
import os

# FILES TO PROCESS
FILES = ['season_24.html', 'season_23.html']

def scrape_local_files():
    print("📂 Starting Offline Scrape...")
    master_matches = []

    for file_name in FILES:
        if not os.path.exists(file_name):
            print(f"⚠️ Warning: {file_name} not found. Skipping.")
            continue
            
        print(f"   Processing {file_name}...")
        try:
            with open(file_name, 'r', encoding='utf-8') as f:
                soup = BeautifulSoup(f.read(), 'html.parser')
            
            rows = soup.select("tr.match")
            print(f"      Found {len(rows)} rows.")
            
            for row in rows:
                try:
                    # 1. Date
                    date_text = "Unknown"
                    date_cell = row.select_one("td.date")
                    if date_cell: date_text = date_cell.text.strip()
                    
                    # 2. Score check
                    score_cell = row.select_one("td.score-time")
                    if not score_cell or " - " not in score_cell.text:
                        continue
                        
                    h_goals, a_goals = map(int, score_cell.text.strip().split(" - "))
                    
                    # 3. Teams
                    home = row.select_one("td.team-a").text.strip()
                    away = row.select_one("td.team-b").text.strip()
                    
                    # 4. Outcome
                    if h_goals > a_goals: outcome = "Home Win"
                    elif a_goals > h_goals: outcome = "Away Win"
                    else: outcome = "Draw"
                    
                    master_matches.append({
                        'Date': date_text,
                        'Home_Team': home,
                        'Away_Team': away,
                        'Home_Goals': h_goals,
                        'Away_Goals': a_goals,
                        'Outcome': outcome
                    })
                except: continue
                
        except Exception as e:
            print(f"❌ Error reading {file_name}: {e}")

    # SAVE MASTER
    if master_matches:
        df = pd.DataFrame(master_matches)
        
        # Clean Team Names (Remove ' FC')
        df['Home_Team'] = df['Home_Team'].str.replace(' FC', '').str.strip()
        df['Away_Team'] = df['Away_Team'].str.replace(' FC', '').str.strip()
        
        df.to_csv('npfl_chronological_data.csv', index=False)
        print(f"\n✅ SUCCESS: Combined {len(df)} matches into 'npfl_chronological_data.csv'.")
        print(df.head())
    else:
        print("❌ No matches extracted. Did you save the HTML files correctly?")

if __name__ == "__main__":
    scrape_local_files()