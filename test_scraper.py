import sqlite3

from scraper import JobListing, parse_html, init_db, save_listings

SAMPLE_HTML = """
<html><body>
<div class="job-card">
    <h2 class="job-title">Python Developer</h2>
    <span class="job-company">Acme s.r.o.</span>
    <span class="job-location">Prague</span>
    <a class="job-link" href="https://example.com/jobs/1"></a>
</div>
<div class="job-card">
    <h2 class="job-title">Backend Engineer</h2>
    <span class="job-company">Beta Ltd</span>
    <a class="job-link" href="https://example.com/jobs/2"></a>
</div>
<div class="job-card">
    <!-- broken card without a title, should be ignored -->
    <span class="job-company">Broken Corp</span>
</div>
</body></html>
"""


def test_parse_html_extracts_valid_jobs():
    jobs = parse_html(SAMPLE_HTML)
    assert len(jobs) == 2
    assert jobs[0] == JobListing(
        title="Python Developer",
        company="Acme s.r.o.",
        location="Prague",
        url="https://example.com/jobs/1",
    )


def test_parse_html_handles_missing_location():
    jobs = parse_html(SAMPLE_HTML)
    assert jobs[1].location == "not specified"


def test_parse_html_skips_incomplete_cards():
    jobs = parse_html(SAMPLE_HTML)
    companies = [job.company for job in jobs]
    assert "Broken Corp" not in companies


def test_unique_key_differs_for_different_jobs():
    job1 = JobListing("Title A", "Company A", "Prague", "url-a")
    job2 = JobListing("Title B", "Company A", "Prague", "url-b")
    assert job1.unique_key() != job2.unique_key()


def test_save_listings_deduplicates(tmp_path):
    conn = init_db(tmp_path / "test.db")
    jobs = parse_html(SAMPLE_HTML)

    first_run = save_listings(conn, jobs)
    second_run = save_listings(conn, jobs)  # rerun with the same data

    assert first_run == 2
    assert second_run == 0  # duplicates are not added

    count = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
    assert count == 2
    conn.close()
