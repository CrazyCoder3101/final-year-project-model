import pandas as pd
import re
import os
from datetime import datetime

# LIST OF FILES
FILES = ['raw_23.txt', 'raw_24.txt', 'raw_current.txt']

def parse_vertical_text():
    print("⏳ Starting Time-Aware Parser...")
    
    # Set "Today" to filter out future games
    # Since you are in Dec 2025, we use the system clock
    today = datetime.now()
    print(f"   📅 Today is: {today.strftime('%d/%m/%Y')}")
    
    master_matches = []
    dropped_future = 0
    dropped_time = 0

    for file_name in FILES:
        if not os.path.exists(file_name): continue
            
        print(f"   📂 Processing {file_name}...")
        with open(file_name, 'r', encoding='utf-8') as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]

        current_date_str = "Unknown"
        current_date_obj = None

        for i, line in enumerate(lines):
            # 1. DATE PARSING (Format: DD.MM.YYYY)
            if re.match(r'^\d{2}\.\d{2}\.\d{4}$', line):
                current_date_str = line
                try:
                    # Convert to object to compare with today
                    current_date_obj = datetime.strptime(line, '%d.%m.%Y')
                except:
                    current_date_obj = None
                continue

            # 2. SCORE vs TIME CHECK
            # We look for the pattern Digit:Digit
            if re.match(r'^\d+:\d+$', line):
                # A. CHECK IF FUTURE
                if current_date_obj and current_date_obj > today:
                    # This match hasn't happened yet
                    dropped_future += 1
                    continue

                # B. CHECK IF IT IS A TIME (e.g., 16:00)
                # Logic: If Home Goals > 10, it's likely a timestamp (14:00, 16:00)
                # NPFL records rarely exceed 6-7 goals.
                parts = line.split(':')
                val_1 = int(parts[0])
                val_2 = int(parts[1])
                
                if val_1 > 9: 
                    # This is definitely 14:00, 15:00, or 16:00
                    dropped_time += 1
                    continue

                # If we passed those checks, it's a valid score (e.g., 1:0, 3:2)
                try:
                    h_goals = val_1
                    a_goals = val_2
                    
                    # Grab Teams (Line Above / Line Below)
                    home_team = lines[i-1]
                    away_team = lines[i+1]
                    
                    # Safety Check: Ensure lines[i+1] isn't another date or score
                    # (Sometimes text dumps get messy)
                    if re.match(r'^\d', away_team): continue 

                    if h_goals > a_goals: outcome = "Home Win"
                    elif a_goals > h_goals: outcome = "Away Win"
                    else: outcome = "Draw"
                    
                    master_matches.append({
                        'Date': current_date_str,
                        'Home_Team': home_team.strip(),
                        'Away_Team': away_team.strip(),
                        'Home_Goals': h_goals,
                        'Away_Goals': a_goals,
                        'Outcome': outcome
                    })
                except: continue

    # SAVE
    if master_matches:
        df = pd.DataFrame(master_matches)
        
        # CLEANING
        df['Home_Team'] = df['Home_Team'].str.replace(' FC', '').str.strip()
        df['Away_Team'] = df['Away_Team'].str.replace(' FC', '').str.strip()
        df['Date'] = df['Date'].str.replace('.', '/', regex=False)

        # DEDUPLICATE (Aggressive)
        before_count = len(df)
        df.drop_duplicates(subset=['Date', 'Home_Team', 'Away_Team'], keep='first', inplace=True)
        
        # DATE SORT
        try:
            df['Date_Obj'] = pd.to_datetime(df['Date'], format='%d/%m/%Y', dayfirst=True)
            df = df.sort_values(by='Date_Obj').drop(columns=['Date_Obj'])
        except: pass

        output = 'npfl_chronological_data.csv'
        df.to_csv(output, index=False)
        
        print("\n" + "="*50)
        print(f"🎉 CLEANED DATASET: {len(df)} Played Matches.")
        print(f"🗑️  Filtered out {dropped_future} Future Fixtures.")
        print(f"🗑️  Filtered out {dropped_time} Time-stamps (e.g. 16:00).")
        print("="*50)
        print(df.tail())
    else:
        print("❌ No matches found.")

if __name__ == "__main__":
    parse_vertical_text()