const BASE =
  import.meta.env.VITE_API_BASE_URL ||
  "http://127.0.0.1:8000/api";

function normalizeSpotForBackend(spot, index) {
  return {
    content_id: String(spot.contentId || spot.id),
    title: spot.title || spot.name || `장소 ${index + 1}`,
    latitude: Number(spot.latitude),
    longitude: Number(spot.longitude),
    visit_order: Number(spot.visitOrder ?? index + 1),
  };
}

export async function getRoute(spots) {
  if (!Array.isArray(spots) || spots.length < 2) {
    throw new Error("경로 계산에는 장소가 2개 이상 필요합니다.");
  }

  const places = [...spots]
    .sort((a, b) => (a.visitOrder ?? 0) - (b.visitOrder ?? 0))
    .map(normalizeSpotForBackend);

  const response = await fetch(`${BASE}/routes`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      places,
      priority: "RECOMMEND",
    }),
  });

  if (!response.ok) {
    const body = await response.text();

    throw new Error(
      `경로 계산에 실패했습니다. (${response.status}) ${body}`
    );
  }

  const data = await response.json();

  // 백엔드가 요청 검증 실패도 200으로 감싸서 내려주는 경우가 있어(예: 중복 경유지),
  // 실제 경로 데이터가 없는 "가짜 성공" 응답은 실패로 취급한다.
  if (!Array.isArray(data.coordinates) || data.coordinates.length === 0) {
    throw new Error(
      `경로 계산에 실패했습니다. ${data.message || data.detail || "좌표 데이터가 없습니다."}`
    );
  }

  return {
    totalDistanceKm:
      data.total_distance_meters != null
        ? Number((data.total_distance_meters / 1000).toFixed(1))
        : null,
    totalDurationMin:
      data.total_duration_seconds != null
        ? Math.round(data.total_duration_seconds / 60)
        : null,
    orderedPlaces: (data.ordered_places || []).map((place) => ({
      contentId: place.content_id,
      title: place.title,
      latitude: place.latitude,
      longitude: place.longitude,
      visitOrder: place.visit_order,
    })),
    sections: data.sections || [],
    coordinates: Array.isArray(data.coordinates)
      ? data.coordinates.map(([longitude, latitude]) => [longitude, latitude])
      : [],
    excludedPlaces: (data.excluded_places || []).map((place) => ({
      contentId: place.content_id,
      title: place.title,
    })),
  };
}

export const getOptimizedRoute = getRoute;