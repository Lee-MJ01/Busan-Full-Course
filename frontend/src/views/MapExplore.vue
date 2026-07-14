<template>
  <main class="page">
    <div class="page-bar container">
      <h1>지도 탐색</h1>
      <RouterLink to="/plan" class="btn btn-accent btn-sm">
        이번 계획 {{ plan.length }}곳 담기 →
      </RouterLink>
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

      <div v-if="loading" class="state-overlay">불러오는 중...</div>
      <div v-else-if="error" class="state-overlay">
        {{ error }}
        <button class="btn btn-outline btn-sm" type="button" @click="fetchSpots">다시 시도</button>
      </div>

      <KakaoMap :spots="filteredSpots" @spot-click="selectSpot" />

      <transition name="pop">
        <div v-if="selected" class="spot-card card">
          <button class="close-btn" type="button" aria-label="닫기" @click="selected = null">✕</button>
          <CategoryBadge :category="selected.category" />
          <h3 class="spot-title">{{ selected.title }}</h3>
          <p class="spot-address">{{ selected.address }}</p>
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
  </main>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import KakaoMap from '@/components/KakaoMap.vue'
import CategoryBadge from '@/components/CategoryBadge.vue'
import Toast from '@/components/Toast.vue'
import { CATEGORIES } from '@/constants/categories'
import { getSpots } from '@/services/spotsApi'
import { useTravelPlan } from '@/composables/useTravelPlan'

const { plan, addSpot, isInPlan } = useTravelPlan()

const spots = ref([])
const loading = ref(false)
const error = ref('')
const activeCategories = ref(new Set())
const selected = ref(null)
const toastVisible = ref(false)
const toastMessage = ref('')
let toastTimer = null

const filteredSpots = computed(() => {
  if (!activeCategories.value.size) return spots.value
  return spots.value.filter((s) => activeCategories.value.has(s.category))
})

function toggleCategory(id) {
  const next = new Set(activeCategories.value)
  next.has(id) ? next.delete(id) : next.add(id)
  activeCategories.value = next
}

function selectSpot(spot) {
  selected.value = spot
}

function handleAdd(spot) {
  if (isInPlan(spot.id)) return
  addSpot(spot)
  toastMessage.value = `${spot.title} 이(가) 계획에 추가되었어요.`
  toastVisible.value = true
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => (toastVisible.value = false), 3000)
}

async function fetchSpots() {
  loading.value = true
  error.value = ''
  try {
    spots.value = await getSpots()
  } catch (e) {
    error.value = '관광지 데이터를 불러오지 못했어요. 백엔드 연동 대기 중일 수 있어요.'
    console.error(e)
  } finally {
    loading.value = false
  }
}

onMounted(fetchSpots)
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
  width: 240px;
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
.spot-title {
  font-size: 1rem;
  margin: 8px 0 4px;
}
.spot-address {
  font-size: 0.8rem;
  margin-bottom: 12px;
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
}
</style>
