AI News Agent

An intelligent agent that automatically fetches, summarizes, and organizes the latest news across multiple topics using AI-powered text summarization.

Overview

The AI News Agent combines web scraping, natural language processing (NLP), and automation to provide concise summaries of trending news articles in real time.

It is built using:

Python

Hugging Face Transformers (for summarization)

SQLite (for storage)

Streamlit (for the interactive dashboard)

Features

Fetches the latest news on predefined topics such as technology, business, and world.

Extracts readable text content from articles automatically.

Summarizes text using transformer-based NLP models.

Stores results in a local SQLite database.

Displays the summaries in a Streamlit dashboard.

Can be extended with automation and scheduling for daily updates.

Project Structure
news-agent/
│
├── agent.py             # Main AI agent: fetches, summarizes, stores
├── app.py               # Streamlit dashboard (frontend)
├── news_summarizer.py   # Handles text extraction and summarization
├── storage.py           # Database logic (SQLite)
├── .env                 # Contains API keys (excluded from Git)
├── .gitignore           # Excludes sensitive and unnecessary files
└── news_agent.db        # Local SQLite database (auto-created)

Setup and Installation
1. Clone the repository
git clone https://github.com/<your-username>/ai-news-agent.git
cd ai-news-agent

2. Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate         # For Windows
# or
source venv/bin/activate      # For Mac/Linux

3. Install dependencies
pip install -r requirements.txt


(If you don’t have requirements.txt yet, run pip freeze > requirements.txt to generate one.)

4. Create a .env file in the project folder
NEWS_API_KEY=your_newsapi_key_here
SUM_MODEL=facebook/bart-large-cnn

5. Run the AI Agent
python agent.py

6. Launch the Dashboard
streamlit run app.py

How It Works

Fetches recent articles from NewsAPI based on selected topics.

Extracts the main text from each article using BeautifulSoup.

Summarizes the text using a pre-trained transformer model.

Saves the summaries, titles, and URLs to a local database.

Displays the results interactively in a Streamlit dashboard.

Example Output

When you run streamlit run app.py, you’ll see a dashboard listing:

Article title

Source website

Published date

AI-generated summary

Link to the full article

Future Improvements

Add sentiment analysis for each summary.

Multi-threaded summarization for faster performance.

Daily scheduled runs for automation.

Option to trigger the agent directly from the dashboard.

Author

Deevena Ande
GitHub: https://github.com/<deevenaande>

License

This project is open source and available under the MIT License
.