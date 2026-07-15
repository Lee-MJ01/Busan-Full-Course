import sqlite3

from fastapi import APIRouter, Depends

from app.database import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import handle_chat_request


router = APIRouter(
    prefix="/api/chat",
    tags=["chat"],
)


@router.post(
    "",
    response_model=ChatResponse,
    summary="여행 챗봇 (여행 일정 / 주변 관광지 / 근처 축제·행사 / 구단위 관광지 추천)",
)
def chat(
    request: ChatRequest,
    db: sqlite3.Connection = Depends(get_db),
) -> ChatResponse:
    return handle_chat_request(request, db)
