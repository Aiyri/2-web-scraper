# Job Listings Scraper

A job listings scraper: downloads a page's HTML, parses job cards with
BeautifulSoup, and saves them to SQLite, avoiding duplicates on repeated
runs (e.g. if run on a schedule).

## Installation

```bash
pip install requests beautifulsoup4
```

## Usage

```bash
python scraper.py --url https://example.com/jobs --db jobs.db
```

The selectors (`.job-card`, `.job-title`, etc.) in `parse_html()` need
to be adapted to the specific site — in a real portfolio project,
mentioning which site you targeted (LinkedIn, Indeed, a local job
board) adds a lot of credibility.

## Tests

```bash
pip install pytest
pytest -v
```

Tests use a stored HTML fixture (`SAMPLE_HTML`) instead of live
requests — this keeps tests fast and independent of site availability.

## What this project demonstrates

- HTML parsing with BeautifulSoup
- SQLite for storage with deduplication via a `UNIQUE` constraint
- Separation of fetch / parse / save — parsing is testable without
  network access
- Dataclasses for structured data
