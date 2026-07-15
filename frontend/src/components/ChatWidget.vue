<template>
  <div class="chat-widget">
    <transition name="pop">
      <div v-if="open" class="chat-panel card">
        <div class="chat-header">
          <span>여행 챗봇</span>
          <button class="close-btn" type="button" aria-label="닫기" @click="open = false">✕</button>
        </div>

        <div ref="bodyRef" class="chat-body">
          <div class="bubble bot">
            부산 여행 계획 세워드릴까요? 아래에서 원하는 항목을 선택해주세요 🙂
          </div>

          <template v-for="(m, i) in messages" :key="i">
            <!-- ② 조건에 맞는 장소 정보 (nearby_place / nearby_festival / district_place) -->
            <div v-if="m.kind === 'result'" class="result-block">
              <div class="result-header">📍 추천 장소 {{ m.places.length }}곳</div>
              <div class="result-cards">
                <div v-for="p in m.places" :key="p.content_id" class="result-card">
                  <div class="result-card-top">
                    <strong>{{ p.title }}</strong>
                    <CategoryBadge v-if="p.category" :category="p.category" />
                  </div>
                  <div v-if="p.address" class="result-address">{{ p.address }}</div>
                  <button
                    class="btn btn-sm result-add-btn"
                    :class="isInPlan(p.content_id) ? 'btn-outline added' : 'btn-primary'"
                    type="button"
                    @click="handleAddPlace(p)"
                  >{{ isInPlan(p.content_id) ? '✓ 여행 계획에 추가됨' : '+ 여행 계획에 추가' }}</button>
                </div>
              </div>
            </div>

            <!-- ② 생성된 여행 일정 (travel_plan) -->
            <div v-else-if="m.kind === 'plan'" class="result-block">
              <div class="result-header">🗓️ {{ m.days.length }}일 일정이 만들어졌어요</div>
              <div class="plan-days">
                <div v-for="day in m.days" :key="day.day" class="plan-day">
                  <span class="plan-day-badge">Day {{ day.day }}</span>
                  <span class="plan-day-places">{{ day.places.map((p) => p.title).join(' → ') }}</span>
                </div>
              </div>
              <button class="btn btn-primary btn-sm result-add-btn" type="button" @click="handleViewPlan(m.days)">
                생성된 계획 보기 →
              </button>
            </div>

            <!-- ① 결과 안내 + 다음 동작 유도 메시지 -->
            <div v-else class="bubble" :class="m.role === 'user' ? 'user' : 'bot'">
              {{ m.text }}
            </div>
          </template>

          <div v-if="sending" class="bubble bot muted">답변 준비 중...</div>
        </div>

        <div class="chat-action">
          <div v-if="step === 'menu'" class="quick-replies">
            <button
              v-for="intent in CHAT_INTENTS"
              :key="intent.id"
              class="quick-btn"
              type="button"
              :disabled="sending"
              @click="pickIntent(intent.id)"
            >{{ intent.icon }} {{ intent.label }}</button>
          </div>

          <div v-else-if="step === 'district'" class="quick-replies district-grid">
            <button
              v-for="district in BUSAN_DISTRICTS"
              :key="district.code"
              class="quick-btn"
              type="button"
              :disabled="sending"
              @click="pickDistrict(district)"
            >{{ district.name }}</button>
            <button class="quick-btn ghost" type="button" :disabled="sending" @click="backToMenu">← 취소</button>
          </div>

          <form v-else-if="step === 'freeform'" class="chat-input" @submit.prevent="submitFreeform">
            <button class="icon-back" type="button" title="취소" :disabled="sending" @click="backToMenu">←</button>
            <input
              v-model="draft"
              class="input"
              type="text"
              :placeholder="freeformPlaceholder"
              :disabled="sending"
            />
            <button class="btn btn-primary btn-sm" type="submit" :disabled="sending || !draft.trim()">전송</button>
          </form>
        </div>
      </div>
    </transition>

    <button class="fab" type="button" aria-label="챗봇 열기" @click="open = !open">💬</button>
  </div>
</template>

<script setup>
import { computed, nextTick, ref } from 'vue'
import { useRouter } from 'vue-router'
import CategoryBadge from '@/components/CategoryBadge.vue'
import { sendChatMessage } from '@/services/chatApi'
import { CHAT_INTENTS } from '@/constants/chatIntents'
import { BUSAN_DISTRICTS } from '@/constants/districts'
import { useTravelPlan } from '@/composables/useTravelPlan'

const router = useRouter()
const { addSpot, isInPlan, loadTrip } = useTravelPlan()

const open = ref(false)
const draft = ref('')
const sending = ref(false)
const messages = ref([])
const bodyRef = ref(null)

// menu(4개 버튼) -> district/freeform(세부 입력) -> 응답 후 다시 menu
const step = ref('menu')
const pendingIntent = ref(null)

const FREEFORM_PROMPTS = {
  travel_plan: '어떤 여행을 원하시는지 자유롭게 말씀해주세요. (기간, 테마, 취향 등)',
  nearby_place: '어느 지역 근처의 관광지를 찾아드릴까요?',
  nearby_festival: '어느 지역 근처의 축제·행사를 찾아드릴까요?',
}

const FREEFORM_PLACEHOLDERS = {
  travel_plan: '예: 서울에서 온 커플인데 2박 3일 바다 위주로 여행하고 싶어요',
  nearby_place: '예: 감천문화마을, 자갈치시장 근처',
  nearby_festival: '예: 해운대, 광안리 근처',
}

const freeformPlaceholder = computed(() => FREEFORM_PLACEHOLDERS[pendingIntent.value] ?? '')

async function scrollToBottom() {
  await nextTick()
  if (bodyRef.value) bodyRef.value.scrollTop = bodyRef.value.scrollHeight
}

function backToMenu() {
  pendingIntent.value = null
  step.value = 'menu'
}

function pickIntent(intentId) {
  const intent = CHAT_INTENTS.find((i) => i.id === intentId)
  messages.value.push({ role: 'user', kind: 'text', text: intent.label })

  if (intentId === 'district_place') {
    step.value = 'district'
    messages.value.push({ role: 'bot', kind: 'text', text: '어느 구의 관광지를 찾아드릴까요?' })
  } else {
    pendingIntent.value = intentId
    step.value = 'freeform'
    messages.value.push({ role: 'bot', kind: 'text', text: FREEFORM_PROMPTS[intentId] })
  }
  scrollToBottom()
}

function pickDistrict(district) {
  messages.value.push({ role: 'user', kind: 'text', text: district.name })
  runChat({ type: 'district_place', message: `${district.name} 관광지 추천해줘`, district: district.name })
}

function submitFreeform() {
  const text = draft.value.trim()
  if (!text) return

  messages.value.push({ role: 'user', kind: 'text', text })
  draft.value = ''
  const intent = pendingIntent.value
  pendingIntent.value = null
  runChat({ type: intent, message: text })
}

async function runChat(payload) {
  sending.value = true
  scrollToBottom()

  try {
    const res = await sendChatMessage(payload)

    // ① 결과 안내 + 다음 동작 유도 메시지
    messages.value.push({ role: 'bot', kind: 'text', text: res.message })

    // ② travel_plan은 일자별 일정(days), 나머지는 장소 목록(places)으로 채워진다.
    if (res.type === 'travel_plan' && res.days?.length) {
      messages.value.push({ role: 'bot', kind: 'plan', days: res.days })
    } else if (res.places?.length) {
      messages.value.push({ role: 'bot', kind: 'result', places: res.places })
    }
  } catch (e) {
    messages.value.push({ role: 'bot', kind: 'text', text: '챗봇이 아직 응답하지 못했어요. 잠시 후 다시 시도해주세요.' })
    console.error(e)
  } finally {
    sending.value = false
    step.value = 'menu'
    scrollToBottom()
  }
}

function toSpot(place) {
  return {
    id: place.content_id,
    contentId: place.content_id,
    title: place.title,
    category: place.category,
    contentTypeId: place.content_type_id,
    district: place.district,
    address: place.address,
    latitude: place.latitude,
    longitude: place.longitude,
    image: place.thumbnail_url,
  }
}

function handleAddPlace(place) {
  if (isInPlan(place.content_id)) return
  addSpot(toSpot(place))
}

function handleViewPlan(days) {
  const places = days.flatMap((day) => day.places)
  loadTrip(places.map(toSpot))
  open.value = false
  router.push('/plan')
}
</script>

<style scoped>
.chat-widget {
  position: fixed;
  right: 20px;
  bottom: 20px;
  z-index: 30;
}
.fab {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  border: none;
  background: var(--accent);
  color: #fff;
  font-size: 1.4rem;
  box-shadow: var(--shadow-md);
  cursor: pointer;
}
.fab:hover {
  background: var(--accent-dark);
}
.chat-panel {
  position: absolute;
  right: 0;
  bottom: 68px;
  width: 400px;
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-weight: 700;
  font-size: 1.05rem;
}
.close-btn {
  border: none;
  background: transparent;
  cursor: pointer;
  color: var(--ink-sub);
  font-size: 1.1rem;
}
.chat-body {
  min-height: 160px;
  max-height: 460px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.bubble {
  border-radius: 12px;
  padding: 12px 14px;
  font-size: 0.92rem;
  line-height: 1.5;
  max-width: 88%;
}
.bubble.bot {
  background: var(--bg-muted);
  color: var(--ink);
  align-self: flex-start;
}
.bubble.user {
  background: var(--primary);
  color: #fff;
  align-self: flex-end;
}
.bubble.muted {
  color: var(--ink-sub);
}
.result-block {
  align-self: flex-start;
  max-width: 92%;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.result-header {
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--ink-sub);
}
.result-cards {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.result-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 10px 12px;
}
.result-card-top {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.88rem;
}
.result-address {
  font-size: 0.78rem;
  color: var(--ink-sub);
  margin-top: 4px;
}
.plan-days {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.plan-day {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 8px 12px;
  font-size: 0.82rem;
}
.plan-day-badge {
  display: inline-block;
  font-weight: 700;
  color: var(--primary);
  margin-right: 6px;
}
.plan-day-places {
  color: var(--ink-sub);
}
.result-add-btn {
  margin-top: 8px;
  width: 100%;
}
.result-add-btn.added {
  color: var(--primary);
  border-color: var(--primary);
}
.chat-action {
  display: flex;
  flex-direction: column;
}
.quick-replies {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.district-grid {
  max-height: 160px;
  overflow-y: auto;
}
.quick-btn {
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--ink);
  border-radius: 999px;
  padding: 8px 14px;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
}
.quick-btn:hover:not(:disabled) {
  border-color: var(--primary);
  color: var(--primary);
}
.quick-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
.quick-btn.ghost {
  background: transparent;
  color: var(--ink-sub);
  border-style: dashed;
}
.chat-input {
  display: flex;
  gap: 6px;
  align-items: center;
}
.icon-back {
  border: none;
  background: transparent;
  color: var(--ink-sub);
  cursor: pointer;
  font-size: 1rem;
  padding: 4px 6px;
  flex-shrink: 0;
}
.icon-back:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
.pop-enter-active,
.pop-leave-active {
  transition: opacity 0.15s, transform 0.15s;
}
.pop-enter-from,
.pop-leave-to {
  opacity: 0;
  transform: translateY(8px);
}

@media (max-width: 480px) {
  .chat-panel {
    width: calc(100vw - 32px);
  }
}

@media (max-width: 640px) and (min-width: 481px) {
  .chat-panel {
    width: 360px;
  }
}
</style>
