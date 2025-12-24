<template>
  <div>
    <h1 class="text-4xl font-black mb-12">Your Library</h1>
    
    <div v-if="loading" class="text-center text-gray-400">
      Loading your library...
    </div>
    
    <div v-else>
      <section>
        <div class="flex items-center justify-between mb-6">
          <h2 class="text-2xl font-bold">Saved Songs ({{ libraryTracks.length }})</h2>
          <button 
            v-if="libraryTracks.length > 0"
            @click="clearLibrary" 
            class="text-sm text-gray-400 hover:text-white"
          >
            Clear All
          </button>
        </div>
        
        <div v-if="libraryTracks.length > 0" class="space-y-3">
          <TrackCard 
            v-for="track in libraryTracks"
            :key="track.id"
            :track="formatTrack(track)"
            @click="() => handlePlayTrack(track)"
          />
        </div>
        
        <div v-else class="text-center text-gray-400 py-12">
          <p class="mb-4">Your library is empty</p>
          <p class="text-sm">Search for songs and save them to your library</p>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import TrackCard from '@/components/molecules/TrackCard.vue'
import { usePlayerStore } from '@/stores/player.js'
import api from '@/services/api.js'
import debounce from 'lodash.debounce'

const playerStore = usePlayerStore()

const libraryTracks = ref([])
const loading = ref(false)

const fetchLibrary = debounce(async () => {
  loading.value = true
  try {
    const response = await api.get('/library')
    libraryTracks.value = response.data.results || []
  } catch (error) {
    console.error('Failed to fetch library:', error)
    libraryTracks.value = []
  } finally {
    loading.value = false
  }
}, 300)

const formatTrack = (track) => {
  return {
    id: track.id,
    title: track.name,
    artist: track.artist_name || 'Unknown Artist',
    album: track.album_name || 'Unknown Album',
    cover: track.album_cover_url || track.artist_cover_url || '',
    src: track.preview || ''
  }
}

const handlePlayTrack = async (track) => {
  const formattedTrack = formatTrack(track)
  // Pass the full track object to playTrack
  await playerStore.playTrack(formattedTrack)
  
  // Record play in backend (already done in playTrack, but keeping for compatibility)
  try {
    await api.post(`/tracks/${track.id}/play`)
  } catch (error) {
    console.error('Failed to record play:', error)
  }
}

const clearLibrary = async () => {
  if (!confirm('Are you sure you want to remove all songs from your library?')) {
    return
  }
  
  // Remove all tracks one by one (backend doesn't have bulk delete)
  for (const track of libraryTracks.value) {
    try {
      await api.delete(`/library/tracks/${track.id}`)
    } catch (error) {
      console.error(`Failed to remove track ${track.id}:`, error)
    }
  }
  
  await fetchLibrary()
}

onMounted(fetchLibrary)
</script>
