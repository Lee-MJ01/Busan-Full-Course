<template>
  <header class="site-header">
    <div class="container bar">
      <RouterLink to="/" class="logo">Busan Full-Course</RouterLink>

      <nav class="nav">
        <RouterLink to="/board" class="nav-link">게시판</RouterLink>
        <RouterLink to="/map" class="nav-link btn btn-outline btn-sm">지도 탐색</RouterLink>
        <RouterLink to="/plan" class="nav-link btn btn-accent btn-sm">
          여정 계획
          <span v-if="plan.length" class="plan-count">{{ plan.length }}</span>
        </RouterLink>
      </nav>
    </div>
  </header>
</template>

<script setup>
import { useTravelPlan } from '@/composables/useTravelPlan'

const { plan } = useTravelPlan()
</script>

<style scoped>
.site-header {
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  z-index: 20;
}
.bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 24px;
}
.logo {
  font-size: 1.25rem;
  font-weight: 800;
  color: var(--primary);
  text-decoration: none;
  letter-spacing: -0.02em;
}
.nav {
  display: flex;
  align-items: center;
  gap: 10px;
}
.nav-link {
  text-decoration: none;
  color: var(--ink-sub);
  font-weight: 600;
  font-size: 0.9rem;
  padding: 8px 10px;
}
.nav-link.router-link-active:not(.btn) {
  color: var(--primary);
}
.plan-count {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 999px;
  padding: 1px 7px;
  font-size: 0.75rem;
}

@media (max-width: 640px) {
  .bar {
    padding: 12px 16px;
  }
  .nav-link:not(.btn) {
    display: none;
  }
}
</style>
