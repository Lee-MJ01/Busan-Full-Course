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


class PlaceSearchResponse(BaseModel):
    total: int = Field(ge=0)
    limit: int = Field(ge=1)
    offset: int = Field(ge=0)
    items: list[PlaceSummary]