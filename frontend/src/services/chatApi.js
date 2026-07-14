// 팀 API 명세서 기준: POST /api/chat (관광지 추천, 축제, 게시글 검색 등 의도 분석 후 응답)

const BASE = import.meta.env.VITE_API_BASE_URL || '/api'

export async function sendChatMessage(message) {
  const res = await fetch(`${BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message }),
  })

  if (!res.ok) {
    throw new Error(`챗봇 응답에 실패했습니다. (${res.status})`)
  }

  return res.json() // { intent, answer, recommendations }
}
