import os
import pandas as pd
import difflib

OUTPUT_FILE = "new_matches_upload.txt"
MASTER_DATA_FILE = "npfl_master_model_data.csv"

def get_input(prompt):
    return input(f"   > {prompt}: ").strip()

def load_valid_teams():
    """
    Loads unique team names from the master dataset.
    """
    if not os.path.exists(MASTER_DATA_FILE):
        return []
    
    try:
        df = pd.read_csv(MASTER_DATA_FILE)
        teams = pd.concat([df['Home_Team'], df['Away_Team']]).dropna().unique().tolist()
        return sorted(teams)
    except:
        return []

def smart_input_team(prompt, valid_teams):
    """
    Asks for a team name.
    If new, asks for confirmation AND adds it to the valid_teams list
    so it doesn't ask again in this session.
    """
    while True:
        user_input = get_input(prompt)
        
        # 1. Exact Match (Case Insensitive)
        valid_teams_lower = {t.lower(): t for t in valid_teams}
        
        if user_input.lower() in valid_teams_lower:
            # Return the properly capitalized version
            return valid_teams_lower[user_input.lower()]
        
        # 2. Fuzzy Match (Did you mean...?)
        matches = difflib.get_close_matches(user_input, valid_teams, n=1, cutoff=0.6)
        
        if matches:
            suggestion = matches[0]
            confirm = get_input(f"⚠️  Unknown team '{user_input}'. Did you mean '{suggestion}'? (y/n/new)")
            
            if confirm.lower() == 'y':
                return suggestion
            elif confirm.lower() == 'new':
                print(f"   ✨ Registering new team: {user_input}")
                valid_teams.append(user_input) # <--- LEARN IT INSTANTLY
                return user_input
            else:
                print("   🔄 Try entering the name again.")
                continue
        
        # 3. No Match Found (Brand New Team)
        confirm_new = get_input(f"⚠️  '{user_input}' looks like a brand new team. Keep it? (y/n)")
        if confirm_new.lower() == 'y':
            print(f"   ✨ Learned new team: {user_input}")
            valid_teams.append(user_input) # <--- LEARN IT INSTANTLY
            return user_input
        else:
            print("   🔄 Try again.")

def show_recent_history():
    print("\n🔍 CHECKING EXISTING DATASET...")
    if not os.path.exists(MASTER_DATA_FILE):
        print("   ⚠️ Master CSV not found.")
        return

    try:
        df = pd.read_csv(MASTER_DATA_FILE)
        if 'Date' in df.columns:
            df['Date_Temp'] = pd.to_datetime(df['Date'], dayfirst=True, errors='coerce')
            df = df.sort_values(by='Date_Temp')
            
            last_date = df.iloc[-1]['Date']
            print(f"   📅 LAST ENTRY DATE: {last_date}")
            print("\n   --- Last 3 Matches ---")
            tail = df.tail(3)
            for _, row in tail.iterrows():
                print(f"   • {row['Date']}: {row['Home_Team']} {row['Home_Goals']}-{row['Away_Goals']} {row['Away_Team']}")
            print("   ----------------------\n")
    except:
        pass

def main():
    print("="*50)
    print("⚽ NPFL SMART DATA ENTRY (With Session Learning)")
    print("="*50)

    # 1. Load Knowledge Base
    valid_teams = load_valid_teams()
    if valid_teams:
        print(f"   ✅ Loaded {len(valid_teams)} valid teams from history.")
    else:
        print("   ⚠️ No existing team data found. Starting fresh.")
        valid_teams = []

    # 2. Context
    show_recent_history()

    # 3. Start Entry
    date_input = get_input("Enter Match Date (DD.MM.YYYY)")
    if len(date_input.split('.')) != 3:
        print("❌ Invalid date format.")
        return

    matches = []
    
    while True:
        print(f"\n--- Match {len(matches) + 1} ---")
        
        # Pass the valid_teams list so it can be updated inside the function
        home = smart_input_team("Home Team", valid_teams)
        if home.lower() == 'q': break
        
        score_input = get_input("Score (e.g. 2-1)")
        score_clean = score_input.replace('-', ':')
        
        away = smart_input_team("Away Team", valid_teams)
        
        match_block = f"{date_input}\n{home}\n{home}\n{score_clean}\n{away}\n{away}"
        matches.append(match_block)
        
        print(f"   ✅ Staged: {home} vs {away} ({score_clean})")
        
        cont = get_input("Add another match? (y/n)")
        if cont.lower() != 'y':
            break

    # 4. Save
    if matches:
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(matches))
        
        print("\n" + "="*50)
        print(f"📄 Saved to: {OUTPUT_FILE}")
        print("👉 Go to App > Sidebar > Admin Access > Upload this file.")
        print("="*50)

if __name__ == "__main__":
    main()