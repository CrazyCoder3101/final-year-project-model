import pandas as pd
import numpy as np
from math import radians, cos, sin, asin, sqrt

# 1. THE MAP OF THE NPFL (Coordinates)
# I have mapped the major cities for the 2024/25 teams.
TEAM_LOCATIONS = {
    'Abia Warriors':    (5.526, 7.489),   # Umuahia
    'Akwa United':      (5.038, 7.909),   # Uyo
    'Bayelsa United':   (4.926, 6.262),   # Yenagoa
    'Bendel Insurance': (6.335, 5.603),   # Benin City
    'Doma United':      (10.289, 11.167), # Gombe
    'El-Kanemi Warriors':(11.833, 13.150),# Maiduguri (The Longest Trip)
    'Enugu Rangers':    (6.458, 7.546),   # Enugu
    'Enyimba':          (5.112, 7.367),   # Aba
    'Gombe United':     (10.289, 11.167), # Gombe
    'Heartland':        (5.483, 7.033),   # Owerri
    'Kano Pillars':     (12.002, 8.591),  # Kano
    'Katsina United':   (12.990, 7.600),  # Katsina
    'Kwara United':     (8.479, 4.541),   # Ilorin
    'Lobi Stars':       (7.732, 8.521),   # Makurdi
    'Nasarawa United':  (8.490, 8.520),   # Lafia
    'Niger Tornadoes':  (9.583, 6.546),   # Minna
    'Plateau United':   (9.896, 8.858),   # Jos
    'Remo Stars':       (6.871, 3.710),   # Ikenne
    'Rivers United':    (4.815, 7.049),   # Port Harcourt
    'Shooting Stars':   (7.377, 3.947),   # Ibadan
    'Sporting Lagos':   (6.524, 3.379),   # Lagos
    'Sunshine Stars':   (7.257, 5.205),   # Akure
    'Wikki Tourists':   (10.310, 9.843),  # Bauchi
    'Ikorodu City':     (6.619, 3.501),   # Ikorodu (Lagos)
}

# 2. HAVERSINE FORMULA (Calculates distance "as the crow flies")
def haversine(coord1, coord2):
    # Convert decimal degrees to radians 
    lat1, lon1, lat2, lon2 = map(radians, [coord1[0], coord1[1], coord2[0], coord2[1]])

    # Haversine formula 
    dlon = lon2 - lon1 
    dlat = lat2 - lat1 
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a)) 
    r = 6371 # Radius of earth in kilometers
    return c * r

def add_travel_features():
    print("🌍 Loading Match Data...")
    try:
        df = pd.read_csv('npfl_training_data.csv')
    except FileNotFoundError:
        print("❌ Error: npfl_training_data.csv not found.")
        return

    travel_dist_list = []
    fatigue_list = []

    print("🚌 Calculating Travel Distances for every match...")

    for index, row in df.iterrows():
        home_team = row['Home_Team']
        away_team = row['Away_Team']
        
        # Default coords if team not found (e.g. old relegated teams)
        # We default to (9.08, 8.67) - Center of Nigeria (Abujaish)
        home_loc = TEAM_LOCATIONS.get(home_team, (9.08, 8.67))
        away_loc = TEAM_LOCATIONS.get(away_team, (9.08, 8.67))

        # Home team travels 0km (usually)
        # Away team travels distance
        dist = haversine(home_loc, away_loc)
        
        # ROAD FACTOR: "As the crow flies" is too straight. 
        # Nigerian roads wind. We multiply by 1.3 to estimate road distance.
        road_dist = dist * 1.3
        
        travel_dist_list.append(round(road_dist, 1))
        
        # FATIGUE FACTOR: 
        # > 400km is a "Long Trip" in Nigeria (Rough roads)
        # > 800km is "Extreme"
        if road_dist > 800:
            fatigue = "High"
        elif road_dist > 400:
            fatigue = "Medium"
        else:
            fatigue = "Low"
        fatigue_list.append(fatigue)

    # Add to DataFrame
    df['Travel_Distance_Km'] = travel_dist_list
    df['Travel_Fatigue'] = fatigue_list

    # Save
    df.to_csv('npfl_training_data_v2.csv', index=False)
    print("✅ Created 'npfl_training_data_v2.csv' with Travel Metrics.")
    
    # Preview
    print("\n👀 The Longest Trips in the Dataset:")
    print(df.sort_values(by='Travel_Distance_Km', ascending=False)[
        ['Home_Team', 'Away_Team', 'Travel_Distance_Km', 'Outcome']
    ].head(5))

if __name__ == "__main__":
    add_travel_features()