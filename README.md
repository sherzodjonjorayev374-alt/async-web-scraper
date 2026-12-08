<h1 align="center">🕷️ Async Web Scraper</h1>
<p align="center">
  <img src="https://img.shields.io/badge/httpx-async-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/BeautifulSoup-4-59666C?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white"/>
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge"/>
</p>

<p align="center">A clean template for collecting web data responsibly — demonstrated on <a href="https://books.toscrape.com">books.toscrape.com</a>, a sandbox built for scraping practice.</p>

## ✨ Engineering highlights
- ⚡ `asyncio` + `httpx` with a **semaphore** to cap concurrent requests
- 🔁 **Retries** with exponential backoff + jitter
- 🤝 **Polite**: random delays, custom User-Agent, `robots.txt` check
- 📄 Follows pagination automatically
- 🧱 Typed `dataclass` records → **CSV + JSON** export
- 📊 Quick pandas analysis (price by rating, top categories)

## 🚀 Usage
```bash
pip install -r requirements.txt
python scraper.py --pages 10 --concurrency 8
```
Output: `books.csv`, `books.json` and a summary in the terminal.

> Always respect a website's terms of service and robots.txt when adapting this to other sites.

## 📄 License
MIT © Sherzodjon Jorayev
