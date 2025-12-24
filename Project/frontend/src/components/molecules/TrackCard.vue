<template>
  <div 
    class="flex items-center gap-4 p-4 hover:bg-gray-800 rounded-lg cursor-pointer transition-all group relative"
    @click="$emit('click', track.id)"
  >
    <div class="w-12 h-12 rounded-lg bg-gradient-to-r from-spotify-green to-green-600 flex items-center justify-center text-black font-bold group-hover:scale-110 transition-transform overflow-hidden">
      <img v-if="track.cover" :src="track.cover" :alt="track.title" class="w-full h-full object-cover" />
      <span v-else>{{ track.title?.charAt(0) || '?' }}</span>
    </div>
    
    <div class="flex-1 min-w-0">
      <p class="font-medium text-white truncate">{{ track.title }}</p>
      <p class="text-gray-400 text-sm truncate">{{ track.artist }}</p>
    </div>
    
    <span class="text-gray-400 text-sm">{{ track.duration || '' }}</span>
    
    <button 
      @click.stop="handleSaveToLibrary"
      class="opacity-0 group-hover:opacity-100 transition-opacity p-2 hover:bg-gray-700 rounded"
      :title="isSaved ? 'Remove from library' : 'Save to library'"
    >
      <i :class="isSaved ? 'pi pi-heart-fill text-spotify-green' : 'pi pi-heart text-gray-400'"></i>
    </button>
  </div>
</template>

<script setup>
import { defineProps, defineEmits, ref, onMounted } from 'vue'
import api from '@/services/api.js'
import { useNotificationStore } from '@/stores/notifications.js'

const notificationStore = useNotificationStore()

const props = defineProps({
  track: {
    type: Object,
    required: true
  }
})

defineEmits(['click'])
const isSaved = ref(false)

const checkIfSaved = async () => {
  if (!props.track?.id) return
  try {
    const response = await api.get('/library')
    const libraryTracks = response.data.results || []
    isSaved.value = libraryTracks.some(t => t.id === props.track.id)
  } catch (error) {
    console.error('Failed to check library:', error)
  }
}

const handleSaveToLibrary = async () => {
  if (!props.track?.id) return
  
  try {
    if (isSaved.value) {
      await api.delete(`/library/tracks/${props.track.id}`)
      isSaved.value = false
      notificationStore.success('Removed from library')
    } else {
      await api.post(`/library/tracks/${props.track.id}`)
      isSaved.value = true
      notificationStore.success('Saved to library')
    }
  } catch (error) {
    console.error('Failed to update library:', error)
    notificationStore.error('Failed to update library: ' + (error.response?.data?.detail || error.message))
  }
}

onMounted(checkIfSaved)
</script>
