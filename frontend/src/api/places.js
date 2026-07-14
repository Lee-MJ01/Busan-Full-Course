// vite dev 프록시(/api -> localhost:8000)를 타도록 상대경로 기본값 사용.
// 배포 시 VITE_API_BASE_URL로 백엔드 오리진을 지정.
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";


export async function searchPlaces({
  keyword = "",
  category = "",
  contentTypeId = null,
  districtCode = "",
  bounds = null,
  limit = 20,
  offset = 0,
} = {}) {
  const params = new URLSearchParams();

  if (keyword.trim()) {
    params.set("keyword", keyword.trim());
  }

  if (category) {
    params.set("category", category);
  }

  if (contentTypeId !== null) {
    params.set("content_type_id", contentTypeId);
  }

  if (districtCode) {
    params.set("district_code", districtCode);
  }

  if (bounds) {
    params.set("min_lat", bounds.minLat);
    params.set("max_lat", bounds.maxLat);
    params.set("min_lng", bounds.minLng);
    params.set("max_lng", bounds.maxLng);
  }

  params.set("limit", limit);
  params.set("offset", offset);

  const response = await fetch(
    `${API_BASE_URL}/api/places?${params.toString()}`
  );

  if (!response.ok) {
    throw new Error("장소 검색에 실패했습니다.");
  }

  return response.json();
}


export async function getPlace(contentId) {
  const response = await fetch(
    `${API_BASE_URL}/api/places/${contentId}`
  );

  if (!response.ok) {
    if (response.status === 404) {
      throw new Error("장소를 찾을 수 없습니다.");
    }

    throw new Error("장소 조회에 실패했습니다.");
  }

  return response.json();
}