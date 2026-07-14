CONTENT_TYPE_CODES = {
    12: "관광지",
    14: "문화시설",
    15: "축제공연행사",
    25: "여행코스",
    28: "레포츠",
    32: "숙박",
    38: "쇼핑",
}


BUSAN_SIGUNGU_CODES = {
    "1": "강서구",
    "2": "금정구",
    "3": "기장군",
    "4": "남구",
    "5": "동구",
    "6": "동래구",
    "7": "부산진구",
    "8": "북구",
    "9": "사상구",
    "10": "사하구",
    "11": "서구",
    "12": "수영구",
    "13": "연제구",
    "14": "영도구",
    "15": "중구",
    "16": "해운대구",
}


BUSAN_LEGAL_DONG_SIGUNGU_CODES = {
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


CATEGORY1_CODES = {
    "A01": "자연",
    "A02": "인문·문화",
    "A03": "레포츠",
    "A04": "쇼핑",
    "B02": "숙박",
    "C01": "여행코스",
}


AREA_CODES = {
    "6": "부산광역시",
}


def get_content_type_name(content_type_id: int) -> str | None:
    return CONTENT_TYPE_CODES.get(content_type_id)


def get_sigungu_name(sigungu_code: str | None) -> str | None:
    if not sigungu_code:
        return None
    return BUSAN_SIGUNGU_CODES.get(str(sigungu_code))


def get_legal_dong_sigungu_name(
    legal_dong_sigungu_code: str | None,
) -> str | None:
    if not legal_dong_sigungu_code:
        return None
    return BUSAN_LEGAL_DONG_SIGUNGU_CODES.get(
        str(legal_dong_sigungu_code)
    )


def get_category1_name(category1_code: str | None) -> str | None:
    if not category1_code:
        return None
    return CATEGORY1_CODES.get(category1_code)


def get_area_name(area_code: str | None) -> str | None:
    if not area_code:
        return None
    return AREA_CODES.get(str(area_code))
