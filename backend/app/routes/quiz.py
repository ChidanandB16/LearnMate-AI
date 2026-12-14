from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.quiz_service import generate_quiz

router = APIRouter(tags=["quiz"])

class QuizRequest(BaseModel):
    document_id: str = Field(min_length=1)
    number_of_questions: int = Field(default=5, ge=1, le=10)

@router.post("/quiz")
def create_quiz(request: QuizRequest):
    try:
        return {"questions": generate_quiz(request.document_id, request.number_of_questions)}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not generate quiz: {str(exc)}")
