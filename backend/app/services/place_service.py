import sqlite3

from app.constants.tourism_codes import (
    get_category1_name,
    get_content_type_name,
    get_district_name,
)
from app.schemas.place import (
    FestivalDetail,
    PlaceDetail,
    PlaceSummary,
)


FESTIVAL_CONTENT_TYPE_ID = 15


def combine_address(
    address1: str | None,
    address2: str | None,
) -> str | None:
    parts = [
        value.strip()
        for value in (address1, address2)
        if value and value.strip()
    ]

    if not parts:
        return None

    return " ".join(parts)


def row_has_column(
    row: sqlite3.Row,
    column_name: str,
) -> bool:
    return column_name in row.keys()


def row_to_place_summary(
    row: sqlite3.Row,
) -> PlaceSummary:
    return PlaceSummary(
        content_id=row["content_id"],
        title=row["title"],
        category=row["category"],
        content_type_id=row["content_type_id"],
        content_type_name=get_content_type_name(
            row["content_type_id"]
        ),
        district=get_district_name(
            row["legal_dong_sigungu_cd"]
        ),
        address=combine_address(
            row["address1"],
            row["address2"],
        ),
        latitude=row["latitude"],
        longitude=row["longitude"],
        thumbnail_url=row["first_image_thumbnail"],
    )


def row_to_festival_detail(
    row: sqlite3.Row,
) -> FestivalDetail | None:
    if row["content_type_id"] != FESTIVAL_CONTENT_TYPE_ID:
        return None

    if not row_has_column(row, "festival_content_id"):
        return None

    if row["festival_content_id"] is None:
        return None

    return FestivalDetail(
        event_start_date=row["event_start_date"],
        event_end_date=row["event_end_date"],
        event_place=row["event_place"],
        play_time=row["play_time"],
        program=row["program"],
        sub_event=row["sub_event"],
        sponsor1=row["sponsor1"],
        sponsor1_tel=row["sponsor1_tel"],
        sponsor2=row["sponsor2"],
        sponsor2_tel=row["sponsor2_tel"],
        event_homepage=row["event_homepage"],
        booking_place=row["booking_place"],
        age_limit=row["age_limit"],
        festival_grade=row["festival_grade"],
        place_info=row["place_info"],
        spend_time_festival=row[
            "spend_time_festival"
        ],
        discount_info_festival=row[
            "discount_info_festival"
        ],
        use_time_festival=row[
            "use_time_festival"
        ],
    )


def row_to_place_detail(
    row: sqlite3.Row,
) -> PlaceDetail:
    return PlaceDetail(
        content_id=row["content_id"],
        title=row["title"],
        category=row["category"],
        content_type_id=row["content_type_id"],
        content_type_name=get_content_type_name(
            row["content_type_id"]
        ),
        district=get_district_name(
            row["legal_dong_sigungu_cd"]
        ),
        address=combine_address(
            row["address1"],
            row["address2"],
        ),
        address1=row["address1"],
        address2=row["address2"],
        zipcode=row["zipcode"],
        telephone=row["telephone"],
        latitude=row["latitude"],
        longitude=row["longitude"],
        category1_code=row["category1"],
        category1_name=get_category1_name(
            row["category1"]
        ),
        category2_code=row["category2"],
        category3_code=row["category3"],
        class_system1=row["class_system1"],
        class_system2=row["class_system2"],
        class_system3=row["class_system3"],
        image_url=row["first_image"],
        thumbnail_url=row["first_image_thumbnail"],
        map_level=row["map_level"],
        festival_detail=row_to_festival_detail(row),
    )