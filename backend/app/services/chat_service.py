import sqlite3
from typing import Any, Callable

from app.schemas.chat import ChatRequest, ChatResponse

# 실제 추천 데이터를 채울 때 사용: from app.schemas.chat import ChatRecommendation


# ---------------------------------------------------------------------------
# 팀원 작업 영역: 아래 4개 handle_* 함수 안에 실제 추천 로직(SQL 조회 또는
# LLM 호출)을 채워 넣으면 된다. 라우터/스키마/프론트는 이미 연결돼 있으므로
# 이 파일만 수정하면 바로 동작한다.
#
# 각 함수는 ChatResponse를 반환해야 하며, recommendations는
# ChatRecommendation(content_id, title, category, address, latitude,
# longitude, thumbnail_url, event_start_date, event_end_date) 리스트다.
# tourism_places / festival_details 테이블은 db(sqlite3.Connection)로 조회 가능.
# ---------------------------------------------------------------------------


def handle_itinerary(
    params: dict[str, Any],
    db: sqlite3.Connection,
) -> ChatResponse:
    """여행 일정 추천. params 예시: {"duration": "1박 2일"}"""
    # TODO(teammate): duration에 맞춰 tourism_places 조합으로 일정 추천 로직 구현
    duration = params.get("duration", "요청하신 일정")

    return ChatResponse(
        intent="itinerary",
        answer=f"{duration} 여행 일정 추천 기능은 아직 준비 중이에요. 곧 만나요!",
        recommendations=[],
    )


def handle_nearby_attractions(
    params: dict[str, Any],
    db: sqlite3.Connection,
) -> ChatResponse:
    """주변 관광지 추천. params 예시: {"keyword": "해운대"}"""
    # TODO(teammate): keyword 주변 좌표 기반으로 tourism_places 조회 로직 구현
    keyword = params.get("keyword", "요청하신 지역")

    return ChatResponse(
        intent="nearby_attractions",
        answer=f"'{keyword}' 주변 관광지 추천 기능은 아직 준비 중이에요. 곧 만나요!",
        recommendations=[],
    )


def handle_nearby_festivals(
    params: dict[str, Any],
    db: sqlite3.Connection,
) -> ChatResponse:
    """근처 축제·행사 추천. params 예시: {"keyword": "광안리"}"""
    # TODO(teammate): keyword 주변 좌표 + festival_details 조인으로 축제 조회 로직 구현
    keyword = params.get("keyword", "요청하신 지역")

    return ChatResponse(
        intent="nearby_festivals",
        answer=f"'{keyword}' 근처 축제·행사 추천 기능은 아직 준비 중이에요. 곧 만나요!",
        recommendations=[],
    )


def handle_district_attractions(
    params: dict[str, Any],
    db: sqlite3.Connection,
) -> ChatResponse:
    """구단위 관광지 추천. params 예시: {"district_code": "350", "district_name": "해운대구"}"""
    # TODO(teammate): district_code(legal_dong_sigungu_cd)로 tourism_places 필터링 로직 구현
    district_name = params.get("district_name", "요청하신 구")

    return ChatResponse(
        intent="district_attractions",
        answer=f"{district_name} 관광지 추천 기능은 아직 준비 중이에요. 곧 만나요!",
        recommendations=[],
    )


HANDLERS: dict[
    str,
    Callable[[dict[str, Any], sqlite3.Connection], ChatResponse],
] = {
    "itinerary": handle_itinerary,
    "nearby_attractions": handle_nearby_attractions,
    "nearby_festivals": handle_nearby_festivals,
    "district_attractions": handle_district_attractions,
}


def handle_chat_request(
    request: ChatRequest,
    db: sqlite3.Connection,
) -> ChatResponse:
    handler = HANDLERS[request.intent]
    return handler(request.params, db)
