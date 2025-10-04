# agent.py
"""
AI News Agent
-------------
Fetches fresh news from NewsAPI, extracts article text, summarizes it, and saves
results to a local SQLite database (news_agent.db).
"""

import os
import time
import requests
from urllib.parse import urlparse
from dotenv import load_dotenv

from news_summarizer import extract_text_from_url, summarize_text, fetch_headlines
from storage import NewsDB

# Load environment variables
load_dotenv()
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

# Topics to fetch
TOPICS = ["technology", "business", "world"]

# Initialize the database
db = NewsDB("news_agent.db")


def run_news_agent():
    print("\n🧠 Starting AI News Agent...\n")

    total_saved = 0

    for topic in TOPICS:
        print(f"🔍 Fetching news on '{topic}'...")

        # --- Fetch from NewsAPI (everything endpoint works for free keys) ---
        url = "https://newsapi.org/v2/everything"
        params = {
            "q": topic,
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": 5,
            "apiKey": NEWS_API_KEY,
        }

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            articles = data.get("articles", [])
        except Exception as e:
            print(f"⚠️ Error fetching news for '{topic}': {e}")
            continue

        if not articles:
            print(f"❌ No articles found for '{topic}'.\n")
            continue

        for art in articles:
            url = art.get("url")
            title = art.get("title") or "(no title)"
            published = art.get("publishedAt") or ""
            site = urlparse(url).netloc if url else "(unknown site)"

            if not url:
                continue

            print(f"\n➡️ Reading article: {url}")

            text = extract_text_from_url(url)
            if not text or len(text) < 100:
                print("⚠️ Skipped (no readable text)\n")
                continue

            print("✍️ Summarizing article...")
            try:
                summary = summarize_text(text)
            except Exception as e:
                print(f"⚠️ Summarization failed: {e}\n")
                continue

            # Save to DB
            try:
                db.insert_article(
                    url=url,
                    site=site,
                    title=title,
                    summary=summary,
                    published_at=published,
                )
                total_saved += 1
                print("✅ Saved summary to database.\n")
            except Exception as e:
                print(f"⚠️ DB insert failed: {e}\n")

            # Be polite
            time.sleep(1)

        print(f"✔️ Finished topic: {topic}\n")
        time.sleep(2)

    print(f"🎯 Done! Total summaries saved: {total_saved}\n")


if __name__ == "__main__":
    run_news_agent()
    db.close()