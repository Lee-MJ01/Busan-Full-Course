<template>
  <div class="category-grid">
    <RouterLink
      v-for="cat in CATEGORIES"
      :key="cat.id"
      :to="{ path: '/board', query: { category: cat.id } }"
      class="cat-card"
    >
      <span class="cat-icon" :style="{ background: cat.bg, color: cat.color }">{{ cat.icon }}</span>
      <span class="cat-label">{{ cat.label }}</span>
    </RouterLink>
  </div>
</template>

<script setup>
import { CATEGORIES } from '@/constants/categories'
</script>

<style scoped>
.category-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}
.cat-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 18px 10px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  text-decoration: none;
  color: var(--ink);
  transition: box-shadow 0.15s, transform 0.15s;
}
.cat-card:hover {
  box-shadow: var(--shadow-sm);
  transform: translateY(-2px);
}
.cat-icon {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
}
.cat-label {
  font-size: 0.85rem;
  font-weight: 600;
}

@media (max-width: 640px) {
  .category-grid {
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
  }
  .cat-card {
    padding: 12px 6px;
  }
  .cat-icon {
    width: 36px;
    height: 36px;
  }
  .cat-label {
    font-size: 0.72rem;
  }
}
</style>
