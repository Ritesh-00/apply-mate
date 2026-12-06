import unittest

from src.utils.url_utils import compute_job_hash, normalize_job_url


class TestUrlUtils(unittest.TestCase):
    def test_strips_tracking_params_and_trailing_slash(self) -> None:
        url1 = "https://boards.greenhouse.io/acme/jobs/123/?utm_source=linkedin&gh_src=abc&jobId=99"
        url2 = "https://boards.greenhouse.io/acme/jobs/123?jobId=99&utm_medium=social"

        self.assertEqual(normalize_job_url(url1), "https://boards.greenhouse.io/acme/jobs/123?jobId=99")
        self.assertEqual(normalize_job_url(url1), normalize_job_url(url2))
        self.assertEqual(compute_job_hash(url1), compute_job_hash(url2))

    def test_fallback_hash_when_url_empty(self) -> None:
        h1 = compute_job_hash("", company_name="Acme Corp", job_title="AI Intern")
        h2 = compute_job_hash("   ", company_name="acme corp", job_title="ai intern")
        self.assertEqual(h1, h2)
        self.assertEqual(len(h1), 64)


if __name__ == "__main__":
    unittest.main()
