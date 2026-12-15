from io import BytesIO

from pypdf import PdfReader


def extract_pdf_pages(pdf_bytes: bytes):
    """Return (pages, page_count) where pages is [(page_number, text), ...].

    Only pages that carry selectable text are returned, and each one keeps its
    own number so every chunk downstream can cite the page it came from.
    pypdf extracts the text without a native PDF engine.
    """
    reader = PdfReader(BytesIO(pdf_bytes))
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        page_text = (page.extract_text() or "").strip()
        if page_text:
            pages.append((page_number, page_text))
    return pages, len(reader.pages)
