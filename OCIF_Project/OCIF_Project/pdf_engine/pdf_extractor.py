# pdf_engine/pdf_extractor.py
import re
from pathlib import Path

def extract_attachment_from_minimal_pdf(pdf_path: str, output_path: str):
    """
    Extracts the first /EmbeddedFile object from the minimal PDF created by pdf_embedder.py.
    """

    data = Path(pdf_path).read_bytes()

    # Find the EmbeddedFile object
    # Matches:
    # 5 0 obj
    # <<
    # /Type /EmbeddedFile
    # /Length 12345
    # >>
    # stream
    # ...bytes...
    # endstream
    pattern = re.compile(
        rb"<<\s*/Type\s*/EmbeddedFile\s*/Length\s+(\d+)\s*>>\s*stream\s",
        re.DOTALL
    )

    m = pattern.search(data)
    if not m:
        raise ValueError("no attachment found")

    length = int(m.group(1))  # Length value
    start = m.end()           # Start of stream data
    end = start + length      # End of binary block

    payload = data[start:end]
    Path(output_path).write_bytes(payload)
