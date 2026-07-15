from typing import Any, Literal

from pydantic import BaseModel, Field


# 자유 대화(프리토킹)가 아니라 4가지 고정 형식 중 하나로만 응답한다.
ChatIntent = Literal[
    "itinerary",
    "nearby_attractions",
    "nearby_festivals",
    "district_attractions",
]


class ChatRequest(BaseModel):
    intent: ChatIntent = Field(
        ...,
        description="여행 일정 / 주변 관광지 / 근처 축제·행사 / 구단위 관광지 중 하나",
    )
    params: dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "intent별 세부 파라미터. "
            "itinerary: {duration}, "
            "nearby_attractions/nearby_festivals: {keyword}, "
            "district_attractions: {district_code, district_name}"
        ),
    )


class ChatRecommendation(BaseModel):
    content_id: str
    title: str
    category: str | None = None
    address: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    thumbnail_url: str | None = None

    # 축제 추천일 때만 채워짐
    event_start_date: str | None = None
    event_end_date: str | None = None


class ChatResponse(BaseModel):
    intent: ChatIntent
    answer: str
    recommendations: list[ChatRecommendation] = Field(
        default_factory=list,
    )
