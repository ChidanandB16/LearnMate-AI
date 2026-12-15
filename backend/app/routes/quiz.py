from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.quiz_service import generate_quiz

router = APIRouter(tags=["quiz"])

class QuizRequest(BaseModel):
    document_id: str = Field(min_length=1, max_length=100)
    index_token: str | None = Field(default=None, max_length=3_000_000)
    number_of_questions: int = Field(default=5, ge=1, le=10)

@router.post("/quiz")
def create_quiz(request: QuizRequest):
    try:
        return {"questions": generate_quiz(request.document_id, request.number_of_questions, request.index_token)}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception:
        raise HTTPException(status_code=500, detail="Could not generate quiz.")
