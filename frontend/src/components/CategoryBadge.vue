<template>
  <span class="badge" :style="{ color: cat.color, background: cat.bg }">
    {{ cat.label }}
  </span>
</template>

<script setup>
import { computed } from 'vue'
import { getCategory } from '@/constants/categories'

const props = defineProps({
  category: { type: String, required: true },
})

const cat = computed(() => getCategory(props.category))
</script>
