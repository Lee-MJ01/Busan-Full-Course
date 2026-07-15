from enum import Enum
from pydantic import BaseModel

from app.schemas.place import PlaceSummary


class ChatRequestType(str, Enum):
    TRAVEL_PLAN = "travel_plan"          # 여행 일정 추천
    NEARBY_PLACE = "nearby_place"        # 주변 관광지 추천
    NEARBY_FESTIVAL = "nearby_festival"  # 근처 축제·행사 추천
    DISTRICT_PLACE = "district_place"    # 구 단위 관광지 추천

class ChatRequest(BaseModel):
    type: ChatRequestType
    message: str
    latitude: float | None = None
    longitude: float | None = None
    district: str | None = None

class TravelDay(BaseModel):
    day: int
    places: list[PlaceSummary]


class ChatResponse(BaseModel):
    type: ChatRequestType
    answer: str
    places: list[PlaceSummary] | None = None #추후 Place Summary가 아니라 디른걸로 변경 필요
    days: list[TravelDay] | None = None