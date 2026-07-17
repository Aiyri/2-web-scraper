"""
Job Listings Scraper
Collects job listings from a page (HTML) and saves them to SQLite,
avoiding duplicates on repeated runs.

Usage:
    python scraper.py --url https://example.com/jobs --db jobs.db

The module is split so parse_html() can be tested without any real
network requests (tests use a stored HTML fixture, not a live site).
"""
import argparse
import sqlite3
from dataclasses import dataclass
from pathlib import Path

import requests
from bs4 import BeautifulSoup


@dataclass
class JobListing:
    title: str
    company: str
    location: str
    url: str

    def unique_key(self) -> str:
        """Key used for deduplicating job listings."""
        return f"{self.title}|{self.company}|{self.url}"


def fetch_html(url: str, timeout: int = 10) -> str:
    """Downloads the HTML of a page."""
    response = requests.get(url, timeout=timeout, headers={"User-Agent": "Mozilla/5.0"})
    response.raise_for_status()
    return response.text


def parse_html(html: str) -> list[JobListing]:
    """
    Extracts job listings from HTML.
    Expected structure (adapt the selectors to the target site):
        <div class="job-card">
            <h2 class="job-title">...</h2>
            <span class="job-company">...</span>
            <span class="job-location">...</span>
            <a class="job-link" href="...">
        </div>
    """
    soup = BeautifulSoup(html, "html.parser")
    listings = []

    for card in soup.select(".job-card"):
        title_el = card.select_one(".job-title")
        company_el = card.select_one(".job-company")
        location_el = card.select_one(".job-location")
        link_el = card.select_one(".job-link")

        if not (title_el and company_el and link_el):
            continue

        listings.append(
            JobListing(
                title=title_el.get_text(strip=True),
                company=company_el.get_text(strip=True),
                location=location_el.get_text(strip=True) if location_el else "not specified",
                url=link_el.get("href", ""),
            )
        )
    return listings


def init_db(db_path: Path) -> sqlite3.Connection:
    """Creates the jobs table if it doesn't already exist."""
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            location TEXT,
            url TEXT NOT NULL,
            unique_key TEXT UNIQUE NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def save_listings(conn: sqlite3.Connection, listings: list[JobListing]) -> int:
    """Saves listings to the database, skipping duplicates. Returns the count of new rows."""
    inserted = 0
    for listing in listings:
        try:
            conn.execute(
                "INSERT INTO jobs (title, company, location, url, unique_key) VALUES (?, ?, ?, ?, ?)",
                (listing.title, listing.company, listing.location, listing.url, listing.unique_key()),
            )
            inserted += 1
        except sqlite3.IntegrityError:
            continue  # already in the database
    conn.commit()
    return inserted


def main():
    parser = argparse.ArgumentParser(description="Job listings scraper")
    parser.add_argument("--url", required=True, help="URL of the job listings page")
    parser.add_argument("--db", default="jobs.db", help="Path to the SQLite file (default: jobs.db)")
    args = parser.parse_args()

    html = fetch_html(args.url)
    listings = parse_html(html)

    conn = init_db(Path(args.db))
    new_count = save_listings(conn, listings)
    conn.close()

    print(f"Listings found: {len(listings)}")
    print(f"New listings added to the database: {new_count}")


if __name__ == "__main__":
    main()
