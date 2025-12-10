import streamlit as st
import pandas as pd
import joblib
import plotly.graph_objects as go
import plotly.express as px
from math import radians, cos, sin, asin, sqrt
from collections import defaultdict

# ---------------------------------------------------------
# 1. SETUP
# ---------------------------------------------------------
st.set_page_config(
    page_title="Naija Ball Analyst Pro",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .stApp {background-color: #f8f9fa;}
    .metric-card {background-color: white; padding: 10px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center;}
    
    .prob-container {
        display: flex; width: 100%; height: 35px; border-radius: 8px; overflow: hidden;
        margin: 15px 0; font-weight: bold; color: white; text-align: center; line-height: 35px; font-size: 14px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.2);
    }
    .prob-home {background-color: #28a745;}
    .prob-draw {background-color: #6c757d;}
    .prob-away {background-color: #dc3545;}
    
    .coach-tablet {
        background-color: #212529; color: #00ff00; padding: 15px; 
        border-radius: 8px; font-family: 'Courier New', monospace; border-left: 4px solid #00ff00; margin-top: 15px;
        font-size: 14px;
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
        try: encoder = joblib.load('label_encoder.pkl')
        except: encoder = None
        
        if 'Date' in data.columns:
            data['Date_Obj'] = pd.to_datetime(data['Date'], format='%d/%m/%Y', errors='coerce')
            data = data.sort_values(by='Date_Obj')
            
        return model, data, encoder
    except: return None, None, None

model, df, encoder = load_assets()

# ---------------------------------------------------------
# 3. HELPER FUNCTIONS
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
    if override_flight: return int(raw_dist * 0.8), "✈️ Charted Flight"
    elif raw_dist > 500 and away in FLYING_CLUBS: return int(raw_dist * 0.8), "✈️ Comm. Flight"
    else: return int(raw_dist * 1.3), "🚌 Road Trip"

def get_h2h_stats(home, away):
    mask = ((df['Home_Team'] == home) & (df['Away_Team'] == away)) | \
           ((df['Home_Team'] == away) & (df['Away_Team'] == home))
    h2h = df[mask].tail(5).copy()
    if not h2h.empty and 'Home_Goals' in h2h.columns:
        h2h['Score'] = h2h['Home_Goals'].astype(str) + " - " + h2h['Away_Goals'].astype(str)
    return h2h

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

def get_venue_specific_stats(home, away):
    """
    Calculate Home Team stats specifically AT HOME
    and Away Team stats specifically AWAY.
    """
    # 1. Home Team at Home
    h_games = df[df['Home_Team'] == home]
    if not h_games.empty:
        h_scored = h_games['Home_Goals'].mean()
        h_conceded = h_games['Away_Goals'].mean()
    else:
        h_scored, h_conceded = 1.0, 0.5 # Default strong home

    # 2. Away Team Away
    a_games = df[df['Away_Team'] == away]
    if not a_games.empty:
        a_scored = a_games['Away_Goals'].mean()
        a_conceded = a_games['Home_Goals'].mean()
    else:
        a_scored, a_conceded = 0.5, 1.5 # Default weak away
        
    return h_scored, h_conceded, a_scored, a_conceded

# ---------------------------------------------------------
# 4. SIDEBAR (ADMIN & WAR ROOM)
# ---------------------------------------------------------
with st.sidebar:
    st.title("⚙️ Control Panel")
    with st.expander("🔒 Admin Access", expanded=True):
        password = st.text_input("Enter Password", type="password")
        if password == "npfl2025":
            st.success("Admin Active")
            st.file_uploader("Upload Matches (.txt)", type="txt")
    with st.expander("⚔️ War Room", expanded=False):
        st.caption("Simulation Mode:")
        sim_mode = st.checkbox("Enable Simulation")
        if sim_mode:
            sim_flight = st.checkbox("Force Away Flight?")
            sim_rest_penalty = st.slider("Fatigue Penalty", 0, 5, 0)
        else:
            sim_flight = False, 0

# ---------------------------------------------------------
# 5. MAIN UI
# ---------------------------------------------------------
st.title("🇳🇬 Naija Ball Analyst Pro")
if df is None: st.stop()

left_col, right_col = st.columns([1, 1.2])
unique_teams = sorted(df['Home_Team'].unique())

with left_col:
    st.subheader("Match Config")
    c1, c2 = st.columns(2)
    home = c1.selectbox("Home Team", unique_teams, index=0)
    away = c2.selectbox("Away Team", unique_teams, index=1)
    if home == away: st.stop()

    dist, travel_type = calculate_logistics(home, away, override_flight=sim_flight)
    h_form, h_rest, h_att, _, h_qual = get_team_profile(home, is_home=True)
    a_form, a_rest, _, a_def, a_qual = get_team_profile(away, is_home=False)
    
    # Sim Adjust
    if sim_mode: 
        h_rest = max(1, h_rest - sim_rest_penalty)
        a_rest = max(1, a_rest - sim_rest_penalty)

    m1, m2, m3 = st.columns(3)
    m1.metric("Distance", f"{dist} km", travel_type)
    m2.metric(f"{home} Tier", f"{h_qual}", f"Rest: {h_rest}d")
    m3.metric(f"{away} Tier", f"{a_qual}", f"Rest: {a_rest}d")
    
    if st.button("🚀 PREDICT MATCH", type="primary", use_container_width=True):
        input_data = pd.DataFrame([[h_form, a_form, h_rest, a_rest, h_att, a_def, dist, h_qual, a_qual]], 
            columns=['Home_Form_Pts', 'Away_Form_Pts', 'Home_Rest_Days', 'Away_Rest_Days', 'Home_Attack_L5', 'Away_Defense_L5', 'Travel_Distance_Km', 'Home_Quality', 'Away_Quality'])
        
        raw_pred = model.predict(input_data)[0]
        probs = model.predict_proba(input_data)[0]
        p_away, p_draw, p_home = probs[0], probs[1], probs[2]
        
        # PROBABILITY BAR
        w_home, w_draw, w_away = int(p_home*100), int(p_draw*100), int(p_away*100)
        if w_home+w_draw+w_away < 100: w_draw += (100-(w_home+w_draw+w_away))
        st.markdown(f"""
            <div class="prob-container">
                <div class="prob-home" style="width: {w_home}%">{home} {w_home}%</div>
                <div class="prob-draw" style="width: {w_draw}%">Draw {w_draw}%</div>
                <div class="prob-away" style="width: {w_away}%">{away} {w_away}%</div>
            </div>
        """, unsafe_allow_html=True)
        
        # COACH ADVICE
        winner = home if p_home > max(p_away, p_draw) else (away if p_away > max(p_home, p_draw) else "Draw")
        losing_team = away if winner == home else (home if winner == away else None)
        
        if losing_team:
            st.markdown(f"### 📋 Advice for {losing_team}")
            advice = []
            if losing_team == away and dist > 800: advice.append("⚠️ **Logistics:** High travel fatigue. Recommend arrival 48hrs prior.")
            if (losing_team == away and a_def > 1.5): advice.append("🛡️ **Tactics:** High goals conceded. Switch to 5-4-1.")
            if not advice: advice.append("Match is tight. Midfield control is key.")
            st.markdown(f"<div class='coach-tablet'>{'<br>'.join(advice)}</div>", unsafe_allow_html=True)
        else:
            st.info("Predicted Draw. Tight tactical battle expected.")

with right_col:
    # 1. HEAD TO HEAD (Context)
    st.subheader("⚔️ Head-to-Head")
    h2h_data = get_h2h_stats(home, away)
    if not h2h_data.empty:
        st.dataframe(h2h_data[['Date', 'Home_Team', 'Score', 'Away_Team', 'Outcome']], hide_index=True)
    else:
        st.caption("No recent history.")

    # 2. TACTICAL RADAR (Decision Making)
    st.subheader("📊 Tactical Matchup")
    
    # Normalize data for radar (0-5 scale roughly)
    categories = ['Attack Strength', 'Defense Solidity', 'Current Form', 'Rest Advantage']
    
    # Defense Solidity is inverse of Goals Conceded (Lower conceded = Higher Solidity)
    # We use 3 - conceded to flip it (assuming 3 is max reasonable goals)
    h_def_score = max(0, 3 - (1.0)) # Using model default 1.0 if not calculated specifically
    a_def_score = max(0, 3 - a_def)
    
    # Rest Score (cap at 7 days)
    h_rest_score = min(h_rest, 7) / 1.4 # Scale to ~5
    a_rest_score = min(a_rest, 7) / 1.4

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=[h_att*2, h_def_score*2, h_form/3, h_rest_score], # Scaling to make chart look full
        theta=categories, fill='toself', name=home, line_color='#28a745'
    ))
    fig.add_trace(go.Scatterpolar(
        r=[1.0*2, a_def_score*2, a_form/3, a_rest_score], # Mock away attack as 1.0 for now
        theta=categories, fill='toself', name=away, line_color='#dc3545'
    ))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 5])), showlegend=True, height=300, margin=dict(l=40, r=40, t=20, b=20))
    st.plotly_chart(fig, use_container_width=True)

    # 3. VENUE SPECIFICS (The Fortress Factor)
    st.subheader("🏟️ Venue Performance")
    h_s, h_c, a_s, a_c = get_venue_specific_stats(home, away)
    
    # Simple Bar Chart Comparison
    perf_data = pd.DataFrame({
        "Metric": ["Avg Goals Scored", "Avg Goals Conceded"],
        f"{home} (At Home)": [h_s, h_c],
        f"{away} (Away)": [a_s, a_c]
    })
    # Melt for Plotly
    perf_melt = perf_data.melt(id_vars="Metric", var_name="Team", value_name="Goals")
    
    fig2 = px.bar(perf_melt, x="Metric", y="Goals", color="Team", barmode="group", height=250, color_discrete_map={f"{home} (At Home)": "#28a745", f"{away} (Away)": "#dc3545"})
    st.plotly_chart(fig2, use_container_width=True)
    
    # GOAL EXPECTANCY
    total_xG = (h_s + a_c) / 2 + (a_s + h_c) / 2
    st.caption(f"⚽ Expected Total Goals: {total_xG:.1f}")

