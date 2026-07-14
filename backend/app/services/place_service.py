import sqlite3

from app.constants.tourism_codes import (
    get_category1_name,
    get_content_type_name,
    get_district_name,
)
from app.schemas.place import PlaceDetail, PlaceSummary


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
    )