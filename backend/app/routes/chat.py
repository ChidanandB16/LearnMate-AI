from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.rag_service import answer_question

router = APIRouter(tags=["tutor"])

class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    document_id: str = Field(min_length=1, max_length=100)
    index_token: str | None = Field(default=None, max_length=3_000_000)

@router.post("/chat")
def chat(request: ChatRequest):
    try:
        return answer_question(request.document_id, request.question, request.index_token)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception:
        raise HTTPException(status_code=500, detail="Could not generate answer.")
