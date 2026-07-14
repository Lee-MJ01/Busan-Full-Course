<template>
  <div v-if="visible" class="overlay" @click.self="$emit('close')">
    <div class="modal card">
      <h3 class="title">비밀번호 확인</h3>
      <p class="desc">{{ message }}</p>
      <input
        ref="inputRef"
        v-model="password"
        type="password"
        class="input"
        placeholder="비밀번호 입력"
        @keyup.enter="submit"
      />
      <p v-if="error" class="error">{{ error }}</p>
      <div class="actions">
        <button class="btn btn-ghost" type="button" @click="$emit('close')">취소</button>
        <button class="btn btn-primary" type="button" :disabled="!password || loading" @click="submit">
          {{ loading ? '확인 중...' : '확인' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue'

const props = defineProps({
  visible: { type: Boolean, default: false },
  message: { type: String, default: '수정/삭제하시려면 작성 시 입력한 비밀번호를 입력해주세요.' },
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' },
})

const emit = defineEmits(['confirm', 'close'])

const password = ref('')
const inputRef = ref(null)

watch(
  () => props.visible,
  async (value) => {
    if (value) {
      password.value = ''
      await nextTick()
      inputRef.value?.focus()
    }
  },
)

function submit() {
  if (!password.value) return
  emit('confirm', password.value)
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
  max-width: 340px;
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
.actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 16px;
}
</style>
