<template>
  <main class="container page">
    <div class="page-head">
      <h1>게시판</h1>
      <RouterLink to="/board/write" class="btn btn-primary">✎ 글쓰기</RouterLink>
    </div>

    <div class="chips">
      <button
        class="chip"
        :class="{ active: !activeCategory }"
        type="button"
        @click="setCategory('')"
      >전체</button>
      <button
        v-for="cat in CATEGORIES"
        :key="cat.id"
        class="chip"
        :class="{ active: activeCategory === cat.id }"
        type="button"
        @click="setCategory(cat.id)"
      >{{ cat.icon }} {{ cat.label }}</button>
    </div>

    <div v-if="loading" class="empty-state">불러오는 중...</div>
    <div v-else-if="error" class="empty-state">게시물을 불러오지 못했어요. {{ error }}</div>
    <div v-else-if="!posts.length" class="empty-state">아직 게시물이 없어요. 첫 글을 남겨보세요!</div>

    <template v-else>
      <table class="board-table">
        <thead>
          <tr>
            <th class="col-num">번호</th>
            <th class="col-cat">카테고리</th>
            <th>제목</th>
            <th class="col-author">작성자</th>
            <th class="col-date">작성일</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in pagedPosts" :key="p.id" @click="goDetail(p.id)">
            <td class="col-num" data-label="번호">{{ p.id }}</td>
            <td class="col-cat" data-label="카테고리"><CategoryBadge :category="p.category" /></td>
            <td class="col-title" data-label="제목">{{ p.title }}</td>
            <td class="col-author" data-label="작성자">{{ p.author }}</td>
            <td class="col-date" data-label="작성일">{{ formatDate(p.created_at) }}</td>
          </tr>
        </tbody>
      </table>

      <div class="pagination" v-if="totalPages > 1">
        <button class="btn btn-ghost btn-sm" type="button" :disabled="page === 1" @click="page--">‹</button>
        <button
          v-for="n in totalPages"
          :key="n"
          class="btn btn-sm"
          :class="n === page ? 'btn-primary' : 'btn-ghost'"
          type="button"
          @click="page = n"
        >{{ n }}</button>
        <button class="btn btn-ghost btn-sm" type="button" :disabled="page === totalPages" @click="page++">›</button>
      </div>
    </template>
  </main>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import CategoryBadge from '@/components/CategoryBadge.vue'
import { CATEGORIES } from '@/constants/categories'
import { listPosts } from '@/services/postsApi'

const route = useRoute()
const router = useRouter()

const posts = ref([])
const loading = ref(false)
const error = ref('')
const page = ref(1)
const pageSize = 8

const activeCategory = computed(() => route.query.category || '')

const totalPages = computed(() => Math.max(1, Math.ceil(posts.value.length / pageSize)))
const pagedPosts = computed(() => {
  const start = (page.value - 1) * pageSize
  return posts.value.slice(start, start + pageSize)
})

function formatDate(s) {
  if (!s) return ''
  return new Date(s).toLocaleDateString('ko-KR')
}

function setCategory(category) {
  router.push({ path: '/board', query: category ? { category } : {} })
}

function goDetail(id) {
  router.push(`/board/${id}`)
}

async function fetchPosts() {
  loading.value = true
  error.value = ''
  try {
    posts.value = await listPosts(activeCategory.value || undefined)
    page.value = 1
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

watch(activeCategory, fetchPosts)
onMounted(fetchPosts)
</script>

<style scoped>
.page {
  padding: 28px 24px 60px;
}
.page-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 18px;
}
.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 20px;
}
.board-table {
  width: 100%;
  border-collapse: collapse;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
}
.board-table th {
  text-align: left;
  font-size: 0.8rem;
  color: var(--ink-sub);
  padding: 12px 14px;
  border-bottom: 1px solid var(--border);
  background: var(--bg-muted);
}
.board-table td {
  padding: 13px 14px;
  border-bottom: 1px solid var(--border);
  font-size: 0.9rem;
}
.board-table tbody tr {
  cursor: pointer;
}
.board-table tbody tr:hover {
  background: var(--bg-muted);
}
.col-num,
.col-author,
.col-date {
  color: var(--ink-sub);
  white-space: nowrap;
}
.col-num {
  width: 60px;
}
.col-cat {
  width: 140px;
}
.col-author,
.col-date {
  width: 120px;
}
.pagination {
  display: flex;
  justify-content: center;
  gap: 6px;
  margin-top: 22px;
}

@media (max-width: 720px) {
  .board-table thead {
    display: none;
  }
  .board-table,
  .board-table tbody,
  .board-table tr,
  .board-table td {
    display: block;
    width: 100%;
  }
  .board-table tr {
    padding: 12px 14px;
    border-bottom: 1px solid var(--border);
  }
  .board-table td {
    border: none;
    padding: 3px 0;
  }
  .col-title {
    font-weight: 600;
    order: -1;
  }
  .col-num {
    display: none;
  }
}
</style>
