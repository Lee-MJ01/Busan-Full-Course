<template>
  <main class="container page">
    <div v-if="loading" class="empty-state">불러오는 중...</div>
    <div v-else-if="error" class="empty-state">{{ error }}</div>

    <template v-else-if="post">
      <nav class="breadcrumb">
        <RouterLink to="/board">게시판</RouterLink> ›
        <RouterLink :to="{ path: '/board', query: { category: post.category } }">{{ postCategoryLabel }}</RouterLink>
      </nav>

      <article class="card article">
        <CategoryBadge :category="post.category" />
        <h1 class="title">{{ post.title }}</h1>
        <div class="meta">
          {{ post.author }} · {{ formatDate(post.created_at) }}
          <span v-if="post.updated_at">(수정됨 {{ formatDate(post.updated_at) }})</span>
        </div>
        <p class="content">{{ post.content }}</p>
      </article>

      <div class="page-actions">
        <RouterLink to="/board" class="btn btn-outline">← 목록으로</RouterLink>
        <div class="right-actions">
          <RouterLink :to="`/board/${post.id}/edit`" class="btn btn-outline">수정</RouterLink>
          <button class="btn btn-danger" type="button" @click="showDeleteModal = true">삭제</button>
        </div>
      </div>
    </template>

    <PasswordModal
      :visible="showDeleteModal"
      message="게시글을 삭제하시려면 작성 시 입력한 비밀번호를 입력해주세요."
      :loading="deleting"
      :error="deleteError"
      @close="showDeleteModal = false"
      @confirm="handleDelete"
    />
  </main>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import CategoryBadge from '@/components/CategoryBadge.vue'
import PasswordModal from '@/components/PasswordModal.vue'
import { getCategory } from '@/constants/categories'
import { getPost, deletePost } from '@/services/postsApi'

const props = defineProps({ id: { type: String, required: true } })
const route = useRoute()
const router = useRouter()

const post = ref(null)
const loading = ref(false)
const error = ref('')

const showDeleteModal = ref(false)
const deleting = ref(false)
const deleteError = ref('')

const postCategoryLabel = computed(() => (post.value ? getCategory(post.value.category).label : ''))

function formatDate(s) {
  if (!s) return ''
  return new Date(s).toLocaleString('ko-KR')
}

async function fetchPost() {
  loading.value = true
  error.value = ''
  try {
    post.value = await getPost(route.params.id)
  } catch (e) {
    error.value = e.status === 404 ? '게시물을 찾을 수 없습니다.' : e.message
  } finally {
    loading.value = false
  }
}

async function handleDelete(password) {
  deleting.value = true
  deleteError.value = ''
  try {
    await deletePost(post.value.id, password)
    router.push('/board')
  } catch (e) {
    deleteError.value = e.status === 403 ? '비밀번호가 일치하지 않습니다.' : e.message
  } finally {
    deleting.value = false
  }
}

onMounted(fetchPost)
</script>

<style scoped>
.page {
  padding: 28px 24px 60px;
  max-width: 720px;
}
.breadcrumb {
  font-size: 0.82rem;
  color: var(--ink-sub);
  margin-bottom: 14px;
  display: flex;
  gap: 6px;
}
.breadcrumb a {
  text-decoration: none;
  color: inherit;
}
.article {
  padding: 28px;
}
.title {
  font-size: 1.4rem;
  margin: 10px 0 6px;
}
.meta {
  color: var(--ink-sub);
  font-size: 0.82rem;
  margin-bottom: 20px;
  padding-bottom: 18px;
  border-bottom: 1px solid var(--border);
}
.content {
  white-space: pre-wrap;
  color: var(--ink);
  line-height: 1.7;
}
.page-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 18px;
}
.right-actions {
  display: flex;
  gap: 8px;
}
</style>
