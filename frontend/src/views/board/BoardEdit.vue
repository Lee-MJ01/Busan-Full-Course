<template>
  <main class="container page">
    <h1>글 수정</h1>

    <div v-if="loading" class="empty-state">불러오는 중...</div>

    <form v-else class="card form" @submit.prevent="submit">
      <div class="field">
        <label>카테고리</label>
        <div class="readonly"><CategoryBadge :category="original.category" /></div>
      </div>

      <div class="field">
        <label>제목</label>
        <input v-model="form.title" class="input" type="text" required />
      </div>

      <div class="field">
        <label>작성자</label>
        <div class="readonly">{{ original.author }}</div>
      </div>

      <div class="field">
        <label>내용</label>
        <textarea v-model="form.content" class="textarea" required></textarea>
      </div>

      <div class="field">
        <label>비밀번호</label>
        <input v-model="form.password" class="input" type="password" placeholder="작성 시 입력한 비밀번호" required />
      </div>

      <p v-if="error" class="error">{{ error }}</p>

      <div class="actions">
        <RouterLink :to="`/board/${id}`" class="btn btn-ghost">취소</RouterLink>
        <button class="btn btn-primary" type="submit" :disabled="submitting">
          {{ submitting ? '저장 중...' : '저장하기' }}
        </button>
      </div>
    </form>
  </main>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import CategoryBadge from '@/components/CategoryBadge.vue'
import { getPost, updatePost } from '@/services/postsApi'

const props = defineProps({ id: { type: String, required: true } })
const router = useRouter()

const loading = ref(true)
const submitting = ref(false)
const error = ref('')
const original = ref({})

const form = reactive({ title: '', content: '', password: '' })

async function load() {
  loading.value = true
  try {
    const post = await getPost(props.id)
    original.value = post
    form.title = post.title
    form.content = post.content
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

async function submit() {
  submitting.value = true
  error.value = ''
  try {
    await updatePost(props.id, form)
    router.push(`/board/${props.id}`)
  } catch (e) {
    error.value = e.status === 403 ? '비밀번호가 일치하지 않습니다.' : e.message
  } finally {
    submitting.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.page {
  padding: 28px 24px 60px;
  max-width: 640px;
}
.form {
  padding: 24px;
}
.readonly {
  padding: 10px 0;
  color: var(--ink-sub);
  font-size: 0.9rem;
}
.actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 8px;
}
.error {
  color: var(--danger);
  font-size: 0.85rem;
  margin: 4px 0 12px;
}
</style>
