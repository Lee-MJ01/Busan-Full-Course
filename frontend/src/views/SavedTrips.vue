<template>
  <main class="page">
    <div class="page-bar container">
      <h1>저장된 여행 계획</h1>
      <RouterLink to="/plan" class="btn btn-outline btn-sm">여행 계획으로 돌아가기</RouterLink>
    </div>
    <p class="page-desc container">이 브라우저에만 저장돼요 · 총 {{ savedTrips.length }}개</p>

    <div class="grid container">
      <div
        v-for="trip in savedTrips"
        :key="trip.id"
        class="trip-card card"
      >
        <div class="trip-body" @click="loadForEdit(trip)">
          <h3 class="trip-title">{{ trip.title }}</h3>
          <p class="trip-summary">{{ tripSummary(trip) }}</p>
          <p class="trip-date">{{ formatSavedDate(trip.savedAt) }} 저장</p>
        </div>
        <div class="trip-actions">
          <button class="icon-btn" type="button" title="이 계획 불러와 수정" @click="loadForEdit(trip)">✎</button>
          <button class="icon-btn danger" type="button" title="삭제" @click="handleDelete(trip)">🗑</button>
        </div>
      </div>

      <RouterLink to="/map" class="trip-card new-trip">
        <span class="new-trip-icon">+</span>
        <span>새 여행 계획 만들기</span>
      </RouterLink>
    </div>

    <div v-if="!savedTrips.length" class="empty-state card container">
      아직 저장된 여행 계획이 없어요.
      <RouterLink to="/map" class="btn btn-primary btn-sm add-link">+ 지도에서 장소 담기</RouterLink>
    </div>
  </main>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useSavedTrips } from '@/composables/useSavedTrips'
import { useTravelPlan } from '@/composables/useTravelPlan'

const router = useRouter()
const { savedTrips, remove } = useSavedTrips()
const { loadTrip } = useTravelPlan()

function tripSummary(trip) {
  const count = trip.items.length
  const route = trip.items.map((item) => item.title).join(' → ')
  return `${count}곳 · ${route}`
}

function formatSavedDate(isoString) {
  const date = new Date(isoString)
  const y = date.getFullYear()
  const m = String(date.getMonth() + 1).padStart(2, '0')
  const d = String(date.getDate()).padStart(2, '0')
  return `${y}.${m}.${d}`
}

function loadForEdit(trip) {
  loadTrip(trip.items, trip.id)
  router.push('/plan')
}

function handleDelete(trip) {
  if (!window.confirm(`'${trip.title}' 계획을 삭제할까요?`)) return
  remove(trip.id)
}
</script>

<style scoped>
.page {
  padding-bottom: 48px;
}
.page-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px 4px;
}
.page-desc {
  font-size: 0.85rem;
  color: var(--ink-sub);
  margin-bottom: 16px;
}
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 16px;
}
.trip-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 16px;
  gap: 12px;
}
.trip-body {
  cursor: pointer;
  min-width: 0;
}
.trip-title {
  font-size: 1rem;
  margin-bottom: 6px;
}
.trip-summary {
  font-size: 0.8rem;
  color: var(--ink-sub);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.trip-date {
  font-size: 0.75rem;
  color: var(--ink-sub);
  margin-top: 6px;
}
.trip-actions {
  display: flex;
  justify-content: flex-end;
  gap: 4px;
}
.icon-btn {
  border: none;
  background: transparent;
  color: var(--ink-sub);
  cursor: pointer;
  font-size: 0.9rem;
  padding: 4px 8px;
  border-radius: 6px;
}
.icon-btn:hover {
  background: rgba(11, 18, 32, 0.05);
}
.icon-btn.danger:hover {
  color: var(--danger);
}
.new-trip {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border: 1px dashed var(--border);
  border-radius: var(--radius);
  color: var(--ink-sub);
  font-weight: 600;
  text-decoration: none;
  min-height: 120px;
}
.new-trip:hover {
  border-color: var(--primary);
  color: var(--primary);
}
.new-trip-icon {
  font-size: 1.5rem;
}
.empty-state {
  margin-top: 16px;
  padding: 48px 16px;
}
.add-link {
  margin-top: 12px;
}
</style>
