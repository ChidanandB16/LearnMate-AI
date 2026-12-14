from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.quiz_service import generate_flashcards

router = APIRouter(tags=["flashcards"])

class FlashcardRequest(BaseModel):
    document_id: str = Field(min_length=1)
    number_of_cards: int = Field(default=8, ge=1, le=20)

@router.post("/flashcards")
def create_flashcards(request: FlashcardRequest):
    try:
        return {"flashcards": generate_flashcards(request.document_id, request.number_of_cards)}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not generate flashcards: {str(exc)}")
