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
        >
          초기화
        </button>

        <RouterLink
          to="/plan"
          class="btn btn-accent btn-sm"
        >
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
          :class="{
            active: activeCategories.has(cat.id),
          }"
          type="button"
          @click="toggleCategory(cat.id)"
        >
          {{ cat.icon }} {{ cat.label }}
        </button>
      </div>

      <div
        v-if="loading && !hasLoadedOnce"
        class="state-overlay"
      >
        불러오는 중...
      </div>

      <div
        v-else-if="error && !hasLoadedOnce"
        class="state-overlay"
      >
        {{ error }}

        <button
          class="btn btn-outline btn-sm"
          type="button"
          @click="fetchSpots"
        >
          다시 시도
        </button>
      </div>

      <KakaoMap
        :spots="filteredSpots"
        @spot-click="selectSpot"
        @bounds-change="handleBoundsChange"
      />

      <transition name="pop">
        <div
          v-if="selected"
          class="spot-card card"
        >
          <button
            class="close-btn"
            type="button"
            aria-label="닫기"
            @click="selected = null"
          >
            ✕
          </button>

          <CategoryBadge
            :category="selected.category"
          />

          <div
            v-if="selected.image"
            class="spot-image-wrap"
          >
            <img
              class="spot-image"
              :src="selected.image"
              :alt="selected.title"
              @error="handleImageError"
            />
          </div>

          <h3 class="spot-title">
            {{ selected.title }}
          </h3>

          <p class="spot-address">
            {{ selected.address || '주소 정보 없음' }}
          </p>

          <p
            v-if="detailLoading"
            class="spot-dates"
          >
            상세 정보 불러오는 중...
          </p>

          <p
            v-else-if="
              isFestival(selected) &&
              selected.eventStartDate
            "
            class="spot-dates"
          >
            📅
            {{
              formatEventDates(
                selected.eventStartDate,
                selected.eventEndDate,
              )
            }}
          </p>

          <button
            class="btn btn-sm"
            :class="
              isInPlan(selected.id)
                ? 'btn-outline added'
                : 'btn-primary'
            "
            type="button"
            @click="handleAdd(selected)"
          >
            {{
              isInPlan(selected.id)
                ? '✓ 여행 계획에 추가됨'
                : '+ 여행 계획에 추가'
            }}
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

    <p
      v-if="error && hasLoadedOnce"
      class="refresh-error container"
    >
      {{ error }}
    </p>

    <section
      v-if="plan.length"
      class="plan-preview container"
    >
      <h2 class="plan-preview-title">
        담은 장소 {{ plan.length }}곳
      </h2>

      <TransitionGroup
        name="plan-card"
        tag="div"
        class="plan-track"
      >
        <div
          v-for="(spot, index) in plan"
          :key="spot.id"
          class="plan-card-wrap"
        >
          <div class="plan-card card">
            <button
              class="plan-card-remove"
              type="button"
              aria-label="삭제"
              @click="removeSpot(spot.id)"
            >
              ✕
            </button>

            <CategoryBadge
              :category="spot.category"
            />

            <strong class="plan-card-title">
              {{ spot.title }}
            </strong>

            <span class="plan-card-address">
              {{ spot.address || '주소 정보 없음' }}
            </span>
          </div>

          <span
            v-if="index < plan.length - 1"
            class="plan-arrow"
          >
            →
          </span>
        </div>
      </TransitionGroup>
    </section>
  </main>
</template>

<script setup>
import {
  computed,
  onBeforeUnmount,
  ref,
} from 'vue'

import KakaoMap from '@/components/KakaoMap.vue'
import CategoryBadge from '@/components/CategoryBadge.vue'
import Toast from '@/components/Toast.vue'

import { CATEGORIES } from '@/constants/categories'
import { useTravelPlan } from '@/composables/useTravelPlan'
import { getSpot, getSpots } from '@/services/spotsApi'
import { formatEventDates } from '@/utils/formatEventDate'

const FESTIVAL_CATEGORY = '축제공연행사'

const {
  plan,
  addSpot,
  removeSpot,
  isInPlan,
  clearPlan,
} = useTravelPlan()

const spots = ref([])
const loading = ref(false)
const error = ref('')
const activeCategories = ref(new Set())

const selected = ref(null)
const detailLoading = ref(false)

const toastVisible = ref(false)
const toastMessage = ref('')

const hasLoadedOnce = ref(false)

let currentBounds = null
let lastFetchKey = ''
let requestTimer = null
let toastTimer = null
let requestSequence = 0

const filteredSpots = computed(() => {
  if (!activeCategories.value.size) {
    return spots.value
  }

  return spots.value.filter((spot) =>
    activeCategories.value.has(spot.category),
  )
})

function getSelectedCategories() {
  if (activeCategories.value.size) {
    return Array.from(activeCategories.value)
  }

  return []
}

function createFetchKey(bounds) {
  const categories = getSelectedCategories()
    .sort()
    .join(',')

  return [
    categories || 'ALL',
    bounds.minLat.toFixed(4),
    bounds.maxLat.toFixed(4),
    bounds.minLng.toFixed(4),
    bounds.maxLng.toFixed(4),
  ].join(':')
}

function toggleCategory(categoryId) {
  const next = new Set(activeCategories.value)

  if (next.has(categoryId)) {
    next.delete(categoryId)
  } else {
    next.add(categoryId)
  }

  activeCategories.value = next

  /*
   * 카테고리가 바뀌면 같은 지도 범위에서도
   * 다시 조회해야 하므로 기존 요청 키를 초기화한다.
   */
  lastFetchKey = ''

  if (currentBounds) {
    scheduleFetch(currentBounds)
  }
}

function isFestival(spot) {
  return spot?.category === FESTIVAL_CATEGORY
}

async function selectSpot(spot) {
  selected.value = spot

  const selectedContentId = spot.contentId

  const needsDetail =
    !spot.image ||
    (
      isFestival(spot) &&
      !spot.eventStartDate
    )

  if (!needsDetail) {
    detailLoading.value = false
    return
  }

  detailLoading.value = true

  try {
    const detail = await getSpot(selectedContentId)

    if (
      selected.value?.contentId ===
      selectedContentId
    ) {
      selected.value = {
        ...selected.value,
        ...detail,
      }
    }
  } catch (requestError) {
    console.error(
      '장소 상세 조회 실패:',
      requestError,
    )
  } finally {
    if (
      selected.value?.contentId ===
      selectedContentId
    ) {
      detailLoading.value = false
    }
  }
}

function handleImageError(event) {
  const image = event.target

  image.style.display = 'none'

  const wrapper = image.closest(
    '.spot-image-wrap',
  )

  if (wrapper) {
    wrapper.style.display = 'none'
  }
}

function handleReset() {
  const confirmed = window.confirm(
    '담아둔 장소를 모두 비울까요?',
  )

  if (!confirmed) {
    return
  }

  clearPlan()
}

function handleAdd(spot) {
  if (isInPlan(spot.id)) {
    return
  }

  addSpot(spot)

  toastMessage.value =
    `${spot.title} 이(가) 계획에 추가되었어요.`

  toastVisible.value = true

  clearTimeout(toastTimer)

  toastTimer = setTimeout(() => {
    toastVisible.value = false
  }, 3000)
}

function handleBoundsChange(bounds) {
  if (!bounds) {
    return
  }

  currentBounds = bounds
  scheduleFetch(bounds)
}

function scheduleFetch(bounds) {
  const nextKey = createFetchKey(bounds)

  if (nextKey === lastFetchKey) {
    return
  }

  clearTimeout(requestTimer)

  requestTimer = setTimeout(() => {
    fetchSpots(bounds)
  }, 500)
}

async function fetchSpots(
  bounds = currentBounds,
) {
  if (!bounds) {
    return
  }

  const nextKey = createFetchKey(bounds)

  if (nextKey === lastFetchKey) {
    return
  }

  lastFetchKey = nextKey

  const currentRequest =
    ++requestSequence

  if (!hasLoadedOnce.value) {
    loading.value = true
  }

  error.value = ''

  try {
    const categories =
      getSelectedCategories()

    let results

    /*
     * 카테고리 선택이 없으면 전체 조회를 한 번만 요청한다.
     * 기존 코드처럼 7개 카테고리를 각각 요청하지 않는다.
     */
    if (categories.length === 0) {
      results = [
        await getSpots({
          bounds,
          limit: 100,
        }),
      ]
    } else {
      results = await Promise.all(
        categories.map((category) =>
          getSpots({
            category,
            bounds,
            limit: 50,
          }),
        ),
      )
    }

    /*
     * 뒤늦게 도착한 이전 요청이
     * 최신 지도 결과를 덮어쓰지 않게 한다.
     */
    if (currentRequest !== requestSequence) {
      return
    }

    const combined = results.flat()

    spots.value = Array.from(
      new Map(
        combined.map((spot) => [
          spot.id,
          spot,
        ]),
      ).values(),
    )
  } catch (requestError) {
    if (currentRequest !== requestSequence) {
      return
    }

    error.value =
      '관광지 데이터를 불러오지 못했어요.'

    console.error(
      '지도 장소 조회 실패:',
      requestError,
    )
  } finally {
    if (currentRequest === requestSequence) {
      hasLoadedOnce.value = true
      loading.value = false
    }
  }
}

onBeforeUnmount(() => {
  clearTimeout(requestTimer)
  clearTimeout(toastTimer)

  requestSequence += 1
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
  height: 620px;
  margin: 0 24px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
}

.filter-panel {
  position: absolute;
  top: 14px;
  left: 14px;
  z-index: 10;

  display: flex;
  flex-wrap: wrap;
  gap: 6px;

  max-width: 360px;
  padding: 10px;

  background: rgba(255, 255, 255, 0.95);
}

.spot-card {
  position: absolute;
  top: 14px;
  right: 14px;
  z-index: 10;

  width: 320px;
  max-height: calc(100% - 28px);
  padding: 18px;
  overflow-y: auto;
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

  padding: 24px;

  background: rgba(244, 247, 250, 0.92);
  color: var(--ink-sub);
  font-size: 0.9rem;
  text-align: center;
}

.refresh-error {
  margin-top: 10px;
  color: var(--danger);
  font-size: 0.85rem;
  text-align: center;
}

.close-btn {
  position: absolute;
  top: 8px;
  right: 10px;

  border: none;
  background: transparent;
  color: var(--ink-sub);
  cursor: pointer;
}

.spot-image-wrap {
  width: 100%;
  height: 170px;
  margin: 10px 0 12px;

  border-radius: 10px;
  overflow: hidden;

  background:
    linear-gradient(
      135deg,
      #f4f7fa 0%,
      #e8eef5 100%
    );
}

.spot-image {
  display: block;

  width: 100%;
  height: 100%;

  object-fit: cover;
}

.spot-title {
  margin: 8px 0 4px;
  font-size: 1.1rem;
}

.spot-address {
  margin-bottom: 12px;
  font-size: 0.85rem;
}

.spot-dates {
  margin: -4px 0 12px;
  color: var(--ink-sub);
  font-size: 0.82rem;
}

.added {
  color: var(--primary);
  border-color: var(--primary);
}

.pop-enter-active,
.pop-leave-active {
  transition:
    opacity 0.15s,
    transform 0.15s;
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
  margin-bottom: 16px;
  font-size: 1rem;
  text-align: center;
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

  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 6px;

  width: 168px;
  padding: 14px 12px;
}

.plan-card-remove {
  position: absolute;
  top: 6px;
  right: 8px;

  padding: 2px;
  border: none;

  background: transparent;
  color: var(--ink-sub);
  cursor: pointer;
  font-size: 0.75rem;
}

.plan-card-remove:hover {
  color: var(--danger);
}

.plan-card-title {
  width: 100%;
  overflow: hidden;

  font-size: 0.88rem;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.plan-card-address {
  width: 100%;
  overflow: hidden;

  color: var(--ink-sub);
  font-size: 0.72rem;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.plan-arrow {
  flex-shrink: 0;
  color: var(--ink-sub);
  font-weight: 700;
}

.plan-card-enter-active,
.plan-card-leave-active {
  transition:
    opacity 0.25s,
    transform 0.25s;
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
  .page-bar {
    align-items: flex-start;
    gap: 12px;
  }

  .page-bar-actions {
    flex-wrap: wrap;
    justify-content: flex-end;
  }

  .map-wrap {
    height: 520px;
    margin: 0 16px;
  }

  .filter-panel {
    max-width: calc(100% - 28px);
  }

  .spot-card {
    top: auto;
    right: 14px;
    bottom: 14px;
    left: 14px;

    width: auto;
    max-height: 58%;
  }

  .spot-image-wrap {
    height: 140px;
  }

  .plan-card {
    width: 140px;
  }
}
</style>