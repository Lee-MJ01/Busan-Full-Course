from fastapi import HTTPException
import sqlite3

from app.repository.place_repository import PlaceRepository

from app.services.place_service import (
    row_to_place_summary
)


class PlanItemService:

    def __init__(
        self,
        db: sqlite3.Connection,
    ):
        self.repository = PlaceRepository(db)

    # -----------------------------------------
    # 일정에 장소를 추가하기 위해 장소 조회
    # -----------------------------------------
    def get_places_by_titles(
        self,
        title: str,
    ):

        row = self.repository.find_place_by_title(
            title
        )

        if row is None:

            raise HTTPException(
                status_code=404,
                detail={
                    "code": "PLACE_NOT_FOUND",
                    "message": "해당 장소를 찾을 수 없습니다.",
                    "title": title,
                },
            )

        return row_to_place_summary(row)

    # -----------------------------------------
    # 일정에 여러 장소 추가
    # AI 일정 생성 결과용
    # -----------------------------------------
    def create_plan_items(
        self,
        titles: list[str],
    ):

        rows = self.repository.find_places_by_titles(
            titles
        )

        return [
            row_to_place_summary(row)
            for row in rows
        ]