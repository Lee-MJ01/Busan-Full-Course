<template>
  <main>
    <section class="hero">
      <div class="container hero-inner">
        <h1 class="hero-title">부산을 가장 가깝게, Busan Full-Course</h1>
        <p class="hero-desc">
          로그인 없이 누구나 관광지, 맛집, 축제 정보를 나누고<br />
          지도와 챗봇으로 여행 코스를 바로 계획해보세요.
        </p>
        <div class="hero-actions">
          <RouterLink to="/board" class="btn btn-primary">게시판 둘러보기</RouterLink>
          <RouterLink to="/map" class="btn btn-outline-inverse">지도에서 보기</RouterLink>
        </div>
      </div>
    </section>

    <section class="container section">
      <h2 class="section-title">카테고리</h2>
      <CategoryGrid />
    </section>

    <section class="container section">
      <div class="section-head">
        <h2 class="section-title">최근 이야기</h2>
        <RouterLink to="/board" class="see-more">게시판 전체보기 →</RouterLink>
      </div>
      <RecentList />
    </section>
  </main>
</template>

<script setup>
import CategoryGrid from '@/components/CategoryGrid.vue'
import RecentList from '@/components/RecentList.vue'
</script>

<style scoped>
.hero {
  background: linear-gradient(135deg, var(--primary), var(--primary-dark));
  color: #fff;
  padding: 48px 0;
}
.hero-inner {
  max-width: 640px;
}
.hero-title {
  color: #fff;
  font-size: 2rem;
  margin-bottom: 14px;
}
.hero-desc {
  color: rgba(255, 255, 255, 0.85);
  margin-bottom: 22px;
}
.hero-actions {
  display: flex;
  gap: 10px;
}
.section {
  padding: 32px 0;
}
.section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}
.section-title {
  font-size: 1.2rem;
  margin-bottom: 14px;
}
.section-head .section-title {
  margin-bottom: 0;
}
.see-more {
  font-size: 0.85rem;
  color: var(--primary);
  text-decoration: none;
  font-weight: 600;
}

@media (max-width: 640px) {
  .hero-title {
    font-size: 1.5rem;
  }
}
</style>
