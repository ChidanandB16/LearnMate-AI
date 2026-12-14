from app.services.llm_service import embed_texts

def embed_documents(chunks):
    if not chunks:
        return []
    return embed_texts(chunks, "RETRIEVAL_DOCUMENT")

def embed_query(question):
    return embed_texts([question], "RETRIEVAL_QUERY")[0]
