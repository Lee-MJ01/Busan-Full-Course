<template>
  <main class="container page">
    <div class="page-head">
      <h1>새 글 작성</h1>
      <p class="subtitle">부산 여행에 도움이 되는 정보를 나눠보세요. 로그인 없이 누구나 작성할 수 있어요.</p>
    </div>

    <form class="card form" @submit.prevent="submit">
      <div class="field">
        <label>카테고리 <span class="req">*</span></label>
        <div class="category-picker">
          <button
            v-for="cat in CATEGORIES"
            :key="cat.id"
            type="button"
            class="category-chip"
            :class="{ active: form.category === cat.id }"
            :style="form.category === cat.id ? { background: cat.bg, borderColor: cat.color, color: cat.color } : {}"
            @click="form.category = cat.id"
          >
            <span class="chip-icon">{{ cat.icon }}</span>{{ cat.label }}
          </button>
        </div>
      </div>

      <div class="field">
        <div class="field-label-row">
          <label>제목 <span class="req">*</span></label>
          <span class="counter" :class="{ over: form.title.length > TITLE_MAX }">{{ form.title.length }} / {{ TITLE_MAX }}</span>
        </div>
        <input
          v-model="form.title"
          class="input input-lg"
          type="text"
          placeholder="제목을 입력하세요"
          :maxlength="TITLE_MAX"
          required
        />
      </div>

      <div class="row-2">
        <div class="field">
          <label>작성자 <span class="req">*</span></label>
          <input v-model="form.author" class="input" type="text" placeholder="닉네임" required />
        </div>
        <div class="field">
          <label>비밀번호 <span class="req">*</span></label>
          <input v-model="form.password" class="input" type="password" placeholder="4자리 이상" required />
          <span class="hint">수정·삭제할 때 필요해요. 잊지 않게 기억해두세요.</span>
        </div>
      </div>

      <div class="field">
        <div class="field-label-row">
          <label>내용 <span class="req">*</span></label>
          <span class="counter" :class="{ over: form.content.length > CONTENT_MAX }">{{ form.content.length }} / {{ CONTENT_MAX }}</span>
        </div>
        <textarea
          v-model="form.content"
          class="textarea textarea-lg"
          placeholder="궁금한 점이나 공유하고 싶은 정보를 자유롭게 적어주세요."
          :maxlength="CONTENT_MAX"
          required
        ></textarea>
      </div>

      <p v-if="error" class="error">{{ error }}</p>

      <div class="actions">
        <RouterLink to="/board" class="btn btn-ghost">취소</RouterLink>
        <button class="btn btn-primary" type="submit" :disabled="!canSubmit || submitting">
          {{ submitting ? '등록 중...' : '등록하기' }}
        </button>
      </div>
    </form>
  </main>
</template>

<script setup>
import { reactive, ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { CATEGORIES } from '@/constants/categories'
import { createPost } from '@/services/postsApi'

const TITLE_MAX = 60
const CONTENT_MAX = 2000

const router = useRouter()
const route = useRoute()

const form = reactive({
  category: route.query.category || '',
  title: '',
  author: '',
  password: '',
  content: '',
})

const submitting = ref(false)
const error = ref('')

const canSubmit = computed(() =>
  form.category && form.title.trim() && form.author.trim() && form.password.trim() && form.content.trim(),
)

async function submit() {
  if (!canSubmit.value) return
  submitting.value = true
  error.value = ''
  try {
    const post = await createPost(form)
    router.push(`/board/${post.id}`)
  } catch (e) {
    error.value = e.message
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.page {
  padding: 28px 24px 60px;
  max-width: 720px;
}
.page-head {
  margin-bottom: 20px;
}
.page-head h1 {
  margin-bottom: 6px;
}
.subtitle {
  font-size: 0.9rem;
}
.form {
  padding: 28px;
}
.field-label-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
}
.req {
  color: var(--accent);
}
.counter {
  font-size: 0.75rem;
  color: var(--ink-sub);
}
.counter.over {
  color: var(--danger);
}
.category-picker {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
}
.category-chip {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px 8px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--ink-sub);
  font-size: 0.82rem;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.1s, border-color 0.15s, background 0.15s;
}
.category-chip:hover {
  transform: translateY(-1px);
}
.category-chip.active {
  font-weight: 700;
}
.chip-icon {
  font-size: 0.95rem;
}
.input-lg {
  font-size: 1.05rem;
  padding: 12px 14px;
}
.textarea-lg {
  min-height: 220px;
}
.row-2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}
.hint {
  font-size: 0.76rem;
  color: var(--ink-sub);
}
.actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 8px;
  padding-top: 20px;
  border-top: 1px solid var(--border);
}
.error {
  color: var(--danger);
  font-size: 0.85rem;
  margin: 4px 0 4px;
}

@media (max-width: 560px) {
  .category-picker {
    grid-template-columns: repeat(2, 1fr);
  }
  .row-2 {
    grid-template-columns: 1fr;
    gap: 0;
  }
  .form {
    padding: 20px;
  }
}
</style>
