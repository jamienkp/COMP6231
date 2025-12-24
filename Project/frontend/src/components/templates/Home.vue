<template>
  <div>
    <div class="mb-12">
      <h1 class="text-6xl font-black mb-4">Good evening</h1>
      <SearchBar @search="handleSearch" />
    </div>

    <!-- Collections/Genres -->
    <section class="mb-12" v-if="collections.length > 0">
      <h2 class="text-2xl font-bold mb-6">Browse by Genre</h2>
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div 
          v-for="genre in collections.slice(0, 8)" 
          :key="genre" 
          class="group cursor-pointer"
          @click="() => $router.push(`/collections/${encodeURIComponent(genre)}`)"
        >
          <div class="w-full aspect-square bg-gradient-to-r from-purple-600 to-pink-600 rounded-lg mb-3 group-hover:scale-105 transition-transform flex items-center justify-center">
            <span class="text-white font-bold text-lg capitalize">{{ genre }}</span>
          </div>
          <h3 class="font-medium capitalize">{{ genre }}</h3>
          <p class="text-gray-400 text-sm">Collection</p>
        </div>
      </div>
    </section>

    <!-- Top Tracks -->
    <section class="mb-12" v-if="topTracks.length > 0">
      <h2 class="text-2xl font-bold mb-6">Your Top Tracks</h2>
      <div class="space-y-3">
        <TrackCard 
          v-for="track in topTracks.slice(0, 10)"
          :key="track.id"
          :track="formatTrack(track)"
          @click="() => handlePlayTrack(track)"
        />
      </div>
    </section>

    <!-- Recently Played -->
    <section v-if="recentlyPlayed.length > 0">
      <h2 class="text-2xl font-bold mb-6">Recently Played</h2>
      <div class="space-y-3">
        <TrackCard 
          v-for="track in recentlyPlayed"
          :key="track.id"
          :track="formatTrack(track)"
          @click="() => handlePlayTrack(track)"
        />
      </div>
    </section>
    
    <div v-if="loading" class="text-center text-gray-400 py-12">
      Loading...
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { usePlayerStore } from '@/stores/player.js'
import SearchBar from '@/components/molecules/SearchBar.vue'
import TrackCard from '@/components/molecules/TrackCard.vue'
import api from '@/services/api.js'

const router = useRouter()
const playerStore = usePlayerStore()

const topTracks = ref([])
const recentlyPlayed = ref([])
const collections = ref([])
const loading = ref(false)

const fetchData = async () => {
  loading.value = true
  try {
    // Fetch top tracks
    try {
      const topResponse = await api.get('/top-tracks', { params: { limit: 10 } })
      topTracks.value = topResponse.data.results || []
    } catch (error) {
      console.error('Failed to fetch top tracks:', error)
    }
    
    // Fetch recently played
    try {
      const recentResponse = await api.get('/recently-played')
      recentlyPlayed.value = recentResponse.data.results || []
    } catch (error) {
      console.error('Failed to fetch recently played:', error)
    }
    
    // Fetch collections/genres
    try {
      const collectionsResponse = await api.get('/collections')
      collections.value = collectionsResponse.data.genres || []
    } catch (error) {
      console.error('Failed to fetch collections:', error)
    }
  } finally {
    loading.value = false
  }
}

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
    // Refresh recently played
    const recentResponse = await api.get('/recently-played')
    recentlyPlayed.value = recentResponse.data.results || []
  } catch (error) {
    console.error('Failed to record play:', error)
  }
}

const handleSearch = (query) => {
  router.push({ path: '/search', query: { q: query } })
}

onMounted(fetchData)
</script>
