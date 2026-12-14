from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.rag_service import answer_question

router = APIRouter(tags=["tutor"])

class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    document_id: str = Field(min_length=1)

@router.post("/chat")
def chat(request: ChatRequest):
    try:
        return answer_question(request.document_id, request.question)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not generate answer: {str(exc)}")
