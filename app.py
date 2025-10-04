# app.py
import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="🧠 AI News Agent Dashboard", layout="wide")
st.title("🗞️ AI News Agent Dashboard")
st.caption("Automatically fetched and summarized news articles.")

DB_PATH = "news_agent.db"

def parse_published(published_at: str) -> str:
    """
    Try to parse ISO timestamp (like 2025-10-05T12:34:56Z) to a readable form.
    If parsing fails, return the original string or 'Unknown'.
    """
    if not published_at:
        return "Unknown"
    try:
        # handle trailing 'Z' by converting to +00:00
        s = published_at.strip()
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        dt = datetime.fromisoformat(s)
        # format as: 05 Oct 2025, 12:34 UTC (show timezone if present)
        tz = "UTC" if dt.utcoffset() is not None else ""
        return dt.strftime("%d %b %Y, %H:%M") + (f" {tz}" if tz else "")
    except Exception:
        # fallback: try to show up-to date portion only
        try:
            return published_at.split("T")[0]
        except Exception:
            return published_at or "Unknown"

def load_data(db_path=DB_PATH):
    if not os.path.exists(db_path):
        return pd.DataFrame()
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query("SELECT * FROM articles ORDER BY inserted_at DESC", conn)
    conn.close()
    return df

# Debug info (useful if DB is not found)
st.sidebar.header("Debug / Info")
st.sidebar.write("Current folder:", os.getcwd())
st.sidebar.write("Database exists:", os.path.exists(DB_PATH))

data = load_data()

if data.empty:
    st.warning("No articles found. Run `python agent.py` to collect news.")
else:
    # Sidebar filters
    with st.sidebar:
        st.header("🔍 Filters")
        dates = sorted({row[:10] for row in data["inserted_at"].dropna().astype(str)})
        selected_date = st.selectbox("Select date", ["All"] + dates)
        search_term = st.text_input("Search keyword")

    # Apply filters
    df = data.copy()
    if selected_date != "All":
        df = df[df["inserted_at"].str.startswith(selected_date)]
    if search_term:
        df = df[df["summary"].str.contains(search_term, case=False, na=False) |
                df["title"].str.contains(search_term, case=False, na=False)]

    st.success(f"Found {len(df)} articles")

    # Display each article
    for _, row in df.iterrows():
        site = row.get("site") or ""
        published_raw = row.get("published_at") or ""
        published = parse_published(published_raw)
        title = row.get("title") or "(Untitled)"
        url = row.get("url") or ""
        summary = row.get("summary") or ""

        header = f"📰 {title}  "
        # small metadata line
        meta = f"{site}"
        if published and published != "Unknown":
            meta += f" — {published}"

        with st.expander(header):
            # top row: metadata + link
            cols = st.columns([6, 1])
            with cols[0]:
                st.markdown(f"**Source:** {meta}")
            with cols[1]:
                if url:
                    st.markdown(f"[Open ▶]({url})")
            st.write(summary)
            st.caption(f"Added to DB: {row.get('inserted_at')}")
