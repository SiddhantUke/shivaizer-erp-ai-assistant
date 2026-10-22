from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.assistant.engine import answer_question
from app.deps import require_permission

router = APIRouter(prefix="/assistant", tags=["assistant"])


class AskRequest(BaseModel):
    question: str


@router.post("/ask")
def ask(
    payload: AskRequest,
    current_user: dict = Depends(require_permission("assistant.use")),
):
    return answer_question(payload.question, current_user)
