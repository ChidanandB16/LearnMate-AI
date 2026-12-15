"""Cosine-similarity vector store written in plain Python.

One JSON index per uploaded document: chunk text, the page it came from and the
embedding for that chunk. Retrieval ranks chunks by cosine similarity, which is
the normalized dot product, without an external vector database.

Locally the index lives on disk. On Vercel, the browser tab carries a signed
index between requests, so no particular function instance is required.
"""
import base64
import hashlib
import hmac
import json
import zlib
import math
import re
from pathlib import Path

from app.core.config import SERVERLESS, settings


def _safe_id(document_id: str) -> str:
    # Document ids are hex hashes, but keep the filename safe anyway.
    return re.sub(r"[^A-Za-z0-9_-]", "_", document_id)[:80]


def _index_file(document_id: str) -> Path:
    return Path(settings.index_path) / f"{_safe_id(document_id)}.json"


def _normalised(vector):
    norm = math.sqrt(sum(value * value for value in vector)) or 1.0
    return [value / norm for value in vector]


def add_chunks(document_id, records, embeddings, filename):
    """Replace any previous index for this document, then write the new one."""
    payload = {
        "document_id": document_id,
        "filename": filename,
        "chunks": [
            {
                "text": record["text"],
                "page": int(record.get("page") or 0),
                "chunk": index,
                "embedding": _normalised([float(value) for value in embeddings[index]]),
            }
            for index, record in enumerate(records)
        ],
    }
    if SERVERLESS:
        return _encode_index(payload)
    path = _index_file(document_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def _encode_index(payload):
    compact = zlib.compress(json.dumps(payload, separators=(",", ":")).encode())
    encoded = base64.urlsafe_b64encode(compact).decode("ascii")
    return f"{encoded}.{_signature(encoded)}"


def _signature(encoded):
    return hmac.new(settings.gemini_api_key.encode(),
                    b"learnmate-index-v1:" + encoded.encode(), hashlib.sha256).hexdigest()


def load_index(document_id, token=None):
    if SERVERLESS:
        if not token:
            return None
        encoded, _, sig = token.partition(".")
        if len(sig) != 64 or not hmac.compare_digest(_signature(encoded), sig):
            return None
        payload = json.loads(zlib.decompress(base64.urlsafe_b64decode(encoded)))
        return payload if payload["document_id"] == document_id else None
    path = _index_file(document_id)
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def search_chunks(document_id, payload, query_embedding, limit=5):
    query = _normalised([float(value) for value in query_embedding])
    filename = payload.get("filename", "Uploaded PDF")

    matches = []
    for chunk in payload.get("chunks", []):
        embedding = chunk.get("embedding") or []
        similarity = sum(left * right for left, right in zip(query, embedding))
        matches.append({
            "text": chunk["text"],
            "metadata": {
                "document_id": document_id,
                "filename": filename,
                "chunk": chunk.get("chunk", 0),
                "page": chunk.get("page", 0),
            },
            "distance": round(1.0 - similarity, 6),
        })

    matches.sort(key=lambda item: item["distance"])
    return matches[:limit]
