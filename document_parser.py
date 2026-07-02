"""
document_parser.py
------------------
Handles reading and extracting text from uploaded files.
Supports PDF, plain text (.txt), and CSV formats.
"""

import io
import pandas as pd
from PyPDF2 import PdfReader


def extract_text(uploaded_file):
    """
    Takes a Streamlit UploadedFile object, figures out the format,
    and returns the raw text content as a string.
    """
    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):
        return _read_pdf(uploaded_file)
    elif filename.endswith(".csv"):
        return _read_csv(uploaded_file)
    elif filename.endswith(".txt"):
        return _read_txt(uploaded_file)
    else:
        raise ValueError(f"Unsupported file type: {filename}")


def _read_pdf(file):
    """Extract text from all pages of a PDF."""
    reader = PdfReader(file)
    pages_text = []

    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text:
            pages_text.append(text)

    if not pages_text:
        return ""

    return "\n\n".join(pages_text)


def _read_txt(file):
    """Read a plain text file, handling common encodings."""
    raw_bytes = file.read()


    try:
        return raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return raw_bytes.decode("latin-1")


def _read_csv(file):
    """
    Read CSV into a dataframe and convert to a readable text block.
    We join all cells so the detector can scan through everything.
    """
    try:
        df = pd.read_csv(file)
    except Exception as e:
        raise ValueError(f"Could not parse CSV: {e}")


    lines = []
    lines.append(" | ".join(str(col) for col in df.columns))
    lines.append("-" * 40)

    for _, row in df.iterrows():
        line = " | ".join(str(val) for val in row.values)
        lines.append(line)

    return "\n".join(lines)
