import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

try:
    conn = psycopg2.connect(
        os.environ["DATABASE_URL"],
        sslmode="require"
    )
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM feed_items;")
    print("Connection OK. Row count:", cur.fetchone()[0])
    cur.close()
    conn.close()
except Exception as e:
    print("Failed:", e)
