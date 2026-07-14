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
            부산 여행 계획 세워드릴까요? 로그인 없이도 가능해요 🙂
          </div>

          <template v-for="(m, i) in messages" :key="i">
            <div class="bubble" :class="m.role === 'user' ? 'user' : 'bot'">
              {{ m.text }}
              <ul v-if="m.recommendations?.length" class="rec-list">
                <li v-for="r in m.recommendations" :key="r.locationId ?? r.title">{{ r.title }}</li>
              </ul>
            </div>
          </template>

          <div v-if="sending" class="bubble bot muted">답변 준비 중...</div>
        </div>

        <form class="chat-input" @submit.prevent="send">
          <input v-model="draft" class="input" type="text" placeholder="부산 여행에 대해 물어보세요" :disabled="sending" />
          <button class="btn btn-primary btn-sm" type="submit" :disabled="sending || !draft.trim()">전송</button>
        </form>
      </div>
    </transition>

    <button class="fab" type="button" aria-label="챗봇 열기" @click="open = !open">💬</button>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { sendChatMessage } from '@/services/chatApi'

const open = ref(false)
const draft = ref('')
const sending = ref(false)
const messages = ref([])
const bodyRef = ref(null)

async function scrollToBottom() {
  await nextTick()
  if (bodyRef.value) bodyRef.value.scrollTop = bodyRef.value.scrollHeight
}

async function send() {
  const text = draft.value.trim()
  if (!text || sending.value) return

  messages.value.push({ role: 'user', text })
  draft.value = ''
  sending.value = true
  scrollToBottom()

  try {
    const res = await sendChatMessage(text)
    messages.value.push({ role: 'bot', text: res.answer, recommendations: res.recommendations })
  } catch (e) {
    messages.value.push({ role: 'bot', text: '챗봇이 아직 응답하지 못했어요. 잠시 후 다시 시도해주세요.' })
    console.error(e)
  } finally {
    sending.value = false
    scrollToBottom()
  }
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
  width: 52px;
  height: 52px;
  border-radius: 50%;
  border: none;
  background: var(--accent);
  color: #fff;
  font-size: 1.3rem;
  box-shadow: var(--shadow-md);
  cursor: pointer;
}
.fab:hover {
  background: var(--accent-dark);
}
.chat-panel {
  position: absolute;
  right: 0;
  bottom: 64px;
  width: 320px;
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-weight: 700;
}
.close-btn {
  border: none;
  background: transparent;
  cursor: pointer;
  color: var(--ink-sub);
  font-size: 1rem;
}
.chat-body {
  min-height: 80px;
  max-height: 320px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.bubble {
  border-radius: 10px;
  padding: 10px 12px;
  font-size: 0.88rem;
  max-width: 88%;
}
.bubble.bot {
  background: var(--bg);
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
.rec-list {
  margin: 6px 0 0;
  padding-left: 16px;
  font-size: 0.82rem;
}
.chat-input {
  display: flex;
  gap: 6px;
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
</style>
