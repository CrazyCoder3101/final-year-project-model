import pandas as pd
import os
import re

FILES = ['season_24.csv', 'season_23.csv']

def parse_manual_data():
    print("🧹 Starting Smart CSV Cleaner...")
    master_matches = []

    for filename in FILES:
        if not os.path.exists(filename):
            print(f"⚠️  File not found: {filename}")
            continue
            
        print(f"   Processing {filename}...")
        
        try:
            # 1. READ CSV SAFELY
            # header=None because usually copy-pastes don't have proper headers
            df = pd.read_csv(filename, header=None, dtype=str).fillna("")
            
            # DEBUG: Show what the raw data looks like
            print(f"      Rows found: {len(df)}")
            print("      First row sample:", df.iloc[0].tolist())

            # 2. FIND THE SCORE COLUMN
            # We look for a column where values match "Digit - Digit"
            score_col_idx = -1
            
            # Check first 10 rows to find the pattern
            for col in df.columns:
                matches = 0
                for val in df[col].head(10):
                    # Regex handles standard hyphen (-), en-dash (–), and em-dash (—)
                    if re.search(r'\d+\s*[-–]\s*\d+', str(val)):
                        matches += 1
                
                if matches > 2: # If we see >2 scores, this is the Score column
                    score_col_idx = col
                    print(f"      ✅ Detected Score in Column {col}")
                    break
            
            if score_col_idx == -1:
                print("      ❌ Could not auto-detect a Score column (e.g. '2 - 1').")
                print("      Check the CSV format.")
                continue

            # 3. EXTRACT DATA BASED ON SCORE COLUMN POSITION
            # Usually: Home is (Score - 1), Away is (Score + 1)
            # Date is usually Column 0
            
            home_col_idx = score_col_idx - 1
            away_col_idx = score_col_idx + 1
            date_col_idx = 0 
            
            count = 0
            for index, row in df.iterrows():
                try:
                    score_str = str(row[score_col_idx])
                    # Flexible regex for score
                    match = re.search(r'(\d+)\s*[-–]\s*(\d+)', score_str)
                    
                    if not match: continue

                    h_goals = int(match.group(1))
                    a_goals = int(match.group(2))
                    
                    # Extract Teams
                    home = str(row[home_col_idx]).strip()
                    away = str(row[away_col_idx]).strip()
                    date_val = str(row[date_col_idx]).strip()

                    # Basic Clean: Remove "FC" or extra spaces
                    home = home.replace(" FC", "")
                    away = away.replace(" FC", "")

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
                    count += 1
                except Exception as e:
                    continue
            
            print(f"      ✅ Extracted {count} matches.")

        except Exception as e:
            print(f"❌ Error reading {filename}: {e}")

    # SAVE
    if master_matches:
        df_out = pd.DataFrame(master_matches)
        
        # Final Clean: Drop rows where Team Name is too short or junk
        df_out = df_out[df_out['Home_Team'].str.len() > 2]
        
        output = 'npfl_chronological_data.csv'
        df_out.to_csv(output, index=False)
        print(f"\n🎉 SUCCESS! Saved {len(df_out)} matches to '{output}'")
        print(df_out.head())
    else:
        print("\n❌ No matches found. See debug info above.")

if __name__ == "__main__":
    parse_manual_data()