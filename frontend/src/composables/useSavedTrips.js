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

  function remove(id) {
    deleteTrip(id)
    refresh()
  }

  return { savedTrips, save, rename, remove, refresh }
}
