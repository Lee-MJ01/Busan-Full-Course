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
    route_request: RouteRequest,
) -> tuple[
    dict[str, Any],
    list[RoutePlaceRequest],
]:
    ordered_places = sort_places(route_request.places)

    origin = ordered_places[0]
    destination = ordered_places[-1]
    waypoints = ordered_places[1:-1]

    request_body = {
        "origin": place_to_kakao_point(origin),
        "destination": place_to_kakao_point(destination),
        "waypoints": [
            place_to_kakao_point(place)
            for place in waypoints
        ],
        "priority": route_request.priority,
        "car_fuel": "GASOLINE",
        "car_hipass": False,
        "alternatives": False,
        "road_details": False,
        "summary": False,
    }

    return request_body, ordered_places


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
    )


async def request_kakao_route(
    route_request: RouteRequest,
) -> RouteResponse:
    api_key = get_kakao_rest_api_key()

    request_body, ordered_places = (
        build_kakao_request_body(route_request)
    )

    headers = {
        "Authorization": f"KakaoAK {api_key}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(
            timeout=REQUEST_TIMEOUT_SECONDS,
        ) as client:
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

        raise RouteProviderError(
            f"카카오 길찾기 실패: {result_message}"
        )

    return build_route_response(
        route,
        ordered_places,
    )