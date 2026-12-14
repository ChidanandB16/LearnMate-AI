from app.services.llm_service import embed_text

def embed_documents(chunks):
    return [embed_text(chunk, "RETRIEVAL_DOCUMENT") for chunk in chunks]

def embed_query(question):
    return embed_text(question, "RETRIEVAL_QUERY")
