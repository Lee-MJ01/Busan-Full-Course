<template>
  <transition name="toast">
    <div v-if="visible" class="toast">
      <span>{{ message }}</span>
      <button v-if="actionLabel" class="action" type="button" @click="$emit('action')">
        {{ actionLabel }} →
      </button>
    </div>
  </transition>
</template>

<script setup>
defineProps({
  visible: { type: Boolean, default: false },
  message: { type: String, default: '' },
  actionLabel: { type: String, default: '' },
})
defineEmits(['action'])
</script>

<style scoped>
.toast {
  position: absolute;
  left: 50%;
  bottom: 20px;
  transform: translateX(-50%);
  background: var(--ink);
  color: #fff;
  padding: 10px 16px;
  border-radius: 999px;
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 0.85rem;
  box-shadow: var(--shadow-md);
  white-space: nowrap;
  z-index: 15;
}
.action {
  background: transparent;
  border: none;
  color: #6fd3c7;
  font-weight: 700;
  cursor: pointer;
  font: inherit;
}
.toast-enter-active,
.toast-leave-active {
  transition: opacity 0.2s, transform 0.2s;
}
.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translate(-50%, 8px);
}
</style>
