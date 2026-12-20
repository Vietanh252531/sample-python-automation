import os
import sys
import unittest
import urllib.error

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from sample_python_automation.sources import FetchError, fetch_text, parse_html_records, parse_json_records


class FakeHeaders:
    def get_content_charset(self):
        return "utf-8"


class FakeResponse:
    headers = FakeHeaders()
    def __enter__(self): return self
    def __exit__(self, *exc): return False
    def read(self): return b'{"items": [{"name": "A", "price": 100}]}'


class SourcesTest(unittest.TestCase):
    def test_parse_json_variants(self):
        self.assertEqual(parse_json_records('[{"name":"A","price":1}]')[0]["name"], "A")
        self.assertEqual(parse_json_records('{"results":[{"name":"B","price":2}]}')[0]["name"], "B")

    def test_parse_html_data_attributes(self):
        records = parse_html_records('<article data-name="A" data-price="100"></article>')
        self.assertEqual(records, [{"name": "A", "price": "100"}])

    def test_fetch_retries_then_succeeds(self):
        attempts = {"count": 0}
        def opener(request, timeout):
            attempts["count"] += 1
            if attempts["count"] < 3:
                raise urllib.error.URLError("temporary")
            return FakeResponse()
        text = fetch_text("https://example.test/api", opener=opener, sleep=lambda _: None)
        self.assertIn('"items"', text)
        self.assertEqual(attempts["count"], 3)

    def test_fetch_raises_after_retries(self):
        def opener(request, timeout):
            raise urllib.error.URLError("down")
        with self.assertRaises(FetchError):
            fetch_text("https://example.test/api", retries=2, opener=opener, sleep=lambda _: None)


if __name__ == "__main__":
    unittest.main()
