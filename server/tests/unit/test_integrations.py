import unittest

from src.core.exceptions import DocumentParseError
from src.core.settings import get_settings
from src.integrations.pdf_parser import extract_text_from_pdf, extract_text_from_pdf_bytes
from src.integrations.tavily_client import build_job_search_query, get_tavily_client
from src.schemas.job import JobSearchFilters


class TestIntegrations(unittest.TestCase):
    def test_extract_text_from_example_resume(self) -> None:
        settings = get_settings()
        sample_pdf = settings.STORAGE_DIR / "Example Pdf" / "Ritesh resume.pdf"
        if sample_pdf.exists():
            text = extract_text_from_pdf(sample_pdf)
            self.assertGreater(len(text), 100)

    def test_empty_pdf_bytes_raises_domain_error(self) -> None:
        with self.assertRaises(DocumentParseError):
            extract_text_from_pdf_bytes(b"", filename="empty.pdf")

    def test_build_job_search_query_with_filters(self) -> None:
        filters = JobSearchFilters(employment_type="internship", work_mode="remote", location="India")
        query = build_job_search_query("Gen AI Intern", filters)
        self.assertEqual(query, '"Gen AI Intern" internship remote India apply')

    def test_tavily_client_initializes(self) -> None:
        client = get_tavily_client(max_results=5)
        self.assertEqual(client.max_results, 5)


if __name__ == "__main__":
    unittest.main()
