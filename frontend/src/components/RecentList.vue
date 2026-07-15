<template>
  <div class="recent-list card">
    <div v-if="loading" class="empty-state">불러오는 중...</div>
    <ul v-else-if="posts.length" class="list">
      <li v-for="p in posts" :key="p.id">
        <RouterLink :to="`/board/${p.id}`" class="row">
          <CategoryBadge :category="p.category" />
          <span class="row-title">{{ p.title }}</span>
          <span class="row-date">{{ formatDate(p.created_at) }}</span>
        </RouterLink>
      </li>
    </ul>
    <div v-else class="empty-state">아직 게시물이 없어요. 첫 글을 남겨보세요!</div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import CategoryBadge from './CategoryBadge.vue'
import { listPosts } from '@/services/postsApi'

const posts = ref([])
const loading = ref(false)

function formatDate(s) {
  if (!s) return ''
  return new Date(s).toLocaleDateString('ko-KR')
}

onMounted(async () => {
  loading.value = true
  try {
    const all = await listPosts()
    posts.value = all.slice(0, 6)
  } catch (e) {
    console.error(e)
    posts.value = []
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.recent-list {
  overflow: hidden;
  background: transparent;
  border: none;
  box-shadow: none;
}
.list {
  list-style: none;
  margin: 0;
  padding: 0;
}
li + li {
  border-top: 1px solid var(--border);
}
.row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  text-decoration: none;
  color: var(--ink);
}
.row:hover {
  background: var(--bg-muted);
}
.row-title {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 0.92rem;
}
.row-date {
  color: var(--ink-sub);
  font-size: 0.78rem;
  flex-shrink: 0;
}
</style>
