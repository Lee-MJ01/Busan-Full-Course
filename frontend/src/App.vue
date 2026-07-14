<script setup>
import { ref } from 'vue'
import KakaoMap from './components/KakaoMap.vue'

const plan = ref({
  spots: [
    { id: '1', title: '해운대', latitude: 35.1580, longitude: 129.1600, order: 1 },
    { id: '2', title: '광안리', latitude: 35.1577, longitude: 129.1185, order: 2 }
  ],
  route: {
    type: 'LineString',
    coordinates: [
      [129.1600, 35.1580],
      [129.1185, 35.1577]
    ]
  }
})
</script>

<template>
  <div class="app-shell">
    <section class="map-pane">
      <KakaoMap :spots="plan.spots" :route="plan.route" />
    </section>
  </div>
</template>

<style>
html, body, #app {
  height: 100%;
  margin: 0;
}
.app-shell {
  height: 100vh;
  display: flex;
  flex-direction: column;
}
.map-pane {
  flex: 1;
}
</style>