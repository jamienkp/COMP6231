<template>
  <div>
    <SearchBar @search="debouncedSearch" />
    
    <div v-if="loading" class="mt-12 text-center text-gray-400">
      Searching...
    </div>
    
    <div v-else-if="searchResults.length > 0" class="mt-12">
      <h2 class="text-2xl font-bold mb-6">
        <span v-if="isCollection">{{ collectionGenre }} Collection</span>
        <span v-else>Search Results</span>
        ({{ searchResults.length }})
      </h2>
      <div class="space-y-3">
        <TrackCard 
          v-for="track in searchResults"
          :key="track.id"
          :track="formatTrack(track)"
          @click="() => handlePlayTrack(track)"
        />
      </div>
    </div>
    
    <div v-else-if="hasSearched && !loading" class="mt-12 text-center text-gray-400">
      No results found. Try a different search term.
    </div>
    
    <div v-else class="mt-12 text-center text-gray-400">
      Enter a search query to find tracks, artists, or albums.
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { usePlayerStore } from '@/stores/player.js'
import { useNotificationStore } from '@/stores/notifications.js'
import SearchBar from '@/components/molecules/SearchBar.vue'
import TrackCard from '@/components/molecules/TrackCard.vue'
import api from '@/services/api.js'
import debounce from 'lodash.debounce'

const route = useRoute()
const playerStore = usePlayerStore()
const notificationStore = useNotificationStore()

const searchResults = ref([])
const loading = ref(false)
const hasSearched = ref(false)
const isCollection = ref(false)
const collectionGenre = ref('')

const handleSearch = async (query) => {
  if (!query || !query.trim()) {
    searchResults.value = []
    hasSearched.value = false
    return
  }
  
  loading.value = true
  hasSearched.value = true
  isCollection.value = false
  
  try {
    const response = await api.get('/search', {
      params: { q: query }
    })
    searchResults.value = response.data.results || []
  } catch (error) {
    console.error('Search failed:', error)
    searchResults.value = []
    notificationStore.error('Search failed: ' + (error.response?.data?.detail || error.message))
  } finally {
    loading.value = false
  }
}

const debouncedSearch = debounce(handleSearch, 400);

const loadCollection = async (genre) => {
  if (!genre) return
  
  loading.value = true
  isCollection.value = true
  collectionGenre.value = genre
  hasSearched.value = true
  
  try {
    // axios will automatically encode the URL, but we need to ensure proper encoding
    const encodedGenre = encodeURIComponent(genre)
    const response = await api.get(`/collections/${encodedGenre}`, {
      params: { limit: 20 }
    })
    searchResults.value = response.data.results || []
  } catch (error) {
    console.error('Failed to load collection:', error)
    searchResults.value = []
    const errorMsg = error.response?.data?.detail || error.response?.data?.message || error.message || 'Failed to load collection'
    notificationStore.error('Failed to load collection: ' + errorMsg)
  } finally {
    loading.value = false
  }
}

// Watch for route changes (when navigating between collections)
watch(() => route.params.genre, (newGenre) => {
  if (newGenre) {
    // Decode the genre name (handles URL encoding like %20 for spaces)
    const genre = decodeURIComponent(newGenre)
    loadCollection(genre)
  } else {
    // Reset if no genre in route
    searchResults.value = []
    hasSearched.value = false
    isCollection.value = false
  }
}, { immediate: true })

onMounted(() => {
  if (route.params.genre) {
    const genre = decodeURIComponent(route.params.genre)
    loadCollection(genre)
  } else if (route.query.q) {
    debouncedSearch(route.query.q)
  }
})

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
</script>
