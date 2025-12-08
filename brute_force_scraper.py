import pandas as pd
import os

FILES = ['season_24.html', 'season_23.html']

def brute_force_scrape():
    print("🚜 Starting Brute Force Scrape...")
    master_matches = []

    for file_name in FILES:
        if not os.path.exists(file_name):
            print(f"⚠️ Missing {file_name}")
            continue

        print(f"   Parsing {file_name}...")
        try:
            # 1. READ ALL TABLES
            # This function finds every single <table> tag in the file
            dfs = pd.read_html(file_name)
            print(f"      Found {len(dfs)} tables in this file.")

            # 2. FIND THE MATCH TABLE
            # We look for a table that has columns like "Day", "Home", "Score"
            match_table = None
            for df in dfs:
                # Check if it looks like a match list (usually has many rows and a score column)
                if len(df) > 10 and df.shape[1] > 4: 
                    match_table = df
                    break
            
            if match_table is None:
                print("      ❌ Could not identify the match table.")
                continue

            print(f"      Found match table with {len(match_table)} rows. Cleaning...")

            # 3. CLEAN THE DATA
            # Soccerway tables are messy when read directly. We need to identify columns.
            # Usually columns are: [Date, Team A, Score, Team B, ...]
            
            # Rename columns based on index (0, 1, 2...) because headers might be messy
            # We assume: Col 1=Date, Col 2=Home, Col 3=Score, Col 4=Away (Approximation)
            
            # Let's clean row by row to be safe
            for index, row in match_table.iterrows():
                try:
                    # Convert row to string to search for scores
                    row_str = row.astype(str).tolist()
                    
                    # Find the score (e.g., "2 - 1")
                    score_idx = -1
                    h_goals = 0
                    a_goals = 0
                    
                    for i, cell in enumerate(row_str):
                        if " - " in cell and len(cell) < 8: # Likely the score
                            score_idx = i
                            parts = cell.split(" - ")
                            h_goals = int(parts[0])
                            a_goals = int(parts[1])
                            break
                    
                    if score_idx == -1: continue # No score found (maybe postponed game)

                    # If Score is at index X, Home Team is usually X-1, Away is X+1
                    home = row_str[score_idx - 1]
                    away = row_str[score_idx + 1]
                    
                    # Date is usually index 0 or 1
                    date_val = row_str[0] if len(row_str[0]) > 4 else row_str[1]

                    # Outcome
                    if h_goals > a_goals: outcome = "Home Win"
                    elif a_goals > h_goals: outcome = "Away Win"
                    else: outcome = "Draw"

                    master_matches.append({
                        'Date': date_val,
                        'Home_Team': home,
                        'Away_Team': away,
                        'Home_Goals': h_goals,
                        'Away_Goals': a_goals,
                        'Outcome': outcome
                    })
                except:
                    continue
                    
        except Exception as e:
            print(f"❌ Error with pandas read: {e}")

    # SAVE
    if master_matches:
        df = pd.DataFrame(master_matches)
        
        # Filter out junk rows
        df = df[df['Home_Team'] != 'nan']
        
        output = 'npfl_chronological_data.csv'
        df.to_csv(output, index=False)
        print(f"\n✅ SUCCESS! Extracted {len(df)} matches to {output}")
        print(df.head())
    else:
        print("\n❌ Still no matches. Did you 'Copy Outer HTML' correctly?")

if __name__ == "__main__":
    brute_force_scrape()