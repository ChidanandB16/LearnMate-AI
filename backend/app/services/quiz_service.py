"""Structured study-content generation: practice quizzes and flashcards.

Both generators pull the most relevant chunks for a document, ask the model for
strict JSON, then validate the shape before anything reaches the frontend.
"""
import json
import re
from app.services.llm_service import generate_text
from app.services.rag_service import retrieve_context
from app.utils.prompts import flashcard_prompt, quiz_prompt

def _parse_json_array(raw: str):
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.I)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\[.*\]", cleaned, flags=re.S)
        if not match:
            raise RuntimeError("The AI returned invalid JSON. Please try again.")
        return json.loads(match.group(0))

def generate_quiz(document_id: str, count: int = 5, index_token=None):
    matches = retrieve_context(document_id, "important concepts, definitions and key facts", limit=8, index_token=index_token)
    context = "\n\n".join(item["text"] for item in matches)
    data = _parse_json_array(generate_text(quiz_prompt(context, count), json_output=True))
    if not isinstance(data, list):
        raise RuntimeError("The AI quiz response was not a list.")
    cleaned = []
    for item in data[:count]:
        if (
            isinstance(item, dict)
            and isinstance(item.get("question"), str)
            and isinstance(item.get("options"), list)
            and len(item["options"]) == 4
            and item.get("answer_index") in [0, 1, 2, 3]
        ):
            cleaned.append({
                "question": item["question"],
                "options": [str(option) for option in item["options"]],
                "answer_index": item["answer_index"],
                "explanation": str(item.get("explanation") or ""),
            })
    if not cleaned:
        raise RuntimeError("No valid quiz questions were generated.")
    return cleaned

def generate_flashcards(document_id: str, count: int = 8, index_token=None):
    matches = retrieve_context(document_id, "definitions, key terms, formulas and core ideas", limit=8, index_token=index_token)
    context = "\n\n".join(item["text"] for item in matches)
    data = _parse_json_array(generate_text(flashcard_prompt(context, count), json_output=True))
    if not isinstance(data, list):
        raise RuntimeError("The AI flashcard response was not a list.")
    cards = []
    for item in data[:count]:
        if isinstance(item, dict):
            front = str(item.get("front") or "").strip()
            back = str(item.get("back") or "").strip()
            if front and back:
                cards.append({"front": front, "back": back})
    if not cards:
        raise RuntimeError("No valid flashcards were generated.")
    return cards
