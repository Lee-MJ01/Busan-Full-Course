import sqlite3


class PlaceRepository:
    def __init__(self, db: sqlite3.Connection):
        self.db = db

    # -------------------------------------------------
    # 제목으로 장소 찾기 (일정 추가용)
    # -------------------------------------------------
    def find_place_by_title(
        self,
        title: str,
    ):
        return self.db.execute(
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
            WHERE title LIKE ?
            LIMIT 1
            """,
            (
                f"%{title}%",
            ),
        ).fetchone()

    # -------------------------------------------------
    # content_id로 상세 조회
    # -------------------------------------------------
    def find_by_content_id(
        self,
        content_id: str,
    ):
        return self.db.execute(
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
            (
                content_id,
            ),
        ).fetchone()

    # -------------------------------------------------
    # 키워드 검색
    # -------------------------------------------------
    def search(
        self,
        keyword: str,
        limit: int = 20,
    ):
        return self.db.execute(
            """
            SELECT *
            FROM tourism_places
            WHERE
                title LIKE ?
                OR address1 LIKE ?
                OR address2 LIKE ?
            ORDER BY title
            LIMIT ?
            """,
            (
                f"%{keyword}%",
                f"%{keyword}%",
                f"%{keyword}%",
                limit,
            ),
        ).fetchall()

    # -------------------------------------------------
    # 구 단위 검색
    # ex) 해운대구
    # -------------------------------------------------
    def find_by_district(
        self,
        district_code: str,
        limit: int = 20,
    ):
        return self.db.execute(
            """
            SELECT *
            FROM tourism_places
            WHERE legal_dong_sigungu_cd = ?
            ORDER BY title
            LIMIT ?
            """,
            (
                district_code,
                limit,
            ),
        ).fetchall()

    # -------------------------------------------------
    # 카테고리 검색
    # ex) 관광지, 숙박, 쇼핑
    # -------------------------------------------------
    def find_by_category(
        self,
        category: str,
        limit: int = 20,
    ):
        return self.db.execute(
            """
            SELECT *
            FROM tourism_places
            WHERE category = ?
            ORDER BY title
            LIMIT ?
            """,
            (
                category,
                limit,
            ),
        ).fetchall()

    # -------------------------------------------------
    # 음식 검색
    # ex) 돼지국밥
    # -------------------------------------------------
    def search_food(
        self,
        keyword: str,
        limit: int = 20,
    ):
        return self.db.execute(
            """
            SELECT *
            FROM tourism_places
            WHERE
                category LIKE '%음식%'
                AND (
                    title LIKE ?
                    OR address1 LIKE ?
                )
            ORDER BY title
            LIMIT ?
            """,
            (
                f"%{keyword}%",
                f"%{keyword}%",
                limit,
            ),
        ).fetchall()

    # -------------------------------------------------
    # 주변 관광지
    # 위도/경도 기준
    # -------------------------------------------------
    def find_nearby(
        self,
        latitude: float,
        longitude: float,
        radius: float = 0.02,
        limit: int = 20,
    ):
        return self.db.execute(
            """
            SELECT *
            FROM tourism_places
            WHERE
                latitude BETWEEN ? AND ?
                AND longitude BETWEEN ? AND ?
            LIMIT ?
            """,
            (
                latitude - radius,
                latitude + radius,
                longitude - radius,
                longitude + radius,
                limit,
            ),
        ).fetchall()

    # -------------------------------------------------
    # 주변 축제
    # content_type_id = 15
    # -------------------------------------------------
    def find_nearby_festivals(
        self,
        latitude: float,
        longitude: float,
        radius: float = 0.05,
        limit: int = 20,
    ):
        return self.db.execute(
            """
            SELECT *
            FROM tourism_places
            WHERE
                content_type_id = 15
                AND latitude BETWEEN ? AND ?
                AND longitude BETWEEN ? AND ?
            LIMIT ?
            """,
            (
                latitude - radius,
                latitude + radius,
                longitude - radius,
                longitude + radius,
                limit,
            ),
        ).fetchall()

    # -------------------------------------------------
    # 구 단위 축제 검색
    # -------------------------------------------------
    def find_festival_by_district(
        self,
        district_code: str,
        limit: int = 20,
    ):
        return self.db.execute(
            """
            SELECT *
            FROM tourism_places
            WHERE
                content_type_id = 15
                AND legal_dong_sigungu_cd = ?
            LIMIT ?
            """,
            (
                district_code,
                limit,
            ),
        ).fetchall()

    # -------------------------------------------------
    # 여러 장소 조회
    # 일정 생성 후 한번에 조회
    # -------------------------------------------------
    def find_places_by_titles(
        self,
        titles: list[str],
    ):
        rows = []

        for title in titles:

            row = self.find_place_by_title(title)

            if row:
                rows.append(row)

        return rows