import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# CONFIGURATION
FILE_NAME = 'npfl_training_data_v2.csv'

def train_with_geography():
    print(f"🌍 Loading {FILE_NAME}...")
    try:
        df = pd.read_csv(FILE_NAME)
    except FileNotFoundError:
        print(f"❌ Error: {FILE_NAME} not found. Run distance_calculator.py first.")
        return

    # 1. DEFINE FEATURES
    # UPDATED: We added 'Power_Diff'. 
    # This explicitly represents "Superior Strength/Tactics".
    # Negative Power_Diff means Away Team is stronger.
    features = [
        'Home_Attack', 'Home_Defense', 
        'Away_Attack', 'Away_Defense', 
        'Travel_Distance_Km', 
        'Power_Diff'
    ]
    target = 'Outcome'

    X = df[features]
    y = df[target]

    # 2. SPLIT DATA
    # Stratify ensures we keep the same % of Home Wins/Draws in train and test sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # 3. TRAIN RANDOM FOREST
    print("🧠 Training Random Forest with Geography + Power Data...")
    # n_estimators=200: More trees to handle the extra variable
    model = RandomForestClassifier(n_estimators=200, max_depth=5, random_state=42)
    model.fit(X_train, y_train)

    # 4. EVALUATE
    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)

    print("\n" + "="*40)
    print(f"📊 MODEL V2 ACCURACY: {acc:.2%}")
    print("="*40)
    
    # Check Feature Importance (Did Distance matter?)
    importances = pd.DataFrame({
        'Feature': features,
        'Importance': model.feature_importances_
    }).sort_values(by='Importance', ascending=False)
    
    print("\n🔍 WHAT MATTERS MOST TO THE MODEL?")
    print(importances)

    # 5. TEST SPECIFIC SCENARIO
    # Scenario: El-Kanemi (Strong Home) vs Ikorodu (Away)
    # BUT let's simulate a 'Superior Away Team' scenario.
    # Imagine Enyimba (Strong Away) traveling to Gombe (Weak Home).
    
    print("\n🧪 LAB TEST: 'Superior Strength' vs 'Extreme Distance'")
    print("   Scenario: A Strong Away Team travels 1,500km.")
    
    # Fake Stats for "Super Away Team": 
    # Home Attack (Weak) = 0.5, Away Attack (Strong) = 2.5
    # Power_Diff = (Weak Home) - (Strong Away) = Negative Number (-1.5)
    # Distance = 1500km
    
    # features order: [H_Att, H_Def, A_Att, A_Def, Dist, Power_Diff]
    sample_match = pd.DataFrame([[0.5, 2.0, 2.5, 0.5, 1500.0, -1.5]], columns=features)
    
    prediction = model.predict(sample_match)[0]
    probs = model.predict_proba(sample_match)[0]
    classes = model.classes_
    conf = dict(zip(classes, probs))
    
    print(f"   Travel: 1,500km")
    print(f"   Power Gap: Away is significantly stronger (-1.5)")
    print(f"   Prediction: {prediction}")
    print(f"   Confidence: {conf}")

if __name__ == "__main__":
    train_with_geography()