<template>
  <div v-if="visible" class="overlay" @click.self="$emit('close')">
    <div class="modal card">
      <h3 class="title">여행 계획 저장</h3>
      <p class="desc">이 브라우저에 계획을 저장해요. 다른 기기·브라우저에서는 보이지 않아요.</p>
      <input
        ref="inputRef"
        v-model="title"
        type="text"
        class="input"
        placeholder="예: 해운대·광안리 당일치기"
        maxlength="40"
        @keyup.enter="submit"
      />
      <p v-if="isDuplicate" class="error">이미 사용 중인 이름이에요. 다른 이름을 입력해주세요.</p>
      <p v-if="summary" class="preview">{{ summary }}</p>
      <div class="actions">
        <button class="btn btn-ghost" type="button" @click="$emit('close')">취소</button>
        <button class="btn btn-primary" type="button" :disabled="!title.trim() || isDuplicate" @click="submit">저장</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, ref, watch } from 'vue'

const props = defineProps({
  visible: { type: Boolean, default: false },
  spots: { type: Array, default: () => [] },
  existingTitles: { type: Array, default: () => [] },
})

const emit = defineEmits(['confirm', 'close'])

const title = ref('')
const inputRef = ref(null)

const summary = computed(() => {
  if (!props.spots.length) return ''
  return `${props.spots.length}곳 · ${props.spots.map((s) => s.title).join(' → ')}`
})

const isDuplicate = computed(() => {
  const trimmed = title.value.trim()
  return trimmed.length > 0 && props.existingTitles.includes(trimmed)
})

watch(
  () => props.visible,
  async (value) => {
    if (value) {
      title.value = ''
      await nextTick()
      inputRef.value?.focus()
    }
  },
)

function submit() {
  if (!title.value.trim() || isDuplicate.value) return
  emit('confirm', title.value.trim())
}
</script>

<style scoped>
.overlay {
  position: fixed;
  inset: 0;
  background: rgba(11, 18, 32, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 50;
  padding: 16px;
}
.modal {
  width: 100%;
  max-width: 380px;
  padding: 22px;
}
.title {
  font-size: 1.05rem;
  margin-bottom: 8px;
}
.desc {
  font-size: 0.85rem;
  margin-bottom: 14px;
}
.error {
  color: var(--danger);
  font-size: 0.82rem;
  margin-top: 8px;
}
.preview {
  margin-top: 10px;
  font-size: 0.8rem;
  background: var(--bg-muted);
  border-radius: 8px;
  padding: 8px 10px;
}
.actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 16px;
}
</style>
