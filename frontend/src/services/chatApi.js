// POST /api/chat — 자유 대화가 아니라 고정된 intent(여행 일정 / 주변 관광지 / 근처 축제 / 구단위 관광지) 기반 추천.
// 실제 추천 로직(DB 조회 등)은 백엔드 app/services/chat_service.py 에서 팀원이 채워 넣는다.

const BASE = import.meta.env.VITE_API_BASE_URL || '/api'

export async function sendChatMessage(intent, params = {}) {
  const res = await fetch(`${BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ intent, params }),
  })

  if (!res.ok) {
    throw new Error(`챗봇 응답에 실패했습니다. (${res.status})`)
  }

  return res.json() // { intent, answer, recommendations }
}
