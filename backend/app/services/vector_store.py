import chromadb
from app.core.config import settings

_client = chromadb.PersistentClient(path=settings.chroma_path)

def _collection_name(document_id: str):
    # A separate collection per uploaded document keeps this MVP's retrieval scoped.
    safe_id = "".join(c if c.isalnum() or c in "-_" else "_" for c in document_id)[:50]
    return f"doc_{safe_id}"

def _collection(document_id: str):
    return _client.get_or_create_collection(name=_collection_name(document_id))

def add_chunks(document_id, records, embeddings, filename):
    """Replace any previous index for this document, then store the new chunks."""
    name = _collection_name(document_id)
    try:
        _client.delete_collection(name=name)
    except Exception:
        # Nothing indexed for this document yet, so there is nothing to replace.
        pass
    collection = _client.get_or_create_collection(name=name)
    ids = [f"{document_id}_{i}" for i in range(len(records))]
    documents = [record["text"] for record in records]
    metadatas = [
        {
            "document_id": document_id,
            "filename": filename,
            "chunk": i,
            "page": int(records[i].get("page") or 0),
        }
        for i in range(len(records))
    ]
    collection.upsert(ids=ids, documents=documents, embeddings=embeddings, metadatas=metadatas)

def search_chunks(document_id, query_embedding, limit=5):
    collection = _collection(document_id)
    if collection.count() == 0:
        return []
    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(limit, collection.count()),
        include=["documents", "metadatas", "distances"],
    )
    docs = result.get("documents", [[]])[0]
    metas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]
    return [
        {"text": doc, "metadata": meta, "distance": distance}
        for doc, meta, distance in zip(docs, metas, distances)
    ]
