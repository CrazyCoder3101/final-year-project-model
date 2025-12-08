import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
import joblib

FILE_NAME = 'npfl_master_model_data.csv'

def train_and_compare():
    print("⚔️  INITIATING MODEL ARENA: Random Forest vs. XGBoost...")
    
    try:
        df = pd.read_csv(FILE_NAME)
    except:
        print("❌ Data not found.")
        return

    features = [
        'Home_Form_Pts', 'Away_Form_Pts', 
        'Home_Rest_Days', 'Away_Rest_Days', 
        'Home_Attack_L5', 'Away_Defense_L5', 
        'Travel_Distance_Km',
        'Home_Quality', 'Away_Quality'
    ]
    target = 'Outcome'

    # ENCODING (XGBoost needs numbers for targets)
    le = LabelEncoder()
    df['Target_Code'] = le.fit_transform(df[target]) # 0=Away, 1=Draw, 2=Home (Check this!)
    
    split_index = int(len(df) * 0.85)
    train_df = df.iloc[:split_index]
    test_df = df.iloc[split_index:]
    
    X_train = train_df[features]
    y_train = train_df[target]
    y_train_code = train_df['Target_Code']
    
    X_test = test_df[features]
    y_test = test_df[target]
    y_test_code = test_df['Target_Code']

    # --- CONTENDER 1: RANDOM FOREST ---
    print("\n🌲 Training Random Forest...")
    rf_model = RandomForestClassifier(n_estimators=500, max_depth=10, random_state=42)
    rf_model.fit(X_train, y_train)
    rf_preds = rf_model.predict(X_test)
    rf_acc = accuracy_score(y_test, rf_preds)
    print(f"   👉 Random Forest Accuracy: {rf_acc:.2%}")

    # --- CONTENDER 2: XGBOOST ---
    print("\n🚀 Training XGBoost...")
    # XGBoost requires numeric labels (0, 1, 2)
    xgb_model = XGBClassifier(
        n_estimators=200, 
        learning_rate=0.05, 
        max_depth=5, 
        eval_metric='mlogloss',
        use_label_encoder=False
    )
    xgb_model.fit(X_train, y_train_code)
    xgb_preds_code = xgb_model.predict(X_test)
    # Convert back to strings for comparison
    xgb_preds = le.inverse_transform(xgb_preds_code)
    xgb_acc = accuracy_score(y_test, xgb_preds)
    print(f"   👉 XGBoost Accuracy:      {xgb_acc:.2%}")

    # --- THE VERDICT ---
    print("\n" + "="*50)
    if xgb_acc > rf_acc:
        print(f"🏆 WINNER: XGBoost ({xgb_acc:.2%})")
        print("   Saving XGBoost model as the new Brain...")
        
        # We need a wrapper to make XGBoost play nice with the App's expectation of string outputs
        # Or we update the App to handle codes. 
        # Easier strategy: Save the LabelEncoder too.
        joblib.dump(xgb_model, 'npfl_brain.pkl')
        joblib.dump(le, 'label_encoder.pkl')
        model_type = "XGB"
    else:
        print(f"🏆 WINNER: Random Forest ({rf_acc:.2%})")
        print("   Saving Random Forest model...")
        joblib.dump(rf_model, 'npfl_brain.pkl')
        model_type = "RF"
    print("="*50)
    
    return model_type

if __name__ == "__main__":
    train_and_compare()