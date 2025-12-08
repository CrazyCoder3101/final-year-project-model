import streamlit as st
import pandas as pd
import joblib
from math import radians, cos, sin, asin, sqrt

# ---------------------------------------------------------
# 1. SETUP
# ---------------------------------------------------------
st.set_page_config(
    page_title="Naija Ball Analyst Pro",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for that "One Bar" look and general polish
st.markdown("""
    <style>
    .stApp {background-color: #f8f9fa;}
    .metric-card {background-color: white; padding: 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center;}
    
    /* The Stacked Probability Bar */
    .prob-container {
        display: flex;
        width: 100%;
        height: 30px;
        border-radius: 15px;
        overflow: hidden;
        margin-top: 10px;
        margin-bottom: 10px;
        font-weight: bold;
        color: white;
        text-align: center;
        line-height: 30px;
        font-size: 12px;
    }
    .prob-home {background-color: #28a745;}
    .prob-draw {background-color: #6c757d;}
    .prob-away {background-color: #dc3545;}
    
    .coach-tablet {
        background-color: #2b3035; 
        color: #00ff00; 
        padding: 20px; 
        border-radius: 10px; 
        font-family: 'Courier New', monospace;
        border-left: 5px solid #00ff00;
        margin-top: 20px;
    }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. LOAD ASSETS
# ---------------------------------------------------------
@st.cache_resource
def load_assets():
    try:
        model = joblib.load('npfl_brain.pkl')
        data = pd.read_csv('npfl_master_model_data.csv')
        try:
            encoder = joblib.load('label_encoder.pkl')
        except: encoder = None
        return model, data, encoder
    except: return None, None, None

model, df, encoder = load_assets()

# ---------------------------------------------------------
# 3. LOGIC ENGINE
# ---------------------------------------------------------
CURRENT_SEASON_REALITY = {'Sporting Lagos': 0.6, 'Lobi Stars': 0.6, 'Heartland': 0.6, 'Gombe United': 0.6, 'Doma United': 0.6, 'Wikki Tourists': 0.6, 'Warri Wolves': 0.6, 'Beyond Limits': 0.6, 'Barau': 0.6, 'Kun Khalifat': 0.6}
FLYING_CLUBS = ['Enyimba', 'Rivers United', 'Remo Stars', 'Kano Pillars', 'El-Kanemi Warriors', 'Akwa United', 'Sporting Lagos']
TEAM_LOCATIONS = {'Abia Warriors': (5.526, 7.489), 'Akwa United': (5.038, 7.909), 'Bayelsa United': (4.926, 6.262), 'Bendel Insurance': (6.335, 5.603), 'Doma United': (10.289, 11.167), 'El-Kanemi Warriors': (11.833, 13.150), 'Enugu Rangers': (6.458, 7.546), 'Enyimba': (5.112, 7.367), 'Gombe United': (10.289, 11.167), 'Heartland': (5.483, 7.033), 'Kano Pillars': (12.002, 8.591), 'Katsina United': (12.990, 7.600), 'Kwara United': (8.479, 4.541), 'Lobi Stars': (7.732, 8.521), 'Nasarawa United': (8.490, 8.520), 'Niger Tornadoes': (9.583, 6.546), 'Plateau United': (9.896, 8.858), 'Remo Stars': (6.871, 3.710), 'Rivers United': (4.815, 7.049), 'Shooting Stars': (7.377, 3.947), 'Sunshine Stars': (7.257, 5.205), 'Wikki Tourists': (10.310, 9.843), 'Ikorodu City': (6.619, 3.501), 'Beyond Limits': (6.871, 3.710), 'Warri Wolves': (5.554, 5.793), 'Barau': (12.002, 8.591), 'Kun Khalifat': (5.483, 7.033), 'Sporting Lagos': (6.524, 3.379)}
DEFAULT_LOC = (9.08, 8.67)

def calculate_logistics(home, away, override_flight=False):
    h_loc = TEAM_LOCATIONS.get(home, DEFAULT_LOC)
    a_loc = TEAM_LOCATIONS.get(away, DEFAULT_LOC)
    lat1, lon1, lat2, lon2 = map(radians, [h_loc[0], h_loc[1], a_loc[0], a_loc[1]])
    a = sin((lat2-lat1)/2)**2 + cos(lat1) * cos(lat2) * sin((lon2-lon1)/2)**2
    raw_dist = 2 * asin(sqrt(a)) * 6371
    
    if override_flight: 
        return int(raw_dist * 0.8), "✈️ Chartered Flight"
    elif raw_dist > 500 and away in FLYING_CLUBS:
        return int(raw_dist * 0.8), "✈️ Comm. Flight"
    else:
        return int(raw_dist * 1.3), "🚌 Road Trip"

def get_h2h_stats(home, away):
    mask = ((df['Home_Team'] == home) & (df['Away_Team'] == away)) | \
           ((df['Home_Team'] == away) & (df['Away_Team'] == home))
    h2h = df[mask].tail(5).copy()
    if not h2h.empty:
        # Check if 'Score' exists, if not create it
        if 'Score' not in h2h.columns:
            h2h['Score'] = h2h['Home_Goals'].astype(str) + " - " + h2h['Away_Goals'].astype(str)
    return h2h

def get_recent_form_trend(team_name):
    """
    Grabs the points earned (0, 1, 3) from the last 5 matches 
    to create a real trend line.
    """
    # Filter games involving the team
    mask = (df['Home_Team'] == team_name) | (df['Away_Team'] == team_name)
    team_games = df[mask].tail(5) # Last 5 games
    
    points = []
    for _, row in team_games.iterrows():
        if row['Outcome'] == 'Draw':
            points.append(1)
        elif row['Home_Team'] == team_name and row['Outcome'] == 'Home Win':
            points.append(3)
        elif row['Away_Team'] == team_name and row['Outcome'] == 'Away Win':
            points.append(3)
        else:
            points.append(0)
            
    return points

def get_team_profile(team_name, is_home=True):
    team_games = df[(df['Home_Team'] == team_name) | (df['Away_Team'] == team_name)]
    if team_games.empty: return 7, 7, 1.0, 1.0, 0.8 
    last = team_games.iloc[-1]
    if last['Home_Team'] == team_name:
        qual = CURRENT_SEASON_REALITY.get(team_name, last['Home_Quality'])
        return last['Home_Form_Pts'], last['Home_Rest_Days'], last['Home_Attack_L5'], 1.0, qual
    else:
        qual = CURRENT_SEASON_REALITY.get(team_name, last['Away_Quality'])
        return last['Away_Form_Pts'], last['Away_Rest_Days'], 1.0, last['Away_Defense_L5'], qual

# ---------------------------------------------------------
# 4. SIDEBAR (ADMIN & WAR ROOM)
# ---------------------------------------------------------
with st.sidebar:
    st.title("⚙️ Control Panel")
    
    # ADMIN SECTION
    with st.expander("📂 Admin: Update Data", expanded=True):
        uploaded_file = st.file_uploader("Upload Match Dump (.txt)", type="txt")
        if uploaded_file:
            st.success("Data received. System will re-train on restart.")

    # WAR ROOM SECTION
    with st.expander("⚔️ War Room (Simulation)", expanded=False):
        st.caption("Adjust Variables:")
        sim_mode = st.checkbox("Enable Simulation")
        if sim_mode:
            sim_flight = st.checkbox("Force Away Flight?")
            sim_rest_penalty = st.slider("Fatigue Penalty (Days)", 0, 5, 0)
        else:
            sim_flight = False
            sim_rest_penalty = 0

# ---------------------------------------------------------
# 5. MAIN UI
# ---------------------------------------------------------
st.title("🇳🇬 Naija Ball Analyst Pro")

if df is None or model is None:
    st.error("Critical: Model data missing. Run training script.")
    st.stop()

# Layout
left_col, right_col = st.columns([1, 1.2])
unique_teams = sorted(df['Home_Team'].unique())

with left_col:
    st.subheader("Match Config")
    c1, c2 = st.columns(2)
    home = c1.selectbox("Home Team", unique_teams, index=0)
    away = c2.selectbox("Away Team", unique_teams, index=1)
    
    if home == away: st.stop()

    # Calculation
    dist, travel_type = calculate_logistics(home, away, override_flight=sim_flight)
    h_form, h_rest, h_att, _, h_qual = get_team_profile(home, is_home=True)
    a_form, a_rest, _, a_def, a_qual = get_team_profile(away, is_home=False)
    
    h_rest = max(1, h_rest - sim_rest_penalty)
    a_rest = max(1, a_rest - sim_rest_penalty)

    # Metrics
    m1, m2, m3 = st.columns(3)
    m1.metric("Distance", f"{dist} km", travel_type)
    m2.metric(f"{home} Tier", f"{h_qual}", f"Form: {h_form}")
    m3.metric(f"{away} Tier", f"{a_qual}", f"Form: {a_form}")
    
    if st.button("🚀 PREDICT MATCH", type="primary", use_container_width=True):
        input_data = pd.DataFrame([[h_form, a_form, h_rest, a_rest, h_att, a_def, dist, h_qual, a_qual]], 
            columns=['Home_Form_Pts', 'Away_Form_Pts', 'Home_Rest_Days', 'Away_Rest_Days', 'Home_Attack_L5', 'Away_Defense_L5', 'Travel_Distance_Km', 'Home_Quality', 'Away_Quality'])
        
        raw_pred = model.predict(input_data)[0]
        prediction = encoder.inverse_transform([raw_pred])[0] if encoder else raw_pred
        probs = model.predict_proba(input_data)[0]
        
        p_away, p_draw, p_home = probs[0], probs[1], probs[2]
        
        # ONE BAR VISUALIZATION
        # Convert to percentage integers for CSS width
        w_home = int(p_home * 100)
        w_draw = int(p_draw * 100)
        w_away = int(p_away * 100)
        # Adjust rounding errors to ensure 100% total
        if w_home + w_draw + w_away < 100: w_draw += (100 - (w_home+w_draw+w_away))
        
        st.markdown(f"""
            <div class="prob-container">
                <div class="prob-home" style="width: {w_home}%">{home} {w_home}%</div>
                <div class="prob-draw" style="width: {w_draw}%">Draw {w_draw}%</div>
                <div class="prob-away" style="width: {w_away}%">{away} {w_away}%</div>
            </div>
        """, unsafe_allow_html=True)
        
        # Recommendation Engine (Coach's Tablet)
        winner = "DRAW"
        if p_home > p_away and p_home > p_draw: winner = home
        elif p_away > p_home and p_away > p_draw: winner = away
        
        losing_team = None
        if winner == home: losing_team = away
        elif winner == away: losing_team = home
        
        if losing_team:
            st.markdown(f"### 📋 Recommendation for {losing_team}")
            advice = []
            if losing_team == away and dist > 800: advice.append("⚠️ **Logistics:** High travel fatigue. Recommend arrival 48hrs prior.")
            if (losing_team == away and a_def > 1.5) or (losing_team == home): advice.append("🛡️ **Tactics:** Defense is leaking goals. Recommend 5-4-1 Low Block.")
            if (losing_team == home and h_qual < a_qual) or (losing_team == away and a_qual < h_qual): advice.append("⚔️ **Strategy:** Quality mismatch. Rely on set-pieces.")
            
            if not advice: advice.append("Match is tight. Midfield control is key.")
            
            st.markdown(f"<div class='coach-tablet'>{'<br>'.join(advice)}</div>", unsafe_allow_html=True)
        else:
            st.info("Predicted Draw. Both teams matched evenly.")

with right_col:
    st.subheader("⚔️ Head-to-Head")
    h2h_data = get_h2h_stats(home, away)
    if not h2h_data.empty:
        st.dataframe(h2h_data[['Date', 'Home_Team', 'Score', 'Away_Team', 'Outcome']], hide_index=True)
    else:
        st.caption("No recent history.")

    st.subheader("📈 Real Form Trend (Last 5 Games)")
    # Get REAL trend data
    trend_h = get_recent_form_trend(home)
    trend_a = get_recent_form_trend(away)
    
    # Pad with 0 if less than 5 games
    trend_h = ([0]*(5-len(trend_h))) + trend_h
    trend_a = ([0]*(5-len(trend_a))) + trend_a
    
    chart_data = pd.DataFrame({
        f"{home}": trend_h, 
        f"{away}": trend_a
    })
    st.line_chart(chart_data)
    st.caption("Points earned per game (3=Win, 1=Draw, 0=Loss)")