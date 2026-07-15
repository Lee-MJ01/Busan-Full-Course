// POST /api/chat — 자유 대화가 아니라 고정된 type(여행 일정 / 주변 관광지 / 근처 축제 / 구단위 관광지) 기반 추천.
// 백엔드(app/schemas/chat.py)는 { type, message, latitude?, longitude?, district? } 를 받아
// { type, message, places } (ChatResponse) 또는 { type, message, days } (TravelResponse) 를 반환한다.
// travel_plan은 TravelResponse(days: 일자별 장소), 나머지는 ChatResponse(places: 장소 목록)로 채워진다.

const BASE = import.meta.env.VITE_API_BASE_URL || '/api'

export async function sendChatMessage({ type, message, latitude, longitude, district } = {}) {
  const res = await fetch(`${BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ type, message, latitude, longitude, district }),
  })

  if (!res.ok) {
    throw new Error(`챗봇 응답에 실패했습니다. (${res.status})`)
  }

  return res.json() // { type, message, places } | { type, message, days }
}
