from google import genai
from google.genai import types
from app.core.config import settings

def get_client():
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to backend/.env.")
    return genai.Client(api_key=settings.gemini_api_key)

def embed_text(text: str, task_type: str):
    client = get_client()
    response = client.models.embed_content(
        model=settings.embedding_model,
        contents=text,
        config=types.EmbedContentConfig(task_type=task_type, output_dimensionality=768),
    )
    return response.embeddings[0].values

def generate_text(prompt: str):
    client = get_client()
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=prompt,
    )
    return response.text or ""
