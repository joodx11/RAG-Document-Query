#!/usr/bin/env python3
"""
Segment a PDF into chunks where each chunk starts at an Article heading and
ends immediately before the next Article.

Usage:
  venv\Scripts\python scripts/segment_pdf.py --pdf "path/to/file.pdf"

Output:
  Prints each chunk with a clear label: "Article N" followed by the content.
"""

import argparse
import re
import sys
from pathlib import Path

import PyPDF2


def extract_text_from_pdf(pdf_path: Path) -> str:
    """Extract text from PDF with basic cleaning.

    Mirrors the approach used in `backend/vector_store.py` but kept self-contained
    for CLI use.
    """
    try:
        texts = []
        with pdf_path.open('rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                try:
                    page_text = page.extract_text() or ""
                    page_text = clean_text(page_text)
                    if page_text:
                        texts.append(page_text)
                except Exception:
                    continue
        full = "\n".join(texts).strip()
        return full
    except Exception as e:
        raise RuntimeError(f"Failed to read PDF: {e}")


def clean_text(text: str) -> str:
    if not text:
        return ""
    # Collapse whitespace
    text = re.sub(r"\s+", " ", text)
    # Normalize paragraph breaks a little
    text = re.sub(r"\s*\n\s*", "\n", text)
    # Strip control chars
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", "", text)
    return text.strip()


def _arabic_indic_to_western_digits(num_str: str) -> str:
    """Convert Arabic-Indic digits (\u0660-\u0669) to Western 0-9."""
    translated = []
    for ch in num_str:
        code = ord(ch)
        if 0x0660 <= code <= 0x0669:  # Arabic-Indic digits
            translated.append(str(code - 0x0660))
        else:
            translated.append(ch)
    return "".join(translated)


def split_by_articles(text: str):
    """Split text into chunks by Article headings.

    Recognizes headings like:
      - Article 1
      - ARTICLE 2
      - Article I (roman numerals)

    Returns list of tuples: (label, content)
    """
    # Build a regex that captures both Arabic and Roman numerals after the word Article
    # Use multiline to find headings at line starts or after breaks; be robust to punctuation/colon
    # Support Arabic-Indic digits (\u0660-\u0669) and optional parentheses/colon
    article_pattern = re.compile(
        r"(?mi)\barticle\s*(?:\(\s*)?((?:[0-9]{1,3})|(?:[ivxlcdm]{1,8})|(?:[\u0660-\u0669]{1,4}))\s*(?:\)|:)?",
    )

    matches = list(article_pattern.finditer(text))
    if not matches:
        # If no headings found, return whole doc as a single chunk
        return [("Document", text.strip())] if text.strip() else []

    chunks = []
    for idx, m in enumerate(matches):
        start = m.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        raw_label_num = m.group(1)
        # Normalize roman numerals to upper and convert Arabic-Indic digits
        normalized_num = _arabic_indic_to_western_digits(raw_label_num)
        label_num = normalized_num.upper()
        label = f"Article {label_num}"
        content = text[start:end].strip()

        # If the content still includes the heading multiple times due to formatting,
        # ensure we begin at the heading occurrence.
        chunks.append((label, content))

    return chunks


def main():
    parser = argparse.ArgumentParser(description="Split a PDF into Article-based chunks")
    parser.add_argument("--pdf", required=True, help="Path to the PDF file")
    args = parser.parse_args()

    pdf_path = Path(args.pdf)
    if not pdf_path.exists():
        print(f"PDF not found: {pdf_path}", file=sys.stderr)
        sys.exit(1)

    text = extract_text_from_pdf(pdf_path)
    chunks = split_by_articles(text)

    if not chunks:
        print("No content found.")
        sys.exit(0)

    for i, (label, content) in enumerate(chunks, start=1):
        # If label contains roman numerals, keep as-is; otherwise, normalize to Arabic index if desired.
        print(f"=== {label} ===")
        print(content)
        print()


if __name__ == "__main__":
    main()


