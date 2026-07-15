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
              <p v-if="linkedTrip" class="list-linked">✎ '{{ linkedTrip.title }}' 수정 중</p>
            </div>
            <div class="save-actions">
              <button
                v-if="linkedTrip"
                class="btn btn-primary btn-sm"
                type="button"
                @click="handleSaveChanges"
              >변경사항 저장</button>
              <button
                class="btn btn-sm"
                :class="linkedTrip ? 'btn-outline' : 'btn-primary'"
                type="button"
                @click="showSaveModal = true"
              >{{ linkedTrip ? '다른 이름으로 저장' : '저장하기' }}</button>
            </div>
          </div>

          <div class="search-card card">
            <div class="search-title-row">
              <h3 class="search-title">여행지 검색</h3>
              <span class="search-hint">장소 이름이나 주소로 찾기</span>
            </div>

            <div class="search-input-row">
              <input
                v-model="searchKeyword"
                class="search-input"
                type="text"
                placeholder="예: 해운대, 광안리"
                @keyup.enter="runSearch"
              />
              <button
                class="btn btn-primary btn-sm"
                type="button"
                :disabled="searchLoading"
                @click="runSearch"
              >
                검색
              </button>
            </div>

            <div v-if="searchLoading" class="search-status">검색 중...</div>
            <div v-else-if="searchError" class="search-status error">{{ searchError }}</div>

            <div v-else-if="searchResults.length" class="search-results">
              <button
                v-for="item in searchResults"
                :key="item.id"
                class="search-result-item"
                type="button"
                @click="addSearchedSpot(item)"
              >
                <div class="search-result-title">{{ item.title }}</div>
                <div class="search-result-meta">{{ item.address || item.category }}</div>
              </button>
            </div>

            <div v-else-if="hasSearched" class="search-status">검색 결과가 없어요.</div>
          </div>

          <div class="route-summary card">
            <div class="route-title-row">
              <span class="route-label">이동 순서</span>
              <span class="route-pill">실시간 경로</span>
            </div>
            <div class="route-sequence">{{ plan.map((s) => s.title).join(' → ') }}</div>
            <div class="route-metrics">
              <div class="metric-block">
                <span class="metric-label">총 거리</span>
                <strong>{{ route?.totalDistanceKm != null ? `${route.totalDistanceKm}km` : '계산 중' }}</strong>
              </div>
              <div class="metric-block">
                <span class="metric-label">총 소요</span>
                <strong>{{ route?.totalDurationMin != null ? `${route.totalDurationMin}분` : '계산 중' }}</strong>
              </div>
            </div>
            <div v-if="route?.sections?.length" class="section-list">
              <div v-for="(section, index) in route.sections" :key="`${section.from_content_id}-${section.to_content_id}`" class="section-item">
                <span class="section-step">{{ index + 1 }}</span>
                <div class="section-text">
                  <strong>{{ section.from_title }}</strong>
                  <span>→</span>
                  <strong>{{ section.to_title }}</strong>
                </div>
                <div class="section-meta">
                  <span>{{ formatDistance(section.distance_meters) }}</span>
                  <span>{{ formatDuration(section.duration_seconds) }}</span>
                </div>
              </div>
            </div>
            <p v-if="route?.excludedPlaces?.length" class="route-excluded">
              🚧 {{ route.excludedPlaces.map((p) => p.title).join(', ') }}은(는) 차량으로 접근 가능한 도로가 없어 경로에서 제외됐어요.
            </p>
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
      :existing-titles="savedTrips.map((t) => t.title)"
      @close="showSaveModal = false"
      @confirm="handleSaveTrip"
    />

    <Toast :visible="toastVisible" :message="toastMessage" />
  </main>
</template>

<script setup>
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import KakaoMap from '@/components/KakaoMap.vue'
import CategoryBadge from '@/components/CategoryBadge.vue'
import SaveTripModal from '@/components/SaveTripModal.vue'
import Toast from '@/components/Toast.vue'
import { useTravelPlan } from '@/composables/useTravelPlan'
import { useSavedTrips } from '@/composables/useSavedTrips'
import { getOptimizedRoute } from '@/services/routesApi'
import { getSpots } from '@/services/spotsApi'
import { formatEventDates } from '@/utils/formatEventDate'

const { plan, addSpot, removeSpot, moveSpot, isInPlan, linkedTripId, linkToTrip } = useTravelPlan()
const { savedTrips, save: saveTrip, updateItems } = useSavedTrips()

const mobileTab = ref('list')
const dragIndex = ref(null)
const route = ref(null)
const showSaveModal = ref(false)
const toastVisible = ref(false)
const toastMessage = ref('')
const searchKeyword = ref('')
const searchResults = ref([])
const searchLoading = ref(false)
const searchError = ref('')
const hasSearched = ref(false)
let toastTimer = null
let searchRequestId = 0

const linkedTrip = computed(
  () => savedTrips.value.find((trip) => trip.id === linkedTripId.value) || null,
)

function showToast(message) {
  toastMessage.value = message
  toastVisible.value = true
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => (toastVisible.value = false), 3000)
}

function handleSaveTrip(title) {
  try {
    const trip = saveTrip(title, plan.value)
    linkToTrip(trip.id)
    showSaveModal.value = false
    showToast(`'${title}' 계획이 저장되었어요.`)
  } catch (e) {
    console.error(e)
  }
}

function handleSaveChanges() {
  if (!linkedTripId.value) return
  updateItems(linkedTripId.value, plan.value)
  showToast(`'${linkedTrip.value?.title}' 계획의 변경사항이 저장되었어요.`)
}

function formatDistance(distanceMeters) {
  if (distanceMeters == null) return ''
  if (distanceMeters >= 1000) {
    return `${(distanceMeters / 1000).toFixed(1)}km`
  }
  return `${distanceMeters}m`
}

function formatDuration(durationSeconds) {
  if (durationSeconds == null) return ''
  const minutes = Math.round(durationSeconds / 60)
  return `${minutes}분`
}

function onDragStart(index) {
  dragIndex.value = index
}

function onDrop(index) {
  if (dragIndex.value === null || dragIndex.value === index) return
  moveSpot(dragIndex.value, index)
  dragIndex.value = null
}

async function runSearch() {
  const keyword = searchKeyword.value.trim()

  if (!keyword) {
    searchResults.value = []
    searchError.value = ''
    hasSearched.value = false
    return
  }

  const currentRequestId = ++searchRequestId
  searchLoading.value = true
  searchError.value = ''
  hasSearched.value = true

  try {
    const items = await getSpots({ keyword, limit: 10 })

    if (currentRequestId !== searchRequestId) return

    searchResults.value = items.filter((item) => !isInPlan(item.id))
  } catch (e) {
    if (currentRequestId !== searchRequestId) return

    searchResults.value = []
    searchError.value = '검색에 실패했어요.'
    console.error('여행지 검색 실패:', e)
  } finally {
    if (currentRequestId === searchRequestId) {
      searchLoading.value = false
    }
  }
}

function addSearchedSpot(spot) {
  if (isInPlan(spot.id)) {
    searchResults.value = searchResults.value.filter((item) => item.id !== spot.id)
    return
  }

  addSpot(spot)
  searchResults.value = searchResults.value.filter((item) => item.id !== spot.id)
  showToast(`${spot.title} 이(가) 계획에 추가되었어요.`)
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

watch(
  plan,
  () => {
    searchResults.value = searchResults.value.filter((item) => !isInPlan(item.id))
  },
  { deep: true },
)

onBeforeUnmount(() => {
  clearTimeout(toastTimer)
  searchRequestId += 1
})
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
.list-linked {
  font-size: 0.78rem;
  color: var(--primary);
  margin-top: 4px;
  font-weight: 600;
}
.save-actions {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 6px;
  flex-shrink: 0;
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

.search-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 14px;
}
.search-title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.search-title {
  margin: 0;
  font-size: 0.95rem;
}
.search-hint {
  color: var(--ink-sub);
  font-size: 0.72rem;
}
.search-input-row {
  display: flex;
  gap: 8px;
}
.search-input {
  flex: 1;
  min-width: 0;
  padding: 10px 12px;
  border: 1px solid var(--border);
  border-radius: 10px;
  font: inherit;
  font-size: 0.9rem;
}
.search-input:focus {
  border-color: var(--primary);
  outline: 2px solid rgba(28, 122, 147, 0.18);
}
.search-status {
  color: var(--ink-sub);
  font-size: 0.8rem;
}
.search-status.error {
  color: var(--danger, #d9480f);
}
.search-results {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 220px;
  overflow-y: auto;
}
.search-result-item {
  padding: 10px 12px;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: #fff;
  cursor: pointer;
  text-align: left;
}
.search-result-item:hover {
  border-color: var(--primary);
  background: var(--surface, #f8fafc);
}
.search-result-title {
  margin-bottom: 2px;
  font-size: 0.9rem;
  font-weight: 700;
}
.search-result-meta {
  overflow: hidden;
  color: var(--ink-sub);
  font-size: 0.78rem;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.route-summary {
  padding: 14px;
  background: linear-gradient(135deg, #f4fff7 0%, #eefbf2 100%);
  border: 1px solid #bfe7c9;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.7);
  font-size: 0.85rem;
}
.route-title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
}
.route-label {
  font-weight: 800;
  color: #1f7a41;
}
.route-pill {
  background: #2ecc71;
  color: #fff;
  padding: 3px 8px;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 700;
}
.route-sequence {
  font-weight: 700;
  color: var(--ink);
  margin-bottom: 10px;
  line-height: 1.5;
}
.route-metrics {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
  margin-bottom: 10px;
}
.metric-block {
  background: rgba(255, 255, 255, 0.85);
  border-radius: 10px;
  padding: 8px 10px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.metric-label {
  font-size: 0.72rem;
  color: var(--ink-sub);
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
.section-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.section-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  background: rgba(255, 255, 255, 0.8);
  border-radius: 10px;
  padding: 8px 10px;
}
.section-step {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: #2ecc71;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.72rem;
  font-weight: 700;
  flex-shrink: 0;
}
.section-text {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
  font-size: 0.78rem;
}
.section-text strong {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.section-meta {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 2px;
  font-size: 0.72rem;
  color: var(--ink-sub);
  white-space: nowrap;
}
.route-excluded {
  font-size: 0.75rem;
  color: var(--accent-dark);
  background: rgba(255, 255, 255, 0.8);
  border-radius: 8px;
  padding: 6px 10px;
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
