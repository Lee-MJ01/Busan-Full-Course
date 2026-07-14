<template>
  <div id="app">
    <Header />
    <router-view />
    <Footer />
    <ChatWidget />
  </div>
</template>

<script setup>
import Header from './components/Header.vue'
import Footer from './components/Footer.vue'
import ChatWidget from './components/ChatWidget.vue'
</script>

<style>
/* 전역 스타일은 이미 src/style.css에 있으므로 필요시 여기에 추가 */
main {
  flex: 1;
}
</style>
