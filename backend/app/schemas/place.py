from pydantic import BaseModel, Field


class PlaceSummary(BaseModel):
    content_id: str
    title: str
    category: str

    content_type_id: int
    content_type_name: str

    district: str | None = None
    address: str | None = None

    latitude: float
    longitude: float

    thumbnail_url: str | None = None


class FestivalDetail(BaseModel):
    event_start_date: str | None = None
    event_end_date: str | None = None

    event_place: str | None = None
    play_time: str | None = None

    program: str | None = None
    sub_event: str | None = None

    sponsor1: str | None = None
    sponsor1_tel: str | None = None

    sponsor2: str | None = None
    sponsor2_tel: str | None = None

    event_homepage: str | None = None
    booking_place: str | None = None

    age_limit: str | None = None
    festival_grade: str | None = None

    place_info: str | None = None
    spend_time_festival: str | None = None

    discount_info_festival: str | None = None
    use_time_festival: str | None = None


class PlaceDetail(PlaceSummary):
    address1: str | None = None
    address2: str | None = None

    zipcode: str | None = None
    telephone: str | None = None

    category1_code: str | None = None
    category1_name: str | None = None

    category2_code: str | None = None
    category3_code: str | None = None

    class_system1: str | None = None
    class_system2: str | None = None
    class_system3: str | None = None

    image_url: str | None = None
    map_level: int | None = None

    festival_detail: FestivalDetail | None = None


class PlaceSearchResponse(BaseModel):
    total: int = Field(ge=0)
    limit: int = Field(ge=1)
    offset: int = Field(ge=0)

    items: list[PlaceSummary]