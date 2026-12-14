import pymupdf

def extract_pdf_pages(pdf_bytes: bytes):
    """Return (pages, page_count) where pages is [(page_number, text), ...].

    Only pages that carry selectable text are returned, and each one keeps its
    own number so every chunk downstream can cite the page it came from.
    """
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    pages = []
    for page_number, page in enumerate(doc, start=1):
        page_text = page.get_text("text").strip()
        if page_text:
            pages.append((page_number, page_text))
    return pages, len(doc)
