// 팀 API 명세서 기준: POST /api/routes (선택한 관광지들의 최적 이동 경로 계산)

const BASE = import.meta.env.VITE_API_BASE_URL || '/api'

export async function getOptimizedRoute(spots, { optimizationType = 'NEAREST_NEIGHBOR' } = {}) {
  if (spots.length < 2) return null

  const contentIds = spots.map((s) => s.contentId || String(s.id))
  const res = await fetch(`${BASE}/routes`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ contentIds, startContentId: contentIds[0], optimizationType }),
  })

  if (!res.ok) {
    throw new Error(`경로 계산에 실패했습니다. (${res.status})`)
  }

  const body = await res.json()
  const data = body.data || body

  return {
    totalDistanceKm: data.totalDistanceKm,
    orderedPlaces: data.orderedPlaces || [],
    coordinates: (data.polyline || []).map((p) => [p.longitude, p.latitude]),
  }
}
