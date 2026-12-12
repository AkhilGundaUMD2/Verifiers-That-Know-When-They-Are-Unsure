"""Build the paper's BibTeX file from arXiv metadata, so no reference is typed from memory.

Input: a citations file with one reference per line,

    key  arxiv_id  [venue words ...]

for example

    angelopoulos2024crc  2208.02814  ICLR 2024

Lines starting with # are comments. The title, author list and year come
from the arXiv API (export.arxiv.org), queried in batches. A venue, when
given, makes the entry an @inproceedings with that booktitle; otherwise it
is an arXiv @misc. References that are not on arXiv (blog posts, IJCAI
papers, ...) go in a hand-written manual .bib file, which is appended as is.

The script also prints each arXiv title, so a reader can check that every
key points at the paper the text means (task Q2 in planning/execution-plan.md).

Usage:
    python make_bib.py --citations "reports/Final Paper/citations.txt" \
        --manual "reports/Final Paper/manual.bib" --output "reports/Final Paper/final_report.bib"
"""
import argparse
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

API = "https://export.arxiv.org/api/query"
ATOM = "{http://www.w3.org/2005/Atom}"
BATCH = 50


def parse_citations(text):
    """[(key, arxiv_id, venue or None)] from the citations file text."""
    entries = []
    for number, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2:
            raise ValueError(f"Line {number}: expected 'key arxiv_id [venue]', got {line!r}")
        entries.append((parts[0], parts[1], " ".join(parts[2:]) or None))
    keys = [k for k, _, _ in entries]
    duplicates = sorted({k for k in keys if keys.count(k) > 1})
    if duplicates:
        raise ValueError(f"Duplicate keys: {duplicates}")
    return entries


def parse_feed(xml_text):
    """{arxiv_id without version: {title, authors, year}} from an arXiv API Atom feed."""
    root = ET.fromstring(xml_text)
    papers = {}
    for entry in root.findall(f"{ATOM}entry"):
        raw_id = entry.findtext(f"{ATOM}id") or ""
        match = re.search(r"abs/(.+?)(v\d+)?$", raw_id)
        if not match:
            continue
        title = " ".join((entry.findtext(f"{ATOM}title") or "").split())
        authors = [" ".join((a.findtext(f"{ATOM}name") or "").split()) for a in entry.findall(f"{ATOM}author")]
        published = entry.findtext(f"{ATOM}published") or ""
        papers[match.group(1)] = {"title": title, "authors": authors, "year": published[:4]}
    return papers


def fetch(ids):
    """Query the arXiv API for ids in batches; returns parse_feed results merged."""
    papers = {}
    for start in range(0, len(ids), BATCH):
        chunk = ids[start:start + BATCH]
        query = urllib.parse.urlencode({"id_list": ",".join(chunk), "max_results": len(chunk)})
        with urllib.request.urlopen(f"{API}?{query}", timeout=60) as response:
            papers.update(parse_feed(response.read().decode("utf-8")))
        time.sleep(3)  # arXiv asks clients to wait 3 seconds between requests
    return papers


def escape(text):
    """Protect characters BibTeX/LaTeX treat specially; keep capitals in titles with braces."""
    text = text.replace("&", r"\&").replace("%", r"\%").replace("#", r"\#").replace("_", r"\_")
    return text


def split_venue(venue):
    """'ICLR 2024' -> ('ICLR', '2024'); a venue without a trailing year keeps year None."""
    match = re.fullmatch(r"(.*\S)\s+((?:19|20)\d\d)", venue or "")
    return (match.group(1), match.group(2)) if match else (venue, None)


def bib_entry(key, arxiv_id, venue, paper):
    """One BibTeX entry. A published paper takes its year from the venue, not the arXiv posting."""
    venue, venue_year = split_venue(venue)
    authors = " and ".join(escape(a) for a in paper["authors"])
    fields = [f"  title = {{{{{escape(paper['title'])}}}}}", f"  author = {{{authors}}}",
              f"  year = {{{venue_year or paper['year']}}}", f"  eprint = {{{arxiv_id}}}", "  archivePrefix = {arXiv}"]
    if venue:
        kind = "inproceedings"
        fields.insert(2, f"  booktitle = {{{escape(venue)}}}")
    else:
        kind = "misc"
        fields.insert(2, f"  howpublished = {{arXiv preprint arXiv:{arxiv_id}}}")
    return f"@{kind}{{{key},\n" + ",\n".join(fields) + "\n}\n"


def build(entries, papers):
    """BibTeX text for all entries; raises if any arXiv ID was not found."""
    missing = [arxiv_id for _, arxiv_id, _ in entries if arxiv_id not in papers]
    if missing:
        raise ValueError(f"arXiv IDs not found: {missing}")
    return "\n".join(bib_entry(k, i, v, papers[i]) for k, i, v in entries)


def main():
    parser = argparse.ArgumentParser(description="Build a .bib file from arXiv metadata.")
    parser.add_argument("--citations", required=True, type=Path)
    parser.add_argument("--manual", type=Path, help="Hand-written .bib entries appended unchanged")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    entries = parse_citations(args.citations.read_text(encoding="utf-8"))
    papers = fetch([i for _, i, _ in entries])
    text = "% Generated by make_bib.py from arXiv metadata. Do not edit; edit citations.txt.\n\n"
    text += build(entries, papers)
    if args.manual and args.manual.exists():
        text += "\n% ---- manual entries (not on arXiv) ----\n\n" + args.manual.read_text(encoding="utf-8")
    args.output.write_text(text, encoding="utf-8")
    for key, arxiv_id, _ in entries:
        paper = papers[arxiv_id]
        print(f"{key:32s} {arxiv_id:12s} {paper['authors'][0] if paper['authors'] else '?':22s} {paper['title'][:70]}")


if __name__ == "__main__":
    main()
