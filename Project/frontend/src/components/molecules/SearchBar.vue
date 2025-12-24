<template>
  <div class="relative w-full max-w-2xl mx-auto">
    <div class="flex items-center bg-gray-800 rounded-3xl p-3 gap-3">
      <i class="pi pi-search text-gray-400"></i>
      <input 
        v-model="searchQuery"
        type="text" 
        placeholder="What do you want to listen to?"
        class="bg-transparent outline-none flex-1 text-white placeholder-gray-400"
        @input="handleSearch"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, defineEmits } from 'vue'

const emit = defineEmits(['search'])
const searchQuery = ref('')

const handleSearch = () => {
  emit('search', searchQuery.value)
}
</script>
