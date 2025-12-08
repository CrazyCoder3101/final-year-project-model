import pandas as pd
import numpy as np
from math import radians, cos, sin, asin, sqrt

INPUT_FILE = 'npfl_final_dataset.csv'
OUTPUT_FILE = 'npfl_master_model_data.csv'

# 1. COORDINATES
TEAM_LOCATIONS = {
    'Abia Warriors': (5.526, 7.489), 'Akwa United': (5.038, 7.909),
    'Bayelsa United': (4.926, 6.262), 'Bendel Insurance': (6.335, 5.603),
    'Doma United': (10.289, 11.167), 'El-Kanemi Warriors': (11.833, 13.150),
    'Enugu Rangers': (6.458, 7.546), 'Enyimba': (5.112, 7.367),
    'Gombe United': (10.289, 11.167), 'Heartland': (5.483, 7.033),
    'Kano Pillars': (12.002, 8.591), 'Katsina United': (12.990, 7.600),
    'Kwara United': (8.479, 4.541), 'Lobi Stars': (7.732, 8.521),
    'Nasarawa United': (8.490, 8.520), 'Niger Tornadoes': (9.583, 6.546),
    'Plateau United': (9.896, 8.858), 'Remo Stars': (6.871, 3.710),
    'Rivers United': (4.815, 7.049), 'Shooting Stars': (7.377, 3.947),
    'Sunshine Stars': (7.257, 5.205), 'Wikki Tourists': (10.310, 9.843),
    'Ikorodu City': (6.619, 3.501), 'Beyond Limits': (6.871, 3.710),
    'Warri Wolves': (5.554, 5.793), 'Barau': (12.002, 8.591),
    'Kun Khalifat': (5.483, 7.033), 'Sporting Lagos': (6.524, 3.379)
}
DEFAULT_LOC = (9.08, 8.67)

# 2. THE "WEALTHY FLYERS" LIST
# Teams that have the budget to fly for long distances
FLYING_CLUBS = [
    'Enyimba', 'Rivers United', 'Remo Stars', 'Kano Pillars', 
    'El-Kanemi Warriors', 'Akwa United', 'Sporting Lagos'
]

def haversine(coord1, coord2):
    lat1, lon1, lat2, lon2 = map(radians, [coord1[0], coord1[1], coord2[0], coord2[1]])
    dlon = lon2 - lon1; dlat = lat2 - lat1 
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a)) 
    raw_km = c * 6371 
    return raw_km

def calculate_logistics(home, away):
    h_loc = TEAM_LOCATIONS.get(home, DEFAULT_LOC)
    a_loc = TEAM_LOCATIONS.get(away, DEFAULT_LOC)
    
    raw_dist = haversine(h_loc, a_loc)
    
    # LOGIC: FLIGHT VS ROAD
    # If the distance is huge (>500km) AND the away team is wealthy...
    # They probably fly.
    if raw_dist > 500 and away in FLYING_CLUBS:
        # Flight Factor: 0.8 (Less fatigue than raw distance because it's fast)
        return round(raw_dist * 0.8, 1)
    else:
        # Road Factor: 1.3 (Bad roads, checkpoints, bus fatigue)
        return round(raw_dist * 1.3, 1)

def calculate_dynamic_strength(df):
    all_teams = pd.concat([df['Home_Team'], df['Away_Team']]).unique()
    team_performance = {team: [] for team in all_teams}
    h_str, a_str = [], []
    
    for index, row in df.iterrows():
        home = row['Home_Team']
        away = row['Away_Team']
        
        def get_score(t):
            hist = team_performance.get(t, [])
            if len(hist) < 5: return 0.8
            recent = hist[-10:]
            avg = sum(recent)/len(recent)
            if avg >= 2.0: return 1.3
            elif avg >= 1.5: return 1.1
            elif avg >= 1.0: return 1.0
            elif avg >= 0.5: return 0.8
            else: return 0.6

        h_str.append(get_score(home))
        a_str.append(get_score(away))
        
        h_pts = 3 if row['Outcome'] == 'Home Win' else (1 if row['Outcome'] == 'Draw' else 0)
        a_pts = 3 if row['Outcome'] == 'Away Win' else (1 if row['Outcome'] == 'Draw' else 0)
        
        team_performance[home].append(h_pts)
        team_performance[away].append(a_pts)

    return h_str, a_str

def add_final_geography():
    print("🌍 Integrating Advanced Logistics (Flights vs Road)...")
    try:
        df = pd.read_csv(INPUT_FILE)
    except: return

    # Clean
    df = df[~df['Home_Team'].astype(str).str.lower().str.contains('dec\.')]
    name_map = {'Enyimba Aba': 'Enyimba', 'Rangers International': 'Enugu Rangers', 'El Kanemi': 'El-Kanemi Warriors'}
    df['Home_Team'] = df['Home_Team'].replace(name_map)
    df['Away_Team'] = df['Away_Team'].replace(name_map)

    # 1. LOGISTICS
    dists = []
    for index, row in df.iterrows():
        dists.append(calculate_logistics(row['Home_Team'], row['Away_Team']))

    df['Travel_Distance_Km'] = dists

    # 2. DYNAMIC QUALITY
    h_q, a_q = calculate_dynamic_strength(df)
    df['Home_Quality'] = h_q
    df['Away_Quality'] = a_q
    
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"🎉 SUCCESS: Logistics Updated. Flight paths active for wealthy clubs.")

if __name__ == "__main__":
    add_final_geography()