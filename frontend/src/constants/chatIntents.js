// 챗봇이 지원하는 고정 응답 형식 4가지. 자유 대화가 아니라 이 중 하나를 선택해서 진행한다.
export const CHAT_INTENTS = [
  { id: 'itinerary', label: '여행 일정 추천', icon: '🗓️' },
  { id: 'nearby_attractions', label: '주변 관광지 추천', icon: '📍' },
  { id: 'nearby_festivals', label: '근처 축제·행사 추천', icon: '🎫' },
  { id: 'district_attractions', label: '구단위 관광지 추천', icon: '🏙️' },
]

export const ITINERARY_DURATIONS = ['당일치기', '1박 2일', '2박 3일', '3박 4일 이상']
