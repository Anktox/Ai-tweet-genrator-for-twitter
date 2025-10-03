### Twitter Post Comment Generator

Generate 20 diverse, high-quality Twitter/X replies for any tweet. The tool uses Exa to gather relevant Twitter context and Google Gemini to generate smart, engaging responses. It includes a simple GUI for input and a beautiful results window with per-reply copy buttons.

### Features

- Data enrichment with Exa
  - Focused on `twitter.com` and `x.com` to prioritize Twitter-native context
  - Pulls titles and snippets for the most relevant results
  - Graceful fallback: if Exa fails or returns nothing, the bot still generates comments using only your tweet

- Smart Gemini generation
  - Official Google Gemini SDK (`google-genai`)
  - Sequential API key fallback: uses your first key and only rotates if rate-limited or quota-exceeded
  - Preserves mentions and hashtags: detects `@mentions` and `#hashtags` in your tweet and instructs Gemini to keep them in replies
  - Balanced diversity: varied tones and lengths across 20 replies

- Friendly GUI workflow
  - Input dialog to paste your full, multi-line tweet
  - Results window shows all replies in scrollable cards
  - Each reply includes a “Copy” button for one-click copying (no popups)
  - Close button at the top right of the results window

- Robust error handling
  - Exa failure does not block generation
  - Gemini rate limits or quota errors are auto-retried using the next key
  - Clear console messages for what’s happening

- Privacy-first, production-ready
  - No secrets in code or batch files
  - `.env` support with `python-dotenv`
  - `.gitignore` includes `.env`, caches, logs, and editor files

### How It Works

1. You run the bot via `run.bat` (Windows).
2. A dialog opens where you paste your full tweet (multi-line supported).
3. The app:
   - Searches Exa for relevant Twitter/X context (when available).
   - Extracts mentions and hashtags from your tweet and instructs Gemini to respect them.
   - Generates 20 diverse comments with Gemini.
4. Results appear in a dedicated window with:
   - Each reply in its own card
   - A copy button per reply
   - A top-right Close button

### Quick Start (Windows)

- Install and run
  - Double-click `run.bat`
  - On first run, it installs dependencies from `requirements.txt`
  - A dialog will open for your tweet
  - After generation, a results window appears with copy buttons

- Manual alternative
  - `pip install -r requirements.txt`
  - `python tweet_comment_generator.py`

### API Keys (Secure Setup)

The script uses the following APIs:
- Exa API: For web search and data collection
- Google Gemini API: For comment generation (supports multiple keys for fallback)

Do not hardcode keys in code or batch files. Instead, create a `.env` (not committed) from `env_template.txt`:

```
GOOGLE_API_KEYS=key1,key2,key3
EXA_API_KEY=your_exa_key
```

The app loads these automatically via `python-dotenv`.

### Requirements

- Python 3.7+
- requests
- exa-py (official Exa SDK)
- google-genai (official Gemini SDK)
- python-dotenv
- pyperclip

### Security

- Never commit `.env` or any secrets.
- Use `env_template.txt` as a reference and create your own `.env` locally.
- `.env` is ignored via `.gitignore`.

### Design Details

- Exa focus: include_domains set to `["twitter.com", "x.com"]`
- Fallback behavior: if Exa returns empty, generation proceeds using only your tweet
- Gemini keys: tries first key; on HTTP 429/403 or related errors, automatically switches to the next
- Mentions/hashtags: extracted via regex and passed as explicit instructions to Gemini
- Output formatting: 20 replies parsed and displayed in a GUI with per-reply copy buttons
