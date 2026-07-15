from enum import Enum
from pydantic import BaseModel

from app.schemas.place import PlaceSummary

class ChatRequestType(str, Enum):
    TRAVEL_PLAN = "travel_plan"
    NEARBY_PLACE = "nearby_place"
    NEARBY_FESTIVAL = "nearby_festival"
    DISTRICT_PLACE = "district_place"

class ChatRequest(BaseModel):
    type: ChatRequestType
    message: str
    latitude: float | None = None
    longitude: float | None = None
    district: str | None = None

class TravelDay(BaseModel):
    day: int
    places: list[PlaceSummary]

# 일반 추천 응답
class ChatResponse(BaseModel):
    type: ChatRequestType
    message: str
    places: list[PlaceSummary] | None = None

# 일정 추천 응답
class TravelResponse(BaseModel):
    type: ChatRequestType
    message: str
    days: list[TravelDay]