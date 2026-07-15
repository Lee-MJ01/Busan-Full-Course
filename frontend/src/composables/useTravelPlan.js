import { ref } from 'vue'
import {
  addPlaceToPlan,
  createPlan,
  deletePlan,
  getPlan,
  removePlaceFromPlan,
  reorderPlanItems,
  replacePlanItems,
  setLinkedTripId,
} from '@/services/travelPlanStorage'

// place 브랜치의 sessionStorage 여행 계획 저장소는 이름 있는 다중 계획을 지원하지만,
// 현재 UI는 계획 1개만 다루므로 고정 이름 하나로 감싼다.
const PLAN_NAME = 'LocalHub 여행 계획'

function ensurePlan() {
  return getPlan(PLAN_NAME) || createPlan(PLAN_NAME)
}

// travelPlanStorage 아이템은 contentId를 키로 쓰므로, 우리 컴포넌트가 기대하는 id 별칭을 붙인다.
function withIdAlias(storedPlan) {
  return storedPlan.items.map((item) => ({ ...item, id: item.contentId }))
}

function stripIdAlias(items) {
  return items.map(({ id, ...rest }) => rest)
}

const initialPlan = ensurePlan()
const plan = ref(withIdAlias(initialPlan))
// 현재 편집 중인 계획이 저장된 여행 계획(useSavedTrips) 중 어떤 것과 연결돼 있는지.
// 연결돼 있으면 "변경사항 저장"으로 바로 덮어쓸 수 있다.
const linkedTripId = ref(initialPlan.linkedTripId ?? null)

export function useTravelPlan() {
  function addSpot(spot) {
    try {
      const updated = addPlaceToPlan(PLAN_NAME, {
        content_id: spot.contentId || spot.id,
        title: spot.title,
        category: spot.category,
        content_type_id: spot.contentTypeId,
        content_type_name: spot.category,
        district: spot.district,
        address: spot.address,
        latitude: spot.latitude,
        longitude: spot.longitude,
        thumbnail_url: spot.image,
        event_start_date: spot.eventStartDate,
        event_end_date: spot.eventEndDate,
      })
      plan.value = withIdAlias(updated)
    } catch (e) {
      console.error(e)
    }
  }

  function removeSpot(id) {
    plan.value = withIdAlias(removePlaceFromPlan(PLAN_NAME, id))
  }

  function moveSpot(fromIndex, toIndex) {
    if (toIndex < 0 || toIndex >= plan.value.length) return
    const items = [...plan.value]
    const [moved] = items.splice(fromIndex, 1)
    items.splice(toIndex, 0, moved)
    plan.value = withIdAlias(reorderPlanItems(PLAN_NAME, stripIdAlias(items)))
  }

  function isInPlan(id) {
    return plan.value.some((s) => s.id === id)
  }

  function clearPlan() {
    deletePlan(PLAN_NAME)
    plan.value = withIdAlias(createPlan(PLAN_NAME))
    linkedTripId.value = null
  }

  // 저장된 여행 계획을 불러와 현재 편집 중인 계획을 덮어쓴다.
  // tripId를 넘기면 이후 "변경사항 저장"으로 해당 저장 계획을 바로 업데이트할 수 있게 연결된다.
  function loadTrip(items, tripId = null) {
    plan.value = withIdAlias(
      replacePlanItems(PLAN_NAME, stripIdAlias(items), tripId),
    )
    linkedTripId.value = tripId
  }

  // 새로 저장된 계획과 현재 편집 중인 계획을 연결한다 (저장하기 성공 직후 호출).
  function linkToTrip(tripId) {
    setLinkedTripId(PLAN_NAME, tripId)
    linkedTripId.value = tripId
  }

  return {
    plan,
    addSpot,
    removeSpot,
    moveSpot,
    isInPlan,
    clearPlan,
    loadTrip,
    linkedTripId,
    linkToTrip,
  }
}
