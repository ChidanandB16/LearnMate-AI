def chunk_text(text: str, chunk_size: int = 1200, overlap: int = 180):
    text = " ".join(text.split())
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = max(0, end - overlap)
    return chunks


def chunk_pages(pages, chunk_size: int = 1200, overlap: int = 180):
    """Chunk page by page so each chunk keeps the page number it came from."""
    records = []
    for page_number, page_text in pages:
        for piece in chunk_text(page_text, chunk_size, overlap):
            records.append({"text": piece, "page": page_number})
    return records
