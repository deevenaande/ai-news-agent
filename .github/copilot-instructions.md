# Copilot Instructions for `news-agent`

## Project Overview
This is a single-file Python project (`news_summarizer.py`) that fetches top news headlines from NewsAPI and summarizes them using a local HuggingFace Transformers pipeline (T5-small model). The output is a digest of headlines, summaries, and URLs printed to the console.

## Key Components
- **`fetch_headlines`**: Retrieves news articles from NewsAPI. Handles API key errors and rate limits explicitly.
- **`summarize_text`**: Uses HuggingFace's `pipeline` with T5-small for summarization. Prepends "summarize: " to input text as required by T5.
- **Main Routine**: Iterates over articles, selects the best available text (prefers description, then content, then title), summarizes, and prints results.

## Essential Workflows
- **Run the script**: `python news_summarizer.py`
- **API Key**: Set the `NEWSAPI_KEY` environment variable. If not set, the script uses a placeholder and will fail with an error.
- **Model Download**: The first run will download the T5-small model and tokenizer from HuggingFace. Requires internet access.

## Patterns & Conventions
- **Error Handling**: API errors (401, 429) are raised as exceptions with clear messages.
- **Summarization**: Output is trimmed to a maximum number of sentences using a simple split heuristic.
- **No external config**: All configuration is in-code or via environment variables.
- **No tests or build system**: There are no test files or build scripts. All logic is in `news_summarizer.py`.

## Integration Points
- **External APIs**: NewsAPI (requires API key)
- **Dependencies**: `requests`, `transformers` (install via `pip install requests transformers`)

## Example Usage
```powershell
$env:NEWSAPI_KEY = "your_actual_key"; python news_summarizer.py
```

## Extending/Modifying
- To change the summarization model, update the model name in the pipeline initialization.
- To adjust the number of headlines, change `page_size` in `main()`.
- To support other countries, modify the `country` parameter.

## File Reference
- `news_summarizer.py`: All logic is contained here.

---
If any section is unclear or missing, please provide feedback so instructions can be improved.
