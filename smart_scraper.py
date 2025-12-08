import pandas as pd
from bs4 import BeautifulSoup
import os

def scrape_any_html_in_folder():
    print(f"📂 Scanning folder: {os.getcwd()}...")
    
    # 1. Find all HTML files
    all_files = os.listdir('.')
    html_files = [f for f in all_files if f.endswith('.html') or f.endswith('.htm')]
    
    if not html_files:
        print("❌ No HTML files found in this folder!")
        print(f"   I see these files: {all_files[:5]}...")
        print("   👉 Please move your saved 'season_24.html' here.")
        return

    print(f"✅ Found {len(html_files)} HTML files: {html_files}")
    master_matches = []

    # 2. Loop through every HTML file found
    for file_name in html_files:
        print(f"\n   Processing {file_name}...")
        try:
            with open(file_name, 'r', encoding='utf-8') as f:
                soup = BeautifulSoup(f.read(), 'html.parser')
            
            # Find rows
            rows = soup.select("tr.match")
            if not rows:
                print(f"      ⚠️ No match data found in this file. Skipping.")
                continue
                
            print(f"      Found {len(rows)} matches. Extracting...")
            
            count = 0
            current_date = "Unknown"
            
            for row in rows:
                try:
                    # 1. Date
                    date_cell = row.select_one("td.date")
                    if date_cell and date_cell.text.strip():
                        current_date = date_cell.text.strip()
                    
                    # 2. Score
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
                        'Date': current_date,
                        'Home_Team': home,
                        'Away_Team': away,
                        'Home_Goals': h_goals,
                        'Away_Goals': a_goals,
                        'Outcome': outcome
                    })
                    count += 1
                except: continue
            print(f"      ✅ Extracted {count} valid results.")
                
        except Exception as e:
            print(f"❌ Error reading {file_name}: {e}")

    # 3. Save Master File
    if master_matches:
        df = pd.DataFrame(master_matches)
        
        # Clean Names
        df['Home_Team'] = df['Home_Team'].str.replace(' FC', '').str.strip()
        df['Away_Team'] = df['Away_Team'].str.replace(' FC', '').str.strip()
        
        # Remove duplicates
        df.drop_duplicates(inplace=True)
        
        output_file = 'npfl_chronological_data.csv'
        df.to_csv(output_file, index=False)
        print("\n" + "="*50)
        print(f"🎉 SUCCESS! Saved {len(df)} matches to '{output_file}'")
        print("="*50)
        print(df.head())
    else:
        print("\n❌ No matches extracted. Are the files definitely from Soccerway?")

if __name__ == "__main__":
    scrape_any_html_in_folder()