import pandas as pd
from datetime import datetime

# CONFIGURATION
INPUT_FILE = 'npfl_chronological_data.csv'
OUTPUT_FILE = 'npfl_final_dataset.csv'

def calculate_form():
    print("🧠 Starting Form Engine...")
    
    try:
        df = pd.read_csv(INPUT_FILE)
    except FileNotFoundError:
        print(f"❌ Error: {INPUT_FILE} not found.")
        return

    # 1. SANITATION STATION (The Fix)
    # Remove rows where Date is "Unknown" or missing
    initial_count = len(df)
    df = df[df['Date'] != 'Unknown']
    df = df.dropna(subset=['Date'])
    
    # Also remove rows where Date looks like a header (e.g. contains "Date")
    df = df[~df['Date'].str.contains('Date', na=False)]
    
    print(f"   🧹 Cleaned data: Removed {initial_count - len(df)} bad rows.")

    # 2. CONVERT DATES
    try:
        df['Date_Obj'] = pd.to_datetime(df['Date'], format='%d/%m/%Y', dayfirst=True)
        # Sort strictly by date so we process past -> future
        df = df.sort_values(by='Date_Obj')
    except Exception as e:
        print(f"❌ Date Error: {e}")
        print("   👉 Check your CSV. The date format might be mixed (e.g., some have dots, some slashes).")
        return

    # 3. INITIALIZE TRACKERS
    team_history = {} 
    processed_matches = []

    print(f"   Processing {len(df)} matches sequentially...")

    for index, row in df.iterrows():
        home = row['Home_Team']
        away = row['Away_Team']
        date = row['Date_Obj']
        
        # --- A. RETRIEVE PAST FORM (BEFORE this match is played) ---
        
        def get_team_stats(team_name, current_match_date):
            if team_name not in team_history:
                # Defaults for first game ever seen
                return {
                    'Form_Pts_L5': 7,      # Assume mid-table form
                    'Goals_Scored_L5': 5, 
                    'Goals_Conceded_L5': 5,
                    'Days_Rest': 7         # Fresh
                }
            
            history = team_history[team_name]
            
            # 1. Calculate Fatigue
            last_match_date = history[-1]['Date']
            days_rest = (current_match_date - last_match_date).days
            if days_rest < 0: days_rest = 7 # Handle weird data glitches
            
            # 2. Get Last 5 Games
            last_5 = history[-5:]
            
            points = 0
            goals_for = 0
            goals_against = 0
            
            for m in last_5:
                points += m['Points']
                goals_for += m['GF']
                goals_against += m['GA']
                
            return {
                'Form_Pts_L5': points,
                'Goals_Scored_L5': goals_for,
                'Goals_Conceded_L5': goals_against,
                'Days_Rest': days_rest
            }

        h_stats = get_team_stats(home, date)
        a_stats = get_team_stats(away, date)
        
        # --- B. RECORD RESULT ---
        h_goals = int(row['Home_Goals'])
        a_goals = int(row['Away_Goals'])
        
        if h_goals > a_goals:
            h_pts, a_pts = 3, 0
        elif a_goals > h_goals:
            h_pts, a_pts = 0, 3
        else:
            h_pts, a_pts = 1, 1
            
        # Update History
        if home not in team_history: team_history[home] = []
        team_history[home].append({'Date': date, 'Points': h_pts, 'GF': h_goals, 'GA': a_goals})
        
        if away not in team_history: team_history[away] = []
        team_history[away].append({'Date': date, 'Points': a_pts, 'GF': a_goals, 'GA': h_goals})
        
        # --- C. ADD FEATURES ---
        row['Home_Form_Pts'] = h_stats['Form_Pts_L5']
        row['Away_Form_Pts'] = a_stats['Form_Pts_L5']
        row['Home_Rest_Days'] = h_stats['Days_Rest']
        row['Away_Rest_Days'] = a_stats['Days_Rest']
        row['Home_Attack_L5'] = h_stats['Goals_Scored_L5']
        row['Away_Defense_L5'] = a_stats['Goals_Conceded_L5']
        
        processed_matches.append(row)

    # 4. SAVE
    final_df = pd.DataFrame(processed_matches)
    final_df.drop(columns=['Date_Obj'], inplace=True)
    
    final_df.to_csv(OUTPUT_FILE, index=False)
    print("\n" + "="*50)
    print(f"🎉 SUCCESS! Engineered features for {len(final_df)} matches.")
    print(f"💾 Saved to: {OUTPUT_FILE}")
    print("="*50)
    print(final_df[['Date', 'Home_Team', 'Home_Form_Pts', 'Away_Team', 'Away_Form_Pts', 'Outcome']].tail())

if __name__ == "__main__":
    calculate_form()