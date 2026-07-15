import { ref } from 'vue'
import {
  deleteTrip,
  getSavedTrips,
  saveTrip,
  updateTrip,
} from '@/services/savedTripsStorage'

const savedTrips = ref(getSavedTrips())

function refresh() {
  savedTrips.value = getSavedTrips()
}

export function useSavedTrips() {
  function save(title, items) {
    const trip = saveTrip(title, items)
    refresh()
    return trip
  }

  function rename(id, title) {
    updateTrip(id, { title: title.trim() })
    refresh()
  }

  // "변경사항 저장" — 기존 저장 계획의 장소 목록만 최신 편집 내용으로 덮어쓴다.
  function updateItems(id, items) {
    const trip = updateTrip(id, { items })
    refresh()
    return trip
  }

  function remove(id) {
    deleteTrip(id)
    refresh()
  }

  return { savedTrips, save, rename, updateItems, remove, refresh }
}
