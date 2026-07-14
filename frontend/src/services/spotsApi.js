// 팀 API 명세서 기준: GET /api/locations, /api/locations/{id}, /api/locations/search
// 백엔드 아직 배포 전이라 실패 시 호출부에서 에러를 잡아 안내 UI를 보여줘야 함.

import { getCategoryByContentTypeId } from '@/constants/categories'

const BASE = import.meta.env.VITE_API_BASE_URL || '/api'

function normalizeLocation(loc) {
  const contentTypeId = loc.contentTypeId ?? loc.content_type_id
  return {
    id: loc.id ?? loc.contentId ?? loc.content_id,
    contentId: String(loc.contentId ?? loc.content_id ?? loc.id ?? ''),
    title: loc.title,
    category: getCategoryByContentTypeId(contentTypeId) || loc.category || '관광지',
    address: loc.address || [loc.address1, loc.address2].filter(Boolean).join(' '),
    latitude: loc.latitude,
    longitude: loc.longitude,
    image: loc.thumbnail || loc.thumbnailSmall || loc.image || null,
  }
}

async function parseOrThrow(res, fallbackMessage) {
  if (!res.ok) {
    throw new Error(`${fallbackMessage} (${res.status})`)
  }
  return res.json()
}

export async function getSpots({ page = 1, size = 200 } = {}) {
  const res = await fetch(`${BASE}/locations?page=${page}&size=${size}`)
  const body = await parseOrThrow(res, '관광지 목록을 불러오지 못했습니다.')
  return (body.locations || []).map(normalizeLocation)
}

export async function searchSpots(keyword) {
  const res = await fetch(`${BASE}/locations/search?keyword=${encodeURIComponent(keyword)}`)
  const body = await parseOrThrow(res, '검색에 실패했습니다.')
  return (body.locations || []).map(normalizeLocation)
}

export async function getSpot(id) {
  const res = await fetch(`${BASE}/locations/${id}`)
  const body = await parseOrThrow(res, '상세 정보를 불러오지 못했습니다.')
  return normalizeLocation(body)
}
