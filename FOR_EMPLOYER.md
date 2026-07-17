# Employer-facing description

## Short repo description (GitHub, ~350 chars)

A Python job listings scraper (requests + BeautifulSoup), storing
results in SQLite with automatic deduplication across runs. Layered
architecture (fetch/parse/save) designed for testability.

## Resume bullet point

- Built a job listings scraper in Python (`requests`, `BeautifulSoup4`,
  `sqlite3`) with automatic record deduplication via a unique key in
  the database — supports running the scraper on a schedule without
  creating duplicates
- Designed the module with a clean separation of concerns (HTML
  fetching / parsing / storage), enabling parsing logic to be unit
  tested without live network requests (5 unit tests)

## What to say in an interview

- Key engineering detail: deduplication via a SQLite `UNIQUE`
  constraint plus handling `IntegrityError` — a simple, reliable
  approach without extra application-level comparison logic
- Tests run against a stored HTML fixture, not a live site — explain
  this as a deliberate choice: tests are fast, stable, and don't
  depend on the target site being up or rate-limiting requests
- If asked about scraping ethics — mention that in a production
  version you'd check robots.txt and add delays between requests
  (rate limiting)
