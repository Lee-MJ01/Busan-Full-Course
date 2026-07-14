// 백엔드 posts/schemas.py VALID_CATEGORIES 와 반드시 동일하게 유지
export const CATEGORIES = [
  { id: '관광지', label: '관광지', icon: '📍', color: '#2F80ED', bg: '#E8F2FD' },
  { id: '레포츠', label: '레포츠', icon: '🏄', color: '#14B8A6', bg: '#E3F8F3' },
  { id: '문화시설', label: '문화시설', icon: '🏛️', color: '#7C5CFC', bg: '#EFEAFB' },
  { id: '쇼핑', label: '쇼핑', icon: '🛍️', color: '#E0559D', bg: '#FDEAF1' },
  { id: '숙박', label: '숙박', icon: '🛏️', color: '#6366F1', bg: '#EAEAFB' },
  { id: '여행코스', label: '여행 코스', icon: '🧭', color: '#F2994A', bg: '#FDECE0' },
  { id: '축제공연행사', label: '축제·공연행사', icon: '🎫', color: '#EB5757', bg: '#FDEAEA' },
  { id: '잡담', label: '잡담', icon: '💬', color: '#6B7280', bg: '#EEF1F4' },
]

const CATEGORY_MAP = Object.fromEntries(CATEGORIES.map((c) => [c.id, c]))

export function getCategory(id) {
  return CATEGORY_MAP[id] || { id, label: id, icon: '•', color: '#6B7280', bg: '#EEF1F4' }
}
