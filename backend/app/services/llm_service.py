from google import genai
from google.genai import types
from app.core.config import settings

# One embed request per batch keeps uploads fast without hitting the API's batch limit.
EMBED_BATCH_SIZE = 100


def get_client():
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to backend/.env.")
    return genai.Client(api_key=settings.gemini_api_key)


def embed_texts(texts, task_type: str):
    """Embed many texts at once, in batches, and keep the input order."""
    client = get_client()
    texts = list(texts)
    vectors = []
    for start in range(0, len(texts), EMBED_BATCH_SIZE):
        batch = texts[start:start + EMBED_BATCH_SIZE]
        response = client.models.embed_content(
            model=settings.embedding_model,
            contents=batch,
            config=types.EmbedContentConfig(task_type=task_type, output_dimensionality=768),
        )
        vectors.extend(embedding.values for embedding in response.embeddings)
    return vectors


def embed_text(text: str, task_type: str):
    return embed_texts([text], task_type)[0]


def generate_text(prompt: str, json_output: bool = False):
    client = get_client()
    config = None
    if json_output:
        # Ask the model for bare JSON so the quiz and flashcard parsers get clean input.
        config = types.GenerateContentConfig(response_mime_type="application/json")
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=prompt,
        config=config,
    )
    return response.text or ""
