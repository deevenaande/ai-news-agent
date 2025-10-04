# news_summarizer.py
"""
news_summarizer.py
- extract_text_from_url(url) -> str
- summarize_text(text) -> str
- fetch_headlines(api_key, topic, page_size=5) -> list of dicts (title,url,publishedAt)
- URL_RE to detect URLs

Requirements:
pip install requests beautifulsoup4 python-dotenv transformers
"""

import os
import re
import math
import time
from typing import List, Dict, Optional

from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup

# transformers import is deferred to inside functions to avoid startup cost if not used
load_dotenv()

# Regex to detect URLs
URL_RE = re.compile(r"^https?://", re.I)

# Default summarization model (change if you prefer smaller/faster model)
DEFAULT_MODEL = os.getenv("SUM_MODEL", "facebook/bart-large-cnn")

# Global cached pipeline
_SUMMARIZER = None


def _get_summarizer(model_name: str = DEFAULT_MODEL):
    """
    Lazily initialize and cache summarization pipeline.
    """
    global _SUMMARIZER
    if _SUMMARIZER is not None:
        return _SUMMARIZER

    try:
        from transformers import pipeline

        print(f"Loading summarizer model '{model_name}' (this may take a moment)...")
        # device_map not used here; will run on CPU by default. If you have GPU set env var TRANSFORMERS_DEVICE_MAP or use accelerate.
        _SUMMARIZER = pipeline("summarization", model=model_name, tokenizer=model_name)
        print("Summarizer ready.")
    except Exception as e:
        print("Error initializing summarizer:", e)
        raise
    return _SUMMARIZER


def extract_text_from_url(url: str, timeout: int = 12) -> str:
    """
    Best-effort extraction of article text from a URL.
    Returns a single string (may be empty if extraction fails).
    """
    headers = {"User-Agent": "Mozilla/5.0 (compatible; NewsAgent/1.0; +https://example.com/bot)"}
    try:
        r = requests.get(url, timeout=timeout, headers=headers)
        r.raise_for_status()
        html = r.text
        soup = BeautifulSoup(html, "html.parser")

        # Try common article containers (ordered by likelihood)
        selectors = [
            "article",
            "[itemprop='articleBody']",
            ".article-body, .article-content, .post-content, .entry-content, .story-body",
            "#article-body, #content, #main",
        ]

        for sel in selectors:
            node = soup.select_one(sel)
            if node:
                paragraphs = node.find_all(["p", "li"])
                text = " ".join(p.get_text(" ", strip=True) for p in paragraphs if p.get_text(strip=True))
                if len(text) > 200:
                    return _clean_text(text)

        # Fallback: gather all <p> tags
        paragraphs = soup.find_all("p")
        text = " ".join(p.get_text(" ", strip=True) for p in paragraphs if p.get_text(strip=True))
        return _clean_text(text)
    except Exception as e:
        # network errors, timeouts, parsing failures -> return empty string
        # print for debugging but don't crash agent
        print(f"⚠️ extract_text_from_url failed for {url}: {e}")
        return ""


def _clean_text(text: str) -> str:
    """
    Minimal cleanup: collapse whitespace and remove weird repeated newlines.
    """
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _chunk_text_by_words(text: str, chunk_size: int = 700) -> List[str]:
    """
    Split text into chunks of ~chunk_size words (last chunk may be shorter).
    """
    words = text.split()
    if not words:
        return []
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunks.append(" ".join(words[i : i + chunk_size]))
    return chunks


def summarize_text(text: str, model_name: str = DEFAULT_MODEL) -> str:
    """
    Summarize `text`. Handles short inputs, long inputs (by chunking),
    and automatically chooses min/max lengths based on input size.

    Returns a single combined summary string (may be empty if summarization fails).
    """
    text = (text or "").strip()
    if not text:
        return ""

    # For very short text, return a short echo/cleanup instead of calling the model
    words = text.split()
    if len(words) < 30:
        # just return the text trimmed (no need to summarize)
        return text if len(text) < 300 else " ".join(words[:60]) + "..."

    summ = _get_summarizer(model_name)

    # chunk large inputs to avoid token length errors
    chunk_size = 700  # words per chunk; tweak if your model supports larger inputs
    chunks = _chunk_text_by_words(text, chunk_size=chunk_size)

    chunk_summaries = []
    for i, chunk in enumerate(chunks):
        # dynamic lengths based on chunk size (words)
        input_words = len(chunk.split())
        # heuristics: want summary roughly 20–35% of chunk length (bounded)
        max_len = max(60, min(220, int(input_words * 0.35)))
        min_len = max(25, int(max_len * 0.35))

        try:
            # transformers returns a list of dicts
            out = summ(chunk, max_length=max_len, min_length=min_len, do_sample=False)
            if isinstance(out, list) and out:
                chunk_text = out[0].get("summary_text", "")
            elif isinstance(out, dict):
                chunk_text = out.get("summary_text", "")
            else:
                chunk_text = ""
            if chunk_text:
                chunk_summaries.append(chunk_text.strip())
            # friendly pause to avoid overloading model or API (if remote)
            time.sleep(0.1)
        except Exception as e:
            print(f"⚠️ summarization chunk failed (chunk {i}): {e}")
            # fallback: take first ~100 words of chunk
            words_fallback = chunk.split()[:100]
            chunk_summaries.append(" ".join(words_fallback) + "...")

    # If there was only one chunk, return its summary
    if not chunk_summaries:
        return ""

    if len(chunk_summaries) == 1:
        return chunk_summaries[0]

    # When multiple chunk summaries, summarize the concatenation to make it more coherent
    combined = " ".join(chunk_summaries)
    try:
        # second-pass summarization to compress the chunk summaries
        input_words = len(combined.split())
        max_len = max(100, min(300, int(input_words * 0.3)))
        min_len = max(40, int(max_len * 0.35))
        final = summ(combined, max_length=max_len, min_length=min_len, do_sample=False)
        if isinstance(final, list) and final:
            return final[0].get("summary_text", combined)
        elif isinstance(final, dict):
            return final.get("summary_text", combined)
        else:
            return combined
    except Exception as e:
        print("⚠️ final summarization failed:", e)
        return combined


# -------------------------
# NewsAPI helper (optional)
# -------------------------
def fetch_headlines(newsapi_key: str, topic: str, page_size: int = 5) -> List[Dict]:
    """
    Fetch articles from NewsAPI (v2 everything endpoint recommended for free keys).
    Returns a list of article dicts with keys: title, url, publishedAt
    """
    if not newsapi_key:
        return []

    url = "https://newsapi.org/v2/everything"  # everything works better on free plans
    params = {
        "q": topic,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": page_size,
        "apiKey": newsapi_key,
    }

    try:
        res = requests.get(url, params=params, timeout=10)
        res.raise_for_status()
        data = res.json()
        if data.get("status") != "ok":
            print("⚠️ NewsAPI not ok:", data)
            return []
        out = []
        for a in data.get("articles", []):
            out.append({"title": a.get("title"), "url": a.get("url"), "publishedAt": a.get("publishedAt")})
        return out
    except Exception as e:
        print("⚠️ fetch_headlines failed:", e)
        return []


# -------------------------
# Small CLI test helpers
# -------------------------
if __name__ == "__main__":
    # quick manual test: python news_summarizer.py "https://www.bbc.com/news/..."
    import sys
    if len(sys.argv) >= 2:
        test_url = sys.argv[1]
        print("URL:", test_url)
        txt = extract_text_from_url(test_url)
        print("Extracted length:", len(txt))
        if txt:
            s = summarize_text(txt)
            print("\nSUMMARY:\n", s)
    else:
        print("No URL provided. Usage: python news_summarizer.py <url>")

