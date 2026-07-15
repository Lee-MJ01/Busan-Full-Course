import sqlite3

from fastapi import (
    APIRouter,
    Depends,
)

from app.database import get_db

from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
)

from app.services.chat_service import ChatService


router = APIRouter(
    prefix="/api/chat",
    tags=["chat"],
)


@router.post(
    "",
    response_model=ChatResponse,
    summary="AI 여행 추천"
)
def chat(
    request: ChatRequest,
    db: sqlite3.Connection = Depends(get_db),
):

    service = ChatService(db)

    return service.chat(request)