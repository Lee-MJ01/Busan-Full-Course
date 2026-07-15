import os
from typing import Any

import httpx

from app.schemas.route import (
    RoutePlaceRequest,
    RoutePlaceResponse,
    RouteRequest,
    RouteResponse,
    RouteSectionResponse,
)

from dotenv import load_dotenv
load_dotenv()

KAKAO_WAYPOINTS_URL = (
    "https://apis-navi.kakaomobility.com"
    "/v1/waypoints/directions"
)

REQUEST_TIMEOUT_SECONDS = 15.0


class RouteServiceError(Exception):
    """길찾기 서비스 처리 중 발생한 예외."""


class RouteConfigurationError(RouteServiceError):
    """카카오 API 환경설정 오류."""


class RouteProviderError(RouteServiceError):
    """카카오모빌리티 API 응답 오류."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code


class RouteWaypointUnreachableError(RouteProviderError):
    """특정 경유지 주변에서 도로를 찾지 못해 실패한 경우 (해당 지점만 빼고 재시도 가능)."""


# 경유지 자체가 차량 도로에서 접근 불가능할 때 카카오가 내려주는 실패 메시지 패턴.
# (등대, 전망대, 섬 등 정확한 좌표가 도로에서 멀리 떨어진 지점에서 발생)
UNREACHABLE_WAYPOINT_MESSAGE_KEYWORDS = (
    "도로를 탐색할 수 없",
    "인근 도로",
    "경유지 반경",
)

# 한 번에 여러 지점이 동시에 문제일 수 있으므로 순차 제외 재시도 횟수에 상한을 둔다.
MAX_UNREACHABLE_RETRIES = 10


def get_kakao_rest_api_key() -> str:
    key = os.getenv("KAKAO_MOBILITY_REST_API_KEY")

    if not key:
        raise RouteConfigurationError(
            "KAKAO_MOBILITY_REST_API_KEY가 설정되지 않았습니다."
        )

    return key


def sort_places(
    places: list[RoutePlaceRequest],
) -> list[RoutePlaceRequest]:
    return sorted(
        places,
        key=lambda place: place.visit_order,
    )


def place_to_kakao_point(
    place: RoutePlaceRequest,
) -> dict[str, str | float]:
    return {
        "name": place.title,
        "x": place.longitude,
        "y": place.latitude,
    }


def build_kakao_request_body(
    ordered_places: list[RoutePlaceRequest],
    priority: str,
) -> dict[str, Any]:
    origin = ordered_places[0]
    destination = ordered_places[-1]
    waypoints = ordered_places[1:-1]

    return {
        "origin": place_to_kakao_point(origin),
        "destination": place_to_kakao_point(destination),
        "waypoints": [
            place_to_kakao_point(place)
            for place in waypoints
        ],
        "priority": priority,
        "car_fuel": "GASOLINE",
        "car_hipass": False,
        "alternatives": False,
        "road_details": False,
        "summary": False,
    }


def extract_route_coordinates(
    route: dict[str, Any],
) -> list[tuple[float, float]]:
    coordinates: list[tuple[float, float]] = []

    for section in route.get("sections", []):
        for road in section.get("roads", []):
            vertexes = road.get("vertexes", [])

            if len(vertexes) % 2 != 0:
                continue

            for index in range(0, len(vertexes), 2):
                longitude = vertexes[index]
                latitude = vertexes[index + 1]

                if not isinstance(
                    longitude,
                    (int, float),
                ):
                    continue

                if not isinstance(
                    latitude,
                    (int, float),
                ):
                    continue

                coordinate = (
                    float(longitude),
                    float(latitude),
                )

                if (
                    coordinates
                    and coordinates[-1] == coordinate
                ):
                    continue

                coordinates.append(coordinate)

    return coordinates


def build_section_responses(
    route: dict[str, Any],
    ordered_places: list[RoutePlaceRequest],
) -> list[RouteSectionResponse]:
    kakao_sections = route.get("sections", [])

    expected_section_count = len(ordered_places) - 1

    if len(kakao_sections) != expected_section_count:
        raise RouteProviderError(
            "카카오 길찾기 구간 수가 요청 장소 수와 일치하지 않습니다."
        )

    sections: list[RouteSectionResponse] = []

    for index, section in enumerate(kakao_sections):
        from_place = ordered_places[index]
        to_place = ordered_places[index + 1]

        sections.append(
            RouteSectionResponse(
                from_content_id=from_place.content_id,
                from_title=from_place.title,
                to_content_id=to_place.content_id,
                to_title=to_place.title,
                distance_meters=int(
                    section.get("distance", 0)
                ),
                duration_seconds=int(
                    section.get("duration", 0)
                ),
            )
        )

    return sections


def build_route_response(
    route: dict[str, Any],
    ordered_places: list[RoutePlaceRequest],
    excluded_places: list[RoutePlaceRequest],
) -> RouteResponse:
    summary = route.get("summary")

    if not isinstance(summary, dict):
        raise RouteProviderError(
            "카카오 길찾기 응답에 summary가 없습니다."
        )

    fare = summary.get("fare") or {}

    ordered_place_responses = [
        RoutePlaceResponse(
            content_id=place.content_id,
            title=place.title,
            latitude=place.latitude,
            longitude=place.longitude,
            visit_order=place.visit_order,
        )
        for place in ordered_places
    ]

    coordinates = extract_route_coordinates(route)

    if not coordinates:
        raise RouteProviderError(
            "카카오 길찾기 응답에 지도 경로 좌표가 없습니다."
        )

    return RouteResponse(
        total_distance_meters=int(
            summary.get("distance", 0)
        ),
        total_duration_seconds=int(
            summary.get("duration", 0)
        ),
        taxi_fare=(
            int(fare["taxi"])
            if fare.get("taxi") is not None
            else None
        ),
        toll_fare=(
            int(fare["toll"])
            if fare.get("toll") is not None
            else None
        ),
        ordered_places=ordered_place_responses,
        sections=build_section_responses(
            route,
            ordered_places,
        ),
        coordinates=coordinates,
        excluded_places=[
            RoutePlaceResponse(
                content_id=place.content_id,
                title=place.title,
                latitude=place.latitude,
                longitude=place.longitude,
                visit_order=place.visit_order,
            )
            for place in excluded_places
        ],
    )


def is_unreachable_waypoint_message(message: str) -> bool:
    return any(
        keyword in message
        for keyword in UNREACHABLE_WAYPOINT_MESSAGE_KEYWORDS
    )


async def call_kakao_directions(
    client: httpx.AsyncClient,
    api_key: str,
    ordered_places: list[RoutePlaceRequest],
    priority: str,
) -> dict[str, Any]:
    request_body = build_kakao_request_body(
        ordered_places,
        priority,
    )

    headers = {
        "Authorization": f"KakaoAK {api_key}",
        "Content-Type": "application/json",
    }

    try:
        response = await client.post(
            KAKAO_WAYPOINTS_URL,
            headers=headers,
            json=request_body,
        )

    except httpx.TimeoutException as exc:
        raise RouteProviderError(
            "카카오 길찾기 요청 시간이 초과되었습니다."
        ) from exc

    except httpx.RequestError as exc:
        raise RouteProviderError(
            "카카오 길찾기 서버에 연결할 수 없습니다."
        ) from exc

    if response.status_code != 200:
        try:
            error_body = response.json()
        except ValueError:
            error_body = response.text

        raise RouteProviderError(
            f"카카오 길찾기 요청에 실패했습니다: {error_body}",
            status_code=response.status_code,
        )

    try:
        response_body = response.json()
    except ValueError as exc:
        raise RouteProviderError(
            "카카오 길찾기 응답이 올바른 JSON이 아닙니다."
        ) from exc

    routes = response_body.get("routes")

    if not routes:
        raise RouteProviderError(
            "카카오 길찾기 결과가 없습니다."
        )

    route = routes[0]

    result_code = route.get("result_code")

    if result_code != 0:
        result_message = route.get(
            "result_msg",
            "길찾기에 실패했습니다.",
        )

        if is_unreachable_waypoint_message(result_message):
            raise RouteWaypointUnreachableError(
                f"카카오 길찾기 실패: {result_message}"
            )

        raise RouteProviderError(
            f"카카오 길찾기 실패: {result_message}"
        )

    return route


async def request_kakao_route(
    route_request: RouteRequest,
) -> RouteResponse:
    api_key = get_kakao_rest_api_key()
    ordered_places = sort_places(route_request.places)

    async with httpx.AsyncClient(
        timeout=REQUEST_TIMEOUT_SECONDS,
    ) as client:
        try:
            route = await call_kakao_directions(
                client,
                api_key,
                ordered_places,
                route_request.priority,
            )

            return build_route_response(
                route,
                ordered_places,
                excluded_places=[],
            )

        except RouteWaypointUnreachableError:
            return await retry_excluding_unreachable_waypoint(
                client,
                api_key,
                ordered_places,
                route_request.priority,
            )


async def retry_excluding_unreachable_waypoint(
    client: httpx.AsyncClient,
    api_key: str,
    ordered_places: list[RoutePlaceRequest],
    priority: str,
) -> RouteResponse:
    # 카카오 응답만으로는 어떤 경유지가 문제인지 알 수 없으므로,
    # 한 지점씩 제외해보며 도로 탐색이 가능한 조합을 찾는다.
    attempts = min(
        len(ordered_places),
        MAX_UNREACHABLE_RETRIES,
    )

    for index in range(attempts):
        candidate = (
            ordered_places[:index]
            + ordered_places[index + 1:]
        )

        if len(candidate) < 2:
            continue

        try:
            route = await call_kakao_directions(
                client,
                api_key,
                candidate,
                priority,
            )

            return build_route_response(
                route,
                candidate,
                excluded_places=[ordered_places[index]],
            )

        except RouteWaypointUnreachableError:
            continue

    raise RouteWaypointUnreachableError(
        "일부 경유지 주변에서 도로를 찾을 수 없어 길찾기에 실패했습니다."
    )