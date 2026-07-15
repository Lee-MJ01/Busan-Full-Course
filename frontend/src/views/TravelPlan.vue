<template>
  <main class="page">
    <div class="page-bar container">
      <h1>여행 계획</h1>
      <div class="page-bar-actions">
        <RouterLink to="/plan/saved" class="btn btn-outline btn-sm">저장된 계획 보기</RouterLink>
        <RouterLink to="/map" class="btn btn-outline btn-sm">지도로 돌아가기</RouterLink>
      </div>
    </div>

    <div class="tabs">
      <button class="tab" :class="{ active: mobileTab === 'list' }" type="button" @click="mobileTab = 'list'">목록</button>
      <button class="tab" :class="{ active: mobileTab === 'map' }" type="button" @click="mobileTab = 'map'">지도</button>
    </div>

    <div class="plan-body">
      <section class="list-pane" :class="{ 'mobile-hide': mobileTab !== 'list' }">
        <div v-if="!plan.length" class="empty-state card">
          아직 담은 장소가 없어요.
          <RouterLink to="/map" class="btn btn-primary btn-sm add-link">+ 지도에서 장소 담기</RouterLink>
        </div>

        <template v-else>
          <div class="list-header">
            <div>
              <h2 class="list-title">내 여행 계획</h2>
              <p class="list-subtitle">총 {{ plan.length }}곳 · 순서를 드래그로 바꿀 수 있어요</p>
            </div>
            <button class="btn btn-primary btn-sm" type="button" @click="showSaveModal = true">저장하기</button>
          </div>

          <div class="route-summary card">
            <span class="route-label">이동 순서</span>
            {{ plan.map((s) => s.title).join(' → ') }}
            <span v-if="route?.totalDistanceKm != null" class="route-distance">
              · 총 {{ route.totalDistanceKm }}km
            </span>
          </div>

          <ul class="spot-list">
            <li
              v-for="(spot, index) in plan"
              :key="spot.id"
              class="spot-item card"
              draggable="true"
              @dragstart="onDragStart(index)"
              @dragover.prevent
              @drop="onDrop(index)"
            >
              <span class="order-badge">{{ index + 1 }}</span>
              <div class="spot-info">
                <div class="spot-title-row">
                  <strong>{{ spot.title }}</strong>
                  <CategoryBadge :category="spot.category" />
                </div>
                <div class="spot-address">{{ spot.address }}</div>
                <div v-if="spot.eventStartDate" class="spot-dates">📅 {{ formatEventDates(spot.eventStartDate, spot.eventEndDate) }}</div>
              </div>
              <div class="spot-actions">
                <button class="icon-btn" type="button" title="위로" :disabled="index === 0" @click="moveSpot(index, index - 1)">▲</button>
                <button class="icon-btn" type="button" title="아래로" :disabled="index === plan.length - 1" @click="moveSpot(index, index + 1)">▼</button>
                <button class="icon-btn danger" type="button" title="삭제" @click="removeSpot(spot.id)">✕</button>
              </div>
            </li>
          </ul>

          <RouterLink to="/map" class="btn btn-outline add-more">+ 지도에서 장소 더 담기</RouterLink>
        </template>
      </section>

      <section class="map-pane" :class="{ 'mobile-hide': mobileTab !== 'map' }">
        <KakaoMap :spots="plan" :route="route" numbered />
      </section>
    </div>

    <SaveTripModal
      :visible="showSaveModal"
      :spots="plan"
      @close="showSaveModal = false"
      @confirm="handleSaveTrip"
    />

    <Toast :visible="toastVisible" :message="toastMessage" />
  </main>
</template>

<script setup>
import { ref, watch } from 'vue'
import KakaoMap from '@/components/KakaoMap.vue'
import CategoryBadge from '@/components/CategoryBadge.vue'
import SaveTripModal from '@/components/SaveTripModal.vue'
import Toast from '@/components/Toast.vue'
import { useTravelPlan } from '@/composables/useTravelPlan'
import { useSavedTrips } from '@/composables/useSavedTrips'
import { getOptimizedRoute } from '@/services/routesApi'
import { formatEventDates } from '@/utils/formatEventDate'

const { plan, removeSpot, moveSpot } = useTravelPlan()
const { save: saveTrip } = useSavedTrips()

const mobileTab = ref('list')
const dragIndex = ref(null)
const route = ref(null)
const showSaveModal = ref(false)
const toastVisible = ref(false)
const toastMessage = ref('')
let toastTimer = null

function handleSaveTrip(title) {
  saveTrip(title, plan.value)
  showSaveModal.value = false
  toastMessage.value = `'${title}' 계획이 저장되었어요.`
  toastVisible.value = true
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => (toastVisible.value = false), 3000)
}

function onDragStart(index) {
  dragIndex.value = index
}

function onDrop(index) {
  if (dragIndex.value === null || dragIndex.value === index) return
  moveSpot(dragIndex.value, index)
  dragIndex.value = null
}

// 백엔드 라우팅 API 실패 시 KakaoMap이 직선 경로로 대체 표시함
async function fetchRoute() {
  if (plan.value.length < 2) {
    route.value = null
    return
  }
  try {
    route.value = await getOptimizedRoute(plan.value)
  } catch (e) {
    route.value = null
    console.error(e)
  }
}

watch(plan, fetchRoute, { immediate: true, deep: true })
</script>

<style scoped>
.page {
  position: relative;
  padding-bottom: 48px;
}
.page-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px 10px;
}
.page-bar-actions {
  display: flex;
  gap: 8px;
}
.list-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}
.list-title {
  font-size: 1rem;
}
.list-subtitle {
  font-size: 0.8rem;
  color: var(--ink-sub);
  margin-top: 2px;
}
.tabs {
  display: none;
  gap: 8px;
  padding: 0 16px 12px;
}
.tab {
  flex: 1;
  padding: 8px;
  border: none;
  border-bottom: 2px solid var(--border);
  background: transparent;
  font-weight: 700;
  color: var(--ink-sub);
  cursor: pointer;
}
.tab.active {
  color: var(--primary);
  border-color: var(--primary);
}
.plan-body {
  display: grid;
  grid-template-columns: 380px 1fr;
  gap: 0;
  min-height: 560px;
  margin: 0 24px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
}
.list-pane {
  padding: 18px;
  background: var(--surface);
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.route-summary {
  padding: 12px 14px;
  background: #fdece0;
  border-color: transparent;
  font-size: 0.85rem;
}
.route-label {
  font-weight: 700;
  color: var(--accent-dark);
  margin-right: 8px;
}
.route-distance {
  color: var(--accent-dark);
  font-weight: 600;
}
.spot-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.spot-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 12px;
  cursor: grab;
}
.order-badge {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: var(--primary);
  color: #fff;
  font-size: 0.75rem;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.spot-info {
  flex: 1;
  min-width: 0;
}
.spot-title-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}
.spot-address {
  font-size: 0.8rem;
  color: var(--ink-sub);
}
.spot-dates {
  font-size: 0.8rem;
  color: var(--ink-sub);
  margin-top: 2px;
}
.spot-actions {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.icon-btn {
  border: none;
  background: transparent;
  color: var(--ink-sub);
  cursor: pointer;
  font-size: 0.75rem;
  padding: 2px 4px;
}
.icon-btn:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}
.icon-btn.danger:hover {
  color: var(--danger);
}
.add-more {
  align-self: stretch;
  justify-content: center;
}
.add-link {
  margin-top: 12px;
}
.map-pane {
  min-height: 400px;
}

@media (max-width: 860px) {
  .tabs {
    display: flex;
  }
  .plan-body {
    grid-template-columns: 1fr;
    margin: 0 16px;
  }
  .mobile-hide {
    display: none;
  }
  .map-pane {
    height: 460px;
  }
}
</style>
