# storage.py
"""
storage.py
-----------
Handles local storage of summarized articles in SQLite.
"""

import sqlite3
import datetime as dt


class NewsDB:
    def __init__(self, path="news_agent.db"):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self._init()

    def _init(self):
        cur = self.conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY,
                url TEXT UNIQUE,
                site TEXT,
                title TEXT,
                summary TEXT,
                published_at TEXT,
                inserted_at TEXT
            )
        """)
        self.conn.commit()

    def insert_article(self, url, site, title, summary, published_at=None):
        now = dt.datetime.utcnow().isoformat()
        self.conn.execute(
            """
            INSERT OR IGNORE INTO articles
            (url, site, title, summary, published_at, inserted_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (url, site, title, summary, published_at, now),
        )
        self.conn.commit()

    def all_articles(self):
        return self.conn.execute(
            "SELECT * FROM articles ORDER BY inserted_at DESC"
        ).fetchall()

    def close(self):
        self.conn.close()
