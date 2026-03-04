import requests
import pandas as pd
import sqlite3
from datetime import datetime

# --- CONFIGURATION ---
# 1. Double check your key at https://newsapi.org/account
# 2. Make sure there are no spaces around the key string
API_KEY = '120b0a4ab9d147048e4506d4e1ab02ba' 

def fetch_news(topic):
    # Using 'everything' to ensure we find results
    url = 'https://newsapi.org/v2/everything'
    
    params = {
        'q': topic,
        'language': 'en',
        'sortBy': 'publishedAt',
        'pageSize': 5,
        'apiKey': API_KEY
    }
    
    print(f"\n[Testing Connection] Reaching out for: {topic}...")
    
    try:
        response = requests.get(url, params=params)
        
        # This will catch 401 (Unauthorized) or 429 (Too many requests)
        if response.status_code != 200:
            error_data = response.json()
            print(f"❌ SERVER ERROR ({response.status_code}): {error_data.get('message')}")
            return []

        data = response.json()
        articles = data.get('articles', [])
        
        if not articles:
            print("❓ The API connected, but returned 0 results. Try a very broad word like 'Apple' or 'World'.")
            return []

        print(f"✅ Success! Found {len(articles)} articles.")
        return articles

    except Exception as e:
        print(f"❌ Connection Failed: Check your internet. Error: {e}")
        return []

def save_data(articles, topic):
    # Process into DataFrame
    df = pd.DataFrame([
        {'Title': a['title'], 'Source': a['source']['name'], 'Date': a['publishedAt']} 
        for a in articles
    ])
    
    # Objective: Deduplication
    df.drop_duplicates(subset=['Title'], inplace=True)

    # Objective: SQLite Storage
    conn = sqlite3.connect('news_data.db')
    df.to_sql('news', conn, if_exists='append', index=False)
    conn.close()

    # Objective: CSV Export
    filename = f"news_{topic}.csv"
    df.to_csv(filename, index=False)
    print(f"💾 Files Created: 'news_data.db' and '{filename}'")

if __name__ == "__main__":
    word = input("Enter a search term: ").strip()
    results = fetch_news(word)
    if results:
        save_data(results, word)