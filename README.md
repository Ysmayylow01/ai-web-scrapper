# AI-WebScraper-Fullstack

Small fullstack project: Flask backend + HTML/CSS/JS frontend to scrape web pages.
Supports JavaScript-rendered pages via Selenium and optional OpenAI text cleaning.

## Setup
1. Create virtualenv:
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate

2. Install requirements:
   pip install -r requirements.txt

3. (Optional) Set OpenAI API key:
   export OPENAI_API_KEY="YOUR_KEY"  # Windows PowerShell: $env:OPENAI_API_KEY="..."

4. Run:
   python app.py

5. Open http://127.0.0.1:5000/

## Notes
- For JS-rendered pages, check the "JavaScript-rendered" checkbox in the UI.
- Respect robots.txt and site ToS when scraping.
- For production or heavy workloads, use job queue (Celery), Docker, and proper rate-limiting.
