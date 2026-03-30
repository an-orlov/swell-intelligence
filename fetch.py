import os
import feedparser
import hashlib
import httpx
import psycopg2
import trafilatura
from datetime import datetime, timezone
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

FEEDS = {
    "Kyle Poyar": "https://kylepoyar.substack.com/feed",
    "Jaryd Herman": "https://www.howtheygrow.substack.com/feed/",
    "Lenny Rachitsky": "https://www.lennysnewsletter.substack.com/feed",
    "Elena Verna": "https://elenaverna.substack.com/feed",           
    "Casey Accidental": "https://caseyaccidental.substack.com/feed", 
    "Rex Woodbury": "https://digitalnative.substack.com/feed",       
    "Mario Gabriele": "https://thegeneralist.substack.com/feed",     
    "Andrew Chen": "https://andrewchen.com/feed/",                   
    "Kevin Indig": "https://www.kevin-indig.com/feed/",              
    "Dave Gerhardt": "https://davegerhardt.substack.com/feed",      
    "Sean Ellis": "https://seanellis.substack.com/feed",
    "The Social Juice": "https://thesocialjuice.substack.com/feed",
    "The Social Media Examiner": "https://www.socialmediaexaminer.com/feed/",
    "The Marketing Millennials": "https://themarketingmillennials.com/feed",
    "Ann Handley": "https://annhandley.com/feed/",
    "Seth Godin": "https://seths.blog/feed/atom",
    "Copyblogger": "https://copyblogger.com/feed",
    "Useinsider": "https://useinsider.com/feed",
    "Velocity Partners": "velocitypartners.com/feed",



}

def hash_url(url: str) -> str:
    return hashlib.sha256(url.encode()).hexdigest()

def fetch_full_text(url: str) -> Optional[str]:
    downloaded = trafilatura.fetch_url(url)
    if downloaded:
        return trafilatura.extract(downloaded)
    return None

def parse_and_store(feed_name: str, feed_url: str, conn):
    feed = feedparser.parse(feed_url)
    cursor = conn.cursor()
    inserted = 0

    for entry in feed.entries:
        url = entry.get("link", "")
        if not url:
            continue

        url_hash = hash_url(url)
        title = entry.get("title", "")
        description = entry.get("summary", "")
        published_at = None

        if hasattr(entry, "published_parsed") and entry.published_parsed:
            published_at = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)

        full_text = None
        if len(description) < 300:
            full_text = fetch_full_text(url)

        try:
            cursor.execute("""
                INSERT INTO feed_items
                    (feed_source, url, url_hash, title, description, full_text, published_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (url_hash) DO NOTHING
            """, (feed_name, url, url_hash, title, description, full_text, published_at))
            if cursor.rowcount > 0:
                inserted += 1
        except Exception as e:
            print(f"Insert error for {url}: {e}")

    conn.commit()
    cursor.close()
    print(f"{feed_name}: {inserted} new items")

def run_fetch_cycle():
    conn = psycopg2.connect(os.environ["DATABASE_URL"], sslmode="require")
    for name, url in FEEDS.items():
        if url is None:
            continue
        print(f"Fetching {name}...")
        parse_and_store(name, url, conn)
    conn.close()

if __name__ == "__main__":
    run_fetch_cycle()