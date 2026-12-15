import hashlib
import json
from app.core.config import SERVERLESS
from app.services.chunking import chunk_pages
from app.services.embedding_service import embed_documents, embed_query
from app.services.vector_store import add_chunks, load_index, search_chunks
from app.services.llm_service import generate_text
from app.utils.prompts import tutor_prompt

def index_document(filename: str, pages):
    """Chunk a parsed PDF page by page so every chunk keeps its page number."""
    document_id = hashlib.sha256(json.dumps([filename, pages]).encode()).hexdigest()
    records = chunk_pages(pages)
    if not records:
        raise ValueError("No readable text was found in the PDF.")
    if SERVERLESS and len(records) > 80:
        raise ValueError("The hosted demo supports up to 80 text chunks. Try a shorter PDF.")
    vectors = embed_documents([record["text"] for record in records])
    token = add_chunks(document_id, records, vectors, filename)
    return {"document_id": document_id, "chunks_indexed": len(records), "index_token": token}

def retrieve_context(document_id: str, query: str, limit: int = 5, index_token=None):
    payload = load_index(document_id, index_token)
    matches = search_chunks(document_id, payload, embed_query(query), limit=limit) if payload else []
    if not matches:
        raise ValueError("No indexed content found for this document. Upload it again.")
    return matches

def answer_question(document_id: str, question: str, index_token=None):
    matches = retrieve_context(document_id, question, limit=5, index_token=index_token)
    context_parts = []
    sources = []
    for i, item in enumerate(matches, start=1):
        page = item["metadata"].get("page")
        label = f"[Source {i} - page {page}]" if page else f"[Source {i}]"
        context_parts.append(f"{label} {item['text']}")
        sources.append({
            "source": i,
            "filename": item["metadata"].get("filename", "Uploaded PDF"),
            "page": page,
            "chunk": item["metadata"].get("chunk", 0),
        })
    context = "\n\n".join(context_parts)
    answer = generate_text(tutor_prompt(context, question))
    return {"answer": answer, "sources": sources}
