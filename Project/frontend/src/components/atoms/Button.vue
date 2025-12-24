<template>
  <button 
    :class="[
      'px-4 py-2 rounded-full font-medium transition-all duration-200 flex items-center gap-2',
      type === 'primary' ? 'bg-spotify-green text-black hover:bg-opacity-90' : '',
      type === 'secondary' ? 'bg-gray-800 hover:bg-gray-700 text-gray-200' : '',
      size === 'sm' ? 'px-3 py-1 text-sm' : '',
      disabled ? 'opacity-50 cursor-not-allowed' : 'hover:scale-105'
    ]"
    :disabled="disabled"
    @click="$emit('click')"
  >
    <slot />
  </button>
</template>

<script setup>
defineProps({
  type: { type: String, default: 'primary' },
  size: { type: String, default: 'md' },
  disabled: Boolean
})

defineEmits(['click'])
</script>
