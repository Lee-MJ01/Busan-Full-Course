from typing import Literal

from pydantic import BaseModel, Field, model_validator


class RoutePlaceRequest(BaseModel):
    content_id: str = Field(
        ...,
        min_length=1,
        description="TourAPI 콘텐츠 고유 ID",
    )
    title: str = Field(
        ...,
        min_length=1,
        description="장소명",
    )
    latitude: float = Field(
        ...,
        ge=-90,
        le=90,
        description="위도",
    )
    longitude: float = Field(
        ...,
        ge=-180,
        le=180,
        description="경도",
    )
    visit_order: int = Field(
        ...,
        ge=1,
        description="방문 순서",
    )


class RouteRequest(BaseModel):
    places: list[RoutePlaceRequest] = Field(
        ...,
        min_length=2,
        max_length=32,
        description="출발지·경유지·목적지를 포함한 방문 장소",
    )
    priority: Literal[
        "RECOMMEND",
        "TIME",
        "DISTANCE",
    ] = Field(
        default="RECOMMEND",
        description="경로 탐색 우선순위",
    )

    @model_validator(mode="after")
    def validate_places(self):
        content_ids = [
            place.content_id
            for place in self.places
        ]

        if len(content_ids) != len(set(content_ids)):
            raise ValueError(
                "같은 장소를 경로에 중복으로 넣을 수 없습니다."
            )

        visit_orders = [
            place.visit_order
            for place in self.places
        ]

        if len(visit_orders) != len(set(visit_orders)):
            raise ValueError(
                "방문 순서는 중복될 수 없습니다."
            )

        expected_orders = list(
            range(1, len(self.places) + 1)
        )

        if sorted(visit_orders) != expected_orders:
            raise ValueError(
                "방문 순서는 1부터 연속된 값이어야 합니다."
            )

        return self


class RoutePlaceResponse(BaseModel):
    content_id: str
    title: str
    latitude: float
    longitude: float
    visit_order: int


class RouteSectionResponse(BaseModel):
    from_content_id: str
    from_title: str

    to_content_id: str
    to_title: str

    distance_meters: int = Field(ge=0)
    duration_seconds: int = Field(ge=0)


class RouteResponse(BaseModel):
    total_distance_meters: int = Field(ge=0)
    total_duration_seconds: int = Field(ge=0)

    taxi_fare: int | None = Field(
        default=None,
        ge=0,
    )
    toll_fare: int | None = Field(
        default=None,
        ge=0,
    )

    ordered_places: list[RoutePlaceResponse]
    sections: list[RouteSectionResponse]

    coordinates: list[tuple[float, float]] = Field(
        description="[경도, 위도] 형태의 경로 좌표 목록",
    )

    excluded_places: list[RoutePlaceResponse] = Field(
        default_factory=list,
        description="차량으로 접근 가능한 도로가 없어 경로 계산에서 제외된 장소",
    )