<template>
  <i :class="iconClass" class="w-5 h-5"></i>
</template>

<script setup>
import { icon, computed, defineProps } from 'vue'
defineProps({
  icon: { type: String, required: true }
})

const iconClass = computed(() => {
  const icons = {
    play: 'pi pi-play',
    pause: 'pi pi-pause',
    next: 'pi pi-chevron-right',
    prev: 'pi pi-chevron-left',
    volume: 'pi pi-volume-up'
  }
  return icons[icon] || 'pi pi-circle'
})
</script>
