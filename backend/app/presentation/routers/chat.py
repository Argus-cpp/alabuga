from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.application.chat_use_case import ChatUseCase
from app.presentation.dependencies import get_chat_use_case

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=100)
    message: str = Field(..., min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    answer: str


@router.post("", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    use_case: ChatUseCase = Depends(get_chat_use_case),
):
    answer = await use_case.execute(payload.session_id, payload.message)
    return ChatResponse(answer=answer)