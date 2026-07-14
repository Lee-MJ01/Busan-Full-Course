import { ref, watch } from 'vue'

const STORAGE_KEY = 'Busan Full-Course_travel_plan'

function load() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    return raw ? JSON.parse(raw) : []
  } catch {
    return []
  }
}

const plan = ref(load())

watch(
  plan,
  (value) => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(value))
  },
  { deep: true },
)

export function useTravelPlan() {
  function addSpot(spot) {
    if (plan.value.some((s) => s.id === spot.id)) return
    plan.value.push(spot)
  }

  function removeSpot(id) {
    plan.value = plan.value.filter((s) => s.id !== id)
  }

  function moveSpot(fromIndex, toIndex) {
    if (toIndex < 0 || toIndex >= plan.value.length) return
    const items = [...plan.value]
    const [moved] = items.splice(fromIndex, 1)
    items.splice(toIndex, 0, moved)
    plan.value = items
  }

  function isInPlan(id) {
    return plan.value.some((s) => s.id === id)
  }

  function clearPlan() {
    plan.value = []
  }

  return { plan, addSpot, removeSpot, moveSpot, isInPlan, clearPlan }
}
