import pandas as pd
import time
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from io import StringIO

# THE GOLDEN URL
URL = "https://www.worldfootball.net/competition/co1119/nigeria-professional-league/se78161/2024-2025/all-matches/"

def scrape_golden_ticket():
    print("🚀 Launching Edge for the Golden Ticket...")
    
    options = Options()
    # options.add_argument("--headless") # Commented out so you can see it work
    
    try:
        # 1. OPEN BROWSER
        driver = webdriver.Edge(service=Service(EdgeChromiumDriverManager().install()), options=options)
        driver.get(URL)
        
        print("   ⏳ Waiting for page to load...")
        time.sleep(10) # Give it plenty of time
        
        # 2. GRAB HTML DIRECTLY FROM BROWSER
        # This bypasses the 403 Forbidden error because the browser already solved it
        html = driver.page_source
        
        print("   ✅ Page loaded. Parsing tables...")
        
        # 3. USE PANDAS TO FIND THE TABLE
        # wrap html in StringIO to avoid warnings
        dfs = pd.read_html(StringIO(html))
        
        match_df = None
        
        # Find the big table (usually the one with > 100 rows)
        for df in dfs:
            if len(df) > 50:
                match_df = df
                break
        
        if match_df is None:
            print("   ❌ No large table found. The page might not have loaded correctly.")
            return

        print(f"   found raw table with {len(match_df)} rows. Cleaning...")

        # 4. CLEAN THE DATA
        # WorldFootball 'All Matches' table usually has columns:
        # Date | Time | Home | - | Away | Score | ...
        
        # Rename columns (assuming standard layout)
        # We grab columns by index to be safe
        # Col 0 = Date, Col 2 = Home, Col 4 = Away, Col 5 = Score
        
        clean_df = match_df.iloc[:, [0, 2, 4, 5]].copy()
        clean_df.columns = ['Date', 'Home_Team', 'Away_Team', 'Score']
        
        # FIX DATES (Forward Fill)
        # If Date is NaN (empty), fill it with the date from the row above
        clean_df['Date'] = clean_df['Date'].ffill()
        
        # FILTER VALID ROWS
        # We only want rows where 'Score' looks like "1:0" or "2:2"
        # WorldFootball uses colon ":" for scores
        clean_df = clean_df[clean_df['Score'].str.contains(':', na=False)]
        
        # PARSE SCORES
        # Remove extra info like "(1:0)"
        clean_df['Score'] = clean_df['Score'].str.split(" ").str[0]
        
        # Split into Home/Away Goals
        clean_df[['Home_Goals', 'Away_Goals']] = clean_df['Score'].str.split(':', expand=True).astype(int)
        
        # DETERMINE OUTCOME
        def get_outcome(row):
            if row['Home_Goals'] > row['Away_Goals']: return 'Home Win'
            elif row['Away_Goals'] > row['Home_Goals']: return 'Away Win'
            return 'Draw'

        clean_df['Outcome'] = clean_df.apply(get_outcome, axis=1)
        
        # CLEAN TEAM NAMES
        clean_df['Home_Team'] = clean_df['Home_Team'].str.replace(' FC', '').str.strip()
        clean_df['Away_Team'] = clean_df['Away_Team'].str.replace(' FC', '').str.strip()
        
        # Drop the raw Score column and reorder
        final_df = clean_df[['Date', 'Home_Team', 'Away_Team', 'Home_Goals', 'Away_Goals', 'Outcome']]
        
        # Save
        output = 'npfl_chronological_data.csv'
        final_df.to_csv(output, index=False)
        
        print("\n" + "="*50)
        print(f"🎉 JACKPOT! Scraped {len(final_df)} matches to '{output}'")
        print("="*50)
        print(final_df.head())

    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        try:
            driver.quit()
        except: pass

if __name__ == "__main__":
    scrape_golden_ticket()