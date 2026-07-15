<template>
  <main class="page">
    <div class="page-bar container">
      <h1>지도 탐색</h1>
      <div class="page-bar-actions">
        <button
          v-if="plan.length"
          class="btn btn-outline btn-sm"
          type="button"
          @click="handleReset"
        >초기화</button>
        <RouterLink to="/plan" class="btn btn-accent btn-sm">
          이번 계획 {{ plan.length }}곳 담기 →
        </RouterLink>
      </div>
    </div>

    <div class="map-wrap">
      <div class="filter-panel card">
        <button
          v-for="cat in CATEGORIES"
          :key="cat.id"
          class="chip"
          :class="{ active: activeCategories.has(cat.id) }"
          type="button"
          @click="toggleCategory(cat.id)"
        >{{ cat.icon }} {{ cat.label }}</button>
      </div>

      <div v-if="loading && !hasLoadedOnce" class="state-overlay">불러오는 중...</div>
      <div v-else-if="error && !hasLoadedOnce" class="state-overlay">
        {{ error }}
        <button class="btn btn-outline btn-sm" type="button" @click="fetchSpots()">다시 시도</button>
      </div>

      <KakaoMap
        :spots="filteredSpots"
        :auto-fit="false"
        @spot-click="selectSpot"
        @bounds-change="handleBoundsChange"
      />

      <transition name="pop">
        <div v-if="selected" class="spot-card card">
          <button class="close-btn" type="button" aria-label="닫기" @click="selected = null">✕</button>
          <CategoryBadge :category="selected.category" />
          <div v-if="selected.image" class="spot-image-wrap">
            <img
              class="spot-image"
              :src="selected.image"
              :alt="selected.title"
              @error="(event) => (event.target.style.display = 'none')"
            />
          </div>
          <h3 class="spot-title">{{ selected.title }}</h3>
          <p class="spot-address">{{ selected.address }}</p>
          <p v-if="detailLoading" class="spot-dates">상세 정보 불러오는 중...</p>
          <p v-else-if="isFestival(selected) && selected.eventStartDate" class="spot-dates">📅 {{ formatEventDates(selected.eventStartDate, selected.eventEndDate) }}</p>
          <button
            class="btn btn-sm"
            :class="isInPlan(selected.id) ? 'btn-outline added' : 'btn-primary'"
            type="button"
            @click="handleAdd(selected)"
          >
            {{ isInPlan(selected.id) ? '✓ 여행 계획에 추가됨' : '+ 여행 계획에 추가' }}
          </button>
        </div>
      </transition>

      <Toast
        :visible="toastVisible"
        :message="toastMessage"
        action-label="이번 계획 보기"
        @action="$router.push('/plan')"
      />
    </div>

    <section v-if="plan.length" class="plan-preview container">
      <h2 class="plan-preview-title">담은 장소 {{ plan.length }}곳</h2>
      <TransitionGroup name="plan-card" tag="div" class="plan-track">
        <div v-for="(spot, index) in plan" :key="spot.id" class="plan-card-wrap">
          <div class="plan-card card">
            <button class="plan-card-remove" type="button" aria-label="삭제" @click="removeSpot(spot.id)">✕</button>
            <CategoryBadge :category="spot.category" />
            <strong class="plan-card-title">{{ spot.title }}</strong>
            <span class="plan-card-address">{{ spot.address }}</span>
          </div>
          <span v-if="index < plan.length - 1" class="plan-arrow">→</span>
        </div>
      </TransitionGroup>
    </section>
  </main>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import KakaoMap from '@/components/KakaoMap.vue'
import CategoryBadge from '@/components/CategoryBadge.vue'
import Toast from '@/components/Toast.vue'
import { CATEGORIES } from '@/constants/categories'
import { getSpot, getSpots } from '@/services/spotsApi'
import { useTravelPlan } from '@/composables/useTravelPlan'
import { formatEventDates } from '@/utils/formatEventDate'

const FESTIVAL_CATEGORY = '축제공연행사'

const { plan, addSpot, removeSpot, isInPlan, clearPlan } = useTravelPlan()

const spots = ref([])
const loading = ref(false)
const error = ref('')
const activeCategories = ref(new Set())
const selected = ref(null)
const detailLoading = ref(false)
const toastVisible = ref(false)
const toastMessage = ref('')
let toastTimer = null
let requestTimer = null
let lastFetchKey = ''
let currentBounds = null
const hasLoadedOnce = ref(false)

const filteredSpots = computed(() => {
  if (!activeCategories.value.size) return spots.value
  return spots.value.filter((s) => activeCategories.value.has(s.category))
})

function toggleCategory(id) {
  const next = new Set(activeCategories.value)
  next.has(id) ? next.delete(id) : next.add(id)
  activeCategories.value = next
  handleBoundsChange(currentBounds)
}

function isFestival(spot) {
  return spot?.category === FESTIVAL_CATEGORY
}

async function selectSpot(spot) {
  selected.value = spot

  const needsDetail = !spot.image || (isFestival(spot) && !spot.eventStartDate)
  if (!needsDetail) return

  detailLoading.value = true
  try {
    const detail = await getSpot(spot.contentId)
    if (selected.value?.contentId === spot.contentId) {
      selected.value = { ...selected.value, ...detail }
    }
  } catch (e) {
    console.error(e)
  } finally {
    detailLoading.value = false
  }
}

function handleReset() {
  if (!window.confirm('담아둔 장소를 모두 비울까요?')) return
  clearPlan()
}

function handleAdd(spot) {
  if (isInPlan(spot.id)) return
  addSpot(spot)
  toastMessage.value = `${spot.title} 이(가) 계획에 추가되었어요.`
  toastVisible.value = true
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => (toastVisible.value = false), 3000)
}

function boundsKey(bounds, categories) {
  return `${categories.sort().join(',')}::${bounds.minLat.toFixed(4)}:${bounds.maxLat.toFixed(4)}:${bounds.minLng.toFixed(4)}:${bounds.maxLng.toFixed(4)}`
}

function handleBoundsChange(bounds) {
  if (!bounds) return

  currentBounds = bounds
  const categories = activeCategories.value.size
    ? Array.from(activeCategories.value)
    : CATEGORIES.map((category) => category.id)
  const nextKey = boundsKey(bounds, categories)

  if (nextKey === lastFetchKey) return

  clearTimeout(requestTimer)
  requestTimer = setTimeout(() => {
    fetchSpots(bounds)
  }, 500)
}

async function fetchSpots(bounds = currentBounds) {
  if (!bounds) return

  const categories = activeCategories.value.size
    ? Array.from(activeCategories.value)
    : CATEGORIES.map((category) => category.id)

  const nextKey = boundsKey(bounds, categories)
  if (nextKey === lastFetchKey) return

  lastFetchKey = nextKey
  if (!hasLoadedOnce.value) {
    loading.value = true
  }
  error.value = ''

  try {
    const results = await Promise.all(
      categories.map((category) => getSpots({ category, bounds, limit: 15 })),
    )

    const combined = results.flat()
    const uniqueSpots = Array.from(new Map(combined.map((spot) => [spot.id, spot])).values())
    spots.value = uniqueSpots
  } catch (e) {
    error.value = '관광지 데이터를 불러오지 못했어요. 백엔드 연동 대기 중일 수 있어요.'
    console.error(e)
  } finally {
    hasLoadedOnce.value = true
    loading.value = false
  }
}

onMounted(() => {
  handleBoundsChange({
    minLat: 33.0,
    maxLat: 35.8,
    minLng: 128.5,
    maxLng: 130.0,
  })
})

onBeforeUnmount(() => {
  clearTimeout(requestTimer)
  clearTimeout(toastTimer)
})
</script>

<style scoped>
.page {
  padding-bottom: 40px;
}
.page-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px;
}
.page-bar-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}
.map-wrap {
  position: relative;
  height: 560px;
  margin: 0 24px;
  border-radius: var(--radius);
  overflow: hidden;
  border: 1px solid var(--border);
}
.filter-panel {
  position: absolute;
  top: 14px;
  left: 14px;
  z-index: 10;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  padding: 10px;
  max-width: 320px;
  background: rgba(255, 255, 255, 0.95);
}
.spot-card {
  position: absolute;
  top: 14px;
  right: 14px;
  z-index: 10;
  width: 280px;
  padding: 16px;
}
.state-overlay {
  position: absolute;
  inset: 0;
  z-index: 15;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  background: rgba(244, 247, 250, 0.92);
  color: var(--ink-sub);
  font-size: 0.9rem;
  text-align: center;
  padding: 24px;
}
.close-btn {
  position: absolute;
  top: 8px;
  right: 10px;
  border: none;
  background: transparent;
  cursor: pointer;
  color: var(--ink-sub);
}
.spot-image-wrap {
  width: 100%;
  min-height: 120px;
  border-radius: 10px;
  overflow: hidden;
  margin: 8px 0 10px;
  background: linear-gradient(135deg, #f4f7fa 0%, #e8eef5 100%);
}
.spot-image {
  width: 100%;
  height: 120px;
  object-fit: cover;
  display: block;
}
.spot-title {
  font-size: 1rem;
  margin: 8px 0 4px;
}
.spot-address {
  font-size: 0.8rem;
  margin-bottom: 12px;
}
.spot-dates {
  font-size: 0.8rem;
  color: var(--ink-sub);
  margin: -4px 0 12px;
}
.added {
  color: var(--primary);
  border-color: var(--primary);
}
.pop-enter-active,
.pop-leave-active {
  transition: opacity 0.15s, transform 0.15s;
}
.pop-enter-from,
.pop-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

.plan-preview {
  padding: 28px 24px 8px;
}
.plan-preview-title {
  font-size: 1rem;
  text-align: center;
  margin-bottom: 16px;
}
.plan-track {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 10px;
  row-gap: 18px;
}
.plan-card-wrap {
  display: flex;
  align-items: center;
  gap: 10px;
}
.plan-card {
  position: relative;
  width: 168px;
  padding: 14px 12px;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 6px;
}
.plan-card-remove {
  position: absolute;
  top: 6px;
  right: 8px;
  border: none;
  background: transparent;
  color: var(--ink-sub);
  cursor: pointer;
  font-size: 0.75rem;
  padding: 2px;
}
.plan-card-remove:hover {
  color: var(--danger);
}
.plan-card-title {
  width: 100%;
  font-size: 0.88rem;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.plan-card-address {
  width: 100%;
  font-size: 0.72rem;
  color: var(--ink-sub);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.plan-arrow {
  color: var(--ink-sub);
  font-weight: 700;
  flex-shrink: 0;
}
.plan-card-enter-active,
.plan-card-leave-active {
  transition: opacity 0.25s, transform 0.25s;
}
.plan-card-enter-from,
.plan-card-leave-to {
  opacity: 0;
  transform: scale(0.85);
}
.plan-card-move {
  transition: transform 0.25s;
}

@media (max-width: 720px) {
  .map-wrap {
    margin: 0 16px;
    height: 480px;
  }
  .filter-panel {
    max-width: calc(100% - 28px);
  }
  .spot-card {
    left: 14px;
    width: auto;
  }
  .plan-card {
    width: 140px;
  }
}
</style>
