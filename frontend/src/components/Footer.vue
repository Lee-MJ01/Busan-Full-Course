<template>
  <footer class="site-footer">
    <div class="container grid">
      <div>
        <h3 class="brand">Busan Full-Course</h3>
        <p class="tagline">부산 지역 정보를 나누는 커뮤니티. 로그인 없이 누구나 참여할 수 있어요.</p>
        <div class="tags">
          <RouterLink
            v-for="cat in CATEGORIES"
            :key="cat.id"
            :to="{ path: '/board', query: { category: cat.id } }"
            class="tag"
          >
            {{ cat.label }}
          </RouterLink>
        </div>
      </div>

      <div class="source card">
        <div class="source-title">데이터 출처 및 라이선스</div>
        <p class="source-text">
          본 서비스는 공공데이터포털(Tour API)의 관광 정보와 카카오맵 API를 사용합니다.
        </p>
        <a
          class="source-link"
          href="https://www.data.go.kr/"
          target="_blank"
          rel="noopener noreferrer"
        >공공데이터포털 Tour API 바로가기 →</a>
        <a
          class="source-link"
          href="https://apis.map.kakao.com/"
          target="_blank"
          rel="noopener noreferrer"
        >카카오맵 API 사용정책 안내 →</a>
      </div>
    </div>

    <div class="container copyright">
      © 2026 Busan Full-Course. All rights reserved.
    </div>
  </footer>
</template>

<script setup>
import { CATEGORIES } from '@/constants/categories'
</script>

<style scoped>
.site-footer {
  background: var(--ink);
  color: rgba(255, 255, 255, 0.7);
  margin-top: 48px;
  padding: 40px 0 20px;
}
.grid {
  display: grid;
  grid-template-columns: 1.3fr 1fr;
  gap: 32px;
}
@media (max-width: 720px) {
  .grid {
    grid-template-columns: 1fr;
  }
}
.brand {
  color: #fff;
  font-size: 1.1rem;
  margin-bottom: 10px;
}
.tagline {
  color: rgba(255, 255, 255, 0.6);
  font-size: 0.9rem;
  margin-bottom: 16px;
}
.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.tag {
  padding: 5px 12px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.08);
  color: rgba(255, 255, 255, 0.75);
  font-size: 0.78rem;
  text-decoration: none;
}
.tag:hover {
  background: rgba(255, 255, 255, 0.15);
}
.source {
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  padding: 16px 18px;
}
.source-title {
  color: #fff;
  font-weight: 700;
  font-size: 0.9rem;
  margin-bottom: 8px;
}
.source-text {
  color: rgba(255, 255, 255, 0.55);
  font-size: 0.82rem;
  margin-bottom: 10px;
}
.source-link {
  display: block;
  color: #6fd3c7;
  font-size: 0.82rem;
  text-decoration: none;
  margin-top: 4px;
}
.source-link:hover {
  text-decoration: underline;
}
.copyright {
  margin-top: 28px;
  padding-top: 16px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  font-size: 0.78rem;
  color: rgba(255, 255, 255, 0.4);
}
</style>
