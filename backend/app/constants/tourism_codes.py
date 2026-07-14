CONTENT_TYPE_CODES: dict[int, str] = {
    12: "관광지",
    14: "문화시설",
    15: "축제공연행사",
    25: "여행코스",
    28: "레포츠",
    32: "숙박",
    38: "쇼핑",
}


BUSAN_LEGAL_DONG_SIGUNGU_CODES: dict[str, str] = {
    "110": "중구",
    "140": "서구",
    "170": "동구",
    "200": "영도구",
    "230": "부산진구",
    "260": "동래구",
    "290": "남구",
    "320": "북구",
    "350": "해운대구",
    "380": "사하구",
    "410": "금정구",
    "440": "강서구",
    "470": "연제구",
    "500": "수영구",
    "530": "사상구",
    "710": "기장군",
}


CATEGORY1_CODES: dict[str, str] = {
    "A01": "자연",
    "A02": "인문·문화",
    "A03": "레포츠",
    "A04": "쇼핑",
    "B02": "숙박",
    "C01": "여행코스",
}


def get_content_type_name(content_type_id: int) -> str:
    return CONTENT_TYPE_CODES.get(content_type_id, "기타")


def get_district_name(
    legal_dong_sigungu_cd: str | None,
) -> str | None:
    if not legal_dong_sigungu_cd:
        return None

    return BUSAN_LEGAL_DONG_SIGUNGU_CODES.get(
        str(legal_dong_sigungu_cd)
    )


def get_category1_name(
    category1_code: str | None,
) -> str | None:
    if not category1_code:
        return None

    return CATEGORY1_CODES.get(category1_code)