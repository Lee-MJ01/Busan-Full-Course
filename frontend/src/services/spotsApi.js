// place 브랜치에서 병합된 실제 백엔드 API(GET /api/places) 위에 얹는 얇은 어댑터.
// UI 컴포넌트가 기대하는 정규화된 스팟 형태로 변환한다.

import {
  getPlace,
  searchPlaces,
} from '@/api/places'

function normalize(place) {
  return {
    id: place.content_id,
    contentId: place.content_id,
    title: place.title,
    category: place.category,
    contentTypeId: place.content_type_id,
    district: place.district,
    address: place.address,
    latitude: place.latitude,
    longitude: place.longitude,
    image:
      place.thumbnail_url ||
      place.image_url ||
      null,
    eventStartDate:
      place.festival_detail?.event_start_date ||
      null,
    eventEndDate:
      place.festival_detail?.event_end_date ||
      null,
  }
}

export async function getSpots({
  category,
  keyword,
  bounds,
  limit = 15,
} = {}) {
  const { items } = await searchPlaces({
    category,
    keyword,
    bounds,
    limit,
  })

  return items.map(normalize)
}

export async function searchSpots(
  keyword,
  options = {},
) {
  return getSpots({
    ...options,
    keyword,
  })
}

export async function getSpot(contentId) {
  const place = await getPlace(contentId)

  return normalize(place)
}