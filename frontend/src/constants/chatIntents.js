// 챗봇이 지원하는 고정 응답 형식 4가지. 자유 대화가 아니라 이 중 하나를 선택해서 진행한다.
// id는 백엔드 ChatRequestType(app/schemas/chat.py) 값과 반드시 동일해야 한다.
export const CHAT_INTENTS = [
  { id: 'travel_plan', label: '여행 일정 추천', icon: '🗓️' },
  { id: 'nearby_place', label: '주변 관광지 추천', icon: '📍' },
  { id: 'nearby_festival', label: '근처 축제·행사 추천', icon: '🎫' },
  { id: 'district_place', label: '구단위 관광지 추천', icon: '🏙️' },
]
