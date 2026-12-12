"""Unit tests for make_bib (citations file parsing, arXiv feed parsing, BibTeX output). No network."""
import unittest

from make_bib import bib_entry, build, escape, parse_citations, parse_feed, split_venue

FEED = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/abs/2208.02814v4</id>
    <published>2022-08-04T17:59:59Z</published>
    <title>Conformal Risk
      Control</title>
    <author><name>Anastasios N. Angelopoulos</name></author>
    <author><name>Stephen Bates</name></author>
  </entry>
</feed>"""


class CitationTests(unittest.TestCase):
    def test_parse_citations_with_venue_comments_and_blank_lines(self):
        text = "# comment\n\ncrc 2208.02814 ICLR 2024\nltt 2110.01052\n"
        self.assertEqual(parse_citations(text), [("crc", "2208.02814", "ICLR 2024"), ("ltt", "2110.01052", None)])

    def test_parse_citations_rejects_duplicates_and_bad_lines(self):
        with self.assertRaises(ValueError):
            parse_citations("a 1\na 2\n")
        with self.assertRaises(ValueError):
            parse_citations("lonelykey\n")


class FeedTests(unittest.TestCase):
    def test_parse_feed_strips_version_and_whitespace(self):
        papers = parse_feed(FEED)
        self.assertEqual(papers["2208.02814"]["title"], "Conformal Risk Control")
        self.assertEqual(papers["2208.02814"]["authors"], ["Anastasios N. Angelopoulos", "Stephen Bates"])
        self.assertEqual(papers["2208.02814"]["year"], "2022")


class BibTests(unittest.TestCase):
    PAPER = {"title": "Conformal Risk Control", "authors": ["A. B", "C. D"], "year": "2022"}

    def test_entry_with_and_without_venue(self):
        with_venue = bib_entry("crc", "2208.02814", "ICLR 2024", self.PAPER)
        self.assertTrue(with_venue.startswith("@inproceedings{crc,"))
        self.assertIn("booktitle = {ICLR}", with_venue)
        self.assertIn("year = {2024}", with_venue)
        self.assertIn("author = {A. B and C. D}", with_venue)
        self.assertIn("title = {{Conformal Risk Control}}", with_venue)
        preprint = bib_entry("crc", "2208.02814", None, self.PAPER)
        self.assertTrue(preprint.startswith("@misc{crc,"))
        self.assertIn("arXiv preprint arXiv:2208.02814", preprint)

    def test_split_venue(self):
        self.assertEqual(split_venue("Findings of EMNLP 2024"), ("Findings of EMNLP", "2024"))
        self.assertEqual(split_venue("Biometrika"), ("Biometrika", None))
        self.assertEqual(split_venue(None), (None, None))

    def test_escape_special_characters(self):
        self.assertEqual(escape("R&D 50% #1 a_b"), r"R\&D 50\% \#1 a\_b")

    def test_build_fails_on_missing_ids(self):
        with self.assertRaises(ValueError):
            build([("x", "9999.99999", None)], {})


if __name__ == "__main__":
    unittest.main()
