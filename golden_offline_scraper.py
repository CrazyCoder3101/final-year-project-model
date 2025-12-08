import pandas as pd
import os

# CONFIGURATION
FILE_NAME = 'golden_season.html'

def parse_local_golden_file():
    print(f"📂 Reading local file: {FILE_NAME}...")
    
    if not os.path.exists(FILE_NAME):
        print(f"❌ Error: {FILE_NAME} not found.")
        print("   👉 Save the WorldFootball 'All Matches' page to your project folder first!")
        return

    try:
        # 1. READ HTML TABLES
        # We read directly from the file
        dfs = pd.read_html(FILE_NAME)
        
        match_df = None
        # Find the big table
        for df in dfs:
            if len(df) > 50: # The match table is long
                match_df = df
                break
        
        if match_df is None:
            print("❌ No match table found in the file. Did you save it correctly?")
            return

        print(f"   ✅ Found raw table with {len(match_df)} rows. Cleaning...")

        # 2. CLEANING
        # WorldFootball 'All Matches' table usually has columns:
        # Date | Time | Home | - | Away | Score | ...
        # We select columns by index [0, 2, 4, 5] (Date, Home, Away, Score)
        
        # Create a clean copy
        clean_df = match_df.iloc[:, [0, 2, 4, 5]].copy()
        clean_df.columns = ['Date', 'Home_Team', 'Away_Team', 'Score']
        
        # 3. FIX DATES (The Magic Step)
        # WorldFootball leaves dates blank if they are the same as above.
        # ffill() fills the blanks with the date from the row above.
        clean_df['Date'] = clean_df['Date'].ffill()
        
        # 4. FILTER JUNK
        # Keep only rows where score has a colon ":" (e.g. 2:1)
        clean_df = clean_df[clean_df['Score'].str.contains(':', na=False)]
        
        # 5. PARSE SCORES
        # Remove extra info like "(1:0)"
        clean_df['Score'] = clean_df['Score'].str.split(" ").str[0]
        
        # Split Score into H/A Goals
        clean_df[['Home_Goals', 'Away_Goals']] = clean_df['Score'].str.split(':', expand=True).astype(int)
        
        # 6. DETERMINE OUTCOME
        def get_outcome(row):
            if row['Home_Goals'] > row['Away_Goals']: return 'Home Win'
            elif row['Away_Goals'] > row['Home_Goals']: return 'Away Win'
            return 'Draw'

        clean_df['Outcome'] = clean_df.apply(get_outcome, axis=1)
        
        # 7. CLEAN TEAM NAMES
        clean_df['Home_Team'] = clean_df['Home_Team'].str.replace(' FC', '').str.strip()
        clean_df['Away_Team'] = clean_df['Away_Team'].str.replace(' FC', '').str.strip()
        
        # Final Selection
        final_df = clean_df[['Date', 'Home_Team', 'Away_Team', 'Home_Goals', 'Away_Goals', 'Outcome']]
        
        # SAVE
        output = 'npfl_chronological_data.csv'
        final_df.to_csv(output, index=False)
        
        print("\n" + "="*50)
        print(f"🎉 SUCCESS! Extracted {len(final_df)} matches to '{output}'")
        print("="*50)
        print(final_df.head())

    except Exception as e:
        print(f"❌ Critical Error: {e}")
        print("   If this mentions 'lxml' or 'html5lib', install them: pip install lxml html5lib")

if __name__ == "__main__":
    parse_local_golden_file()