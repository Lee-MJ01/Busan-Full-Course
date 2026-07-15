import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Query
from app.database import get_db

from app.services.plan_item_service import PlanItemService

from app.schemas.place import (
    PlaceDetail,
    PlaceSummary,
    PlaceSearchResponse,
)

from app.schemas.plan_item import (
    PlanItemRequest,
)

from app.services.place_service import (
    row_to_place_detail,
    row_to_place_summary,
)

router = APIRouter(
    prefix="/api/places",
    tags=["places"],
)

@router.get(
    "",
    response_model=PlaceSearchResponse,
    summary="부산 관광 장소 검색",
)
def search_places(
    keyword: str | None = Query(
        default=None,
        min_length=1,
        max_length=100,
        description="장소명 또는 주소",
    ),
    category: str | None = Query(
        default=None,
        description="관광지, 숙박, 쇼핑 등",
    ),
    content_type_id: int | None = Query(
        default=None,
        description="Tour API 콘텐츠 유형 코드",
    ),
    district_code: str | None = Query(
        default=None,
        description="법정동 시군구 코드",
    ),
    min_lat: float | None = Query(
        default=None,
        ge=-90,
        le=90,
    ),
    max_lat: float | None = Query(
        default=None,
        ge=-90,
        le=90,
    ),
    min_lng: float | None = Query(
        default=None,
        ge=-180,
        le=180,
    ),
    max_lng: float | None = Query(
        default=None,
        ge=-180,
        le=180,
    ),
    limit: int = Query(
        default=20,
        ge=1,
        le=100,
    ),
    offset: int = Query(
        default=0,
        ge=0,
    ),
    db: sqlite3.Connection = Depends(get_db),
) -> PlaceSearchResponse:
    validate_map_bounds(
        min_lat=min_lat,
        max_lat=max_lat,
        min_lng=min_lng,
        max_lng=max_lng,
    )

    conditions: list[str] = []
    parameters: list[object] = []

    if keyword:
        search_value = f"%{keyword}%"

        conditions.append(
            """
            (
                title LIKE ?
                OR address1 LIKE ?
                OR address2 LIKE ?
            )
            """
        )

        parameters.extend(
            [
                search_value,
                search_value,
                search_value,
            ]
        )

    if category:
        conditions.append("category = ?")
        parameters.append(category)

    if content_type_id is not None:
        conditions.append("content_type_id = ?")
        parameters.append(content_type_id)

    if district_code:
        conditions.append(
            "legal_dong_sigungu_cd = ?"
        )
        parameters.append(district_code)

    if min_lat is not None:
        conditions.append("latitude >= ?")
        parameters.append(min_lat)

    if max_lat is not None:
        conditions.append("latitude <= ?")
        parameters.append(max_lat)

    if min_lng is not None:
        conditions.append("longitude >= ?")
        parameters.append(min_lng)

    if max_lng is not None:
        conditions.append("longitude <= ?")
        parameters.append(max_lng)

    where_clause = ""

    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)

    total_row = db.execute(
        f"""
        SELECT COUNT(*) AS total
        FROM tourism_places
        {where_clause}
        """,
        parameters,
    ).fetchone()

    rows = db.execute(
        f"""
        SELECT
            content_id,
            title,
            category,
            content_type_id,
            address1,
            address2,
            latitude,
            longitude,
            legal_dong_sigungu_cd,
            first_image_thumbnail
        FROM tourism_places
        {where_clause}
        ORDER BY title
        LIMIT ?
        OFFSET ?
        """,
        [
            *parameters,
            limit,
            offset,
        ],
    ).fetchall()

    return PlaceSearchResponse(
        total=total_row["total"],
        limit=limit,
        offset=offset,
        items=[
            row_to_place_summary(row)
            for row in rows
        ],
    )


@router.get(
    "/{content_id}",
    response_model=PlaceDetail,
    summary="부산 관광 장소 상세 조회",
)
def get_place(
    content_id: str,
    db: sqlite3.Connection = Depends(get_db),
) -> PlaceDetail:
    row = db.execute(
        """
        SELECT
            content_id,
            content_type_id,
            category,
            title,
            address1,
            address2,
            zipcode,
            telephone,
            longitude,
            latitude,
            map_level,
            legal_dong_sigungu_cd,
            category1,
            category2,
            category3,
            class_system1,
            class_system2,
            class_system3,
            first_image,
            first_image_thumbnail
        FROM tourism_places
        WHERE content_id = ?
        """,
        (content_id,),
    ).fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail={
                "code": "PLACE_NOT_FOUND",
                "message": "해당 장소를 찾을 수 없습니다.",
                "content_id": content_id,
            },
        )

    return row_to_place_detail(row)

# ----------------------------------------
# 일정에 장소를 추가하기 위해 장소 조회
# ----------------------------------------
@router.post(
    "/by-title",
    response_model=list[PlaceSummary],
    summary="장소명으로 장소 조회",
)
def find_places_by_titles(
    request: PlanItemRequest,
    db: sqlite3.Connection = Depends(get_db),
):

    service = PlanItemService(db)

    return service.create_plan_items(
        request.titles
    )


def validate_map_bounds(
    min_lat: float | None,
    max_lat: float | None,
    min_lng: float | None,
    max_lng: float | None,
) -> None:
    if (
        min_lat is not None
        and max_lat is not None
        and min_lat > max_lat
    ):
        raise HTTPException(
            status_code=422,
            detail="min_lat은 max_lat보다 작아야 합니다.",
        )

    if (
        min_lng is not None
        and max_lng is not None
        and min_lng > max_lng
    ):
        raise HTTPException(
            status_code=422,
            detail="min_lng은 max_lng보다 작아야 합니다.",
        )