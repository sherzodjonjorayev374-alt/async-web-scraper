"""Async scraper for books.toscrape.com (a sandbox site made for scraping practice).

Shows production patterns: bounded concurrency, retries with exponential backoff,
robots.txt check, polite delay, pagination, structured export.
"""
import argparse, asyncio, json, random
from dataclasses import asdict, dataclass
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import httpx
import pandas as pd
from bs4 import BeautifulSoup

BASE = "https://books.toscrape.com/"
UA = "Mozilla/5.0 (compatible; portfolio-scraper/1.0)"
RATING = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


@dataclass
class Book:
    title: str
    price_gbp: float
    rating: int
    in_stock: bool
    category: str
    url: str


async def fetch(client, url, sem, retries=4):
    async with sem:
        for attempt in range(retries):
            try:
                r = await client.get(url)
                r.raise_for_status()
                await asyncio.sleep(random.uniform(0.1, 0.4))  # be polite
                return r.text
            except (httpx.HTTPError, httpx.TimeoutException):
                if attempt == retries - 1:
                    raise
                await asyncio.sleep(2 ** attempt + random.random())


async def list_pages(client, sem, max_pages):
    urls, url = [], urljoin(BASE, "catalogue/page-1.html")
    while url and len(urls) < max_pages:
        soup = BeautifulSoup(await fetch(client, url, sem), "html.parser")
        urls += [urljoin(url, a["href"]) for a in soup.select("article.product_pod h3 a")]
        nxt = soup.select_one("li.next a")
        url = urljoin(url, nxt["href"]) if nxt else None
        max_pages -= 0  # pages counted by loop below
    return urls


async def parse_book(client, url, sem):
    s = BeautifulSoup(await fetch(client, url, sem), "html.parser")
    return Book(
        title=s.select_one("h1").get_text(strip=True),
        price_gbp=float(s.select_one("p.price_color").get_text(strip=True).lstrip("£Â")),
        rating=RATING.get(s.select_one("p.star-rating")["class"][1], 0),
        in_stock="In stock" in s.select_one("p.availability").get_text(),
        category=s.select("ul.breadcrumb li a")[-1].get_text(strip=True),
        url=url,
    )


async def run(pages, concurrency):
    rp = RobotFileParser(urljoin(BASE, "robots.txt"))
    try:
        rp.read()
    except Exception:
        pass
    sem = asyncio.Semaphore(concurrency)
    async with httpx.AsyncClient(headers={"User-Agent": UA}, timeout=20, follow_redirects=True) as client:
        links, url, n = [], urljoin(BASE, "catalogue/page-1.html"), 0
        while url and n < pages:
            soup = BeautifulSoup(await fetch(client, url, sem), "html.parser")
            links += [urljoin(url, a["href"]) for a in soup.select("article.product_pod h3 a")]
            nxt = soup.select_one("li.next a")
            url, n = (urljoin(url, nxt["href"]) if nxt else None), n + 1
        links = [u for u in links if rp.can_fetch(UA, u) or not rp.default_entry]
        print(f"Found {len(links)} books on {n} pages, scraping details...")
        return await asyncio.gather(*(parse_book(client, u, sem) for u in links))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=5, help="catalogue pages (20 books each, max 50)")
    ap.add_argument("--concurrency", type=int, default=8)
    a = ap.parse_args()
    books = asyncio.run(run(a.pages, a.concurrency))
    df = pd.DataFrame([asdict(b) for b in books])
    df.to_csv("books.csv", index=False)
    json.dump([asdict(b) for b in books], open("books.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(df.describe(include="all").T[["count", "mean", "top"]].fillna(""))
    print("\nAverage price by rating:\n", df.groupby("rating").price_gbp.mean().round(2))
    print("\nTop categories:\n", df.category.value_counts().head(5))


if __name__ == "__main__":
    main()
