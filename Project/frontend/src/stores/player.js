import { defineStore } from 'pinia'
import { ref, computed, onMounted } from 'vue'
import api from '@/services/api.js'
import { useNotificationStore } from '@/stores/notifications.js'

export const usePlayerStore = defineStore('player', () => {
  // ALL STATE
  const currentTrack = ref(null)
  const isPlaying = ref(false)
  const progress = ref(0)
  const volume = ref(0.5)
  const audio = ref(null)
  const tracks = ref([])
  const loading = ref(false)
  const currentTime = ref(0)
  const duration = ref(0)

  // FALLBACK DATA
  const fallbackTracks = [
    { id: 1, title: 'Blinding Lights', artist: 'The Weeknd', album: 'After Hours', duration: '3:20', src: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3', cover: 'https://images.unsplash.com/photo-1604195214458-c81f8dcd3711?w=300' },
    { id: 2, title: 'Levitating', artist: 'Dua Lipa', album: 'Future Nostalgia', duration: '3:23', src: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3', cover: 'https://images.unsplash.com/photo-1608889172483-0fd2df0c8e1d?w=300' },
    { id: 3, title: 'Watermelon Sugar', artist: 'Harry Styles', album: 'Fine Line', duration: '2:54', src: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3', cover: 'https://images.unsplash.com/photo-1579566929205-d7465e3c9f96?w=300' },
    { id: 4, title: 'Bad Habits', artist: 'Ed Sheeran', album: 'No.6 Collaborations Project', duration: '3:51', src: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-4.mp3', cover: 'https://images.unsplash.com/photo-1594112553195-5b5b5a5b2f12?w=300' },
    { id: 5, title: 'Dynamite', artist: 'BTS', album: 'BE', duration: '3:19', src: 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-5.mp3', cover: 'https://images.unsplash.com/photo-1605807503948-abbeedb74610?w=300' }
  ]

  // Computed: API tracks OR fallback
  const availableTracks = computed(() => tracks.value.length > 0 ? tracks.value : fallbackTracks)

  // API: Fetch tracks (not used, tracks come from other endpoints)
  const fetchTracks = async () => {
    loading.value = true
    try {
      // Try to fetch top tracks as default
      const response = await api.get('/top-tracks', { params: { limit: 20 } })
      if (response.data.results) {
        tracks.value = response.data.results.map(t => ({
          id: t.id,
          title: t.name,
          artist: t.artist_name || 'Unknown',
          album: t.album_name || 'Unknown',
          cover: t.album_cover_url || t.artist_cover_url || '',
          src: t.preview || ''
        }))
      }
    } catch (error) {
      console.error('API failed, using fallback:', error)
      tracks.value = []
    } finally {
      loading.value = false
    }
  }

  // Play track (API + Local Audio)
  // Accepts either a track object or trackId
  const playTrack = async (trackOrId) => {
    let track
    
    // If it's an object, use it directly
    if (typeof trackOrId === 'object' && trackOrId !== null) {
      track = trackOrId
    } else {
      // If it's an ID, try to find it in availableTracks
      track = availableTracks.value.find(t => t.id === trackOrId || t.id === String(trackOrId))
    }
    
    if (!track) {
      console.error('Track not found:', trackOrId)
      try {
        const notificationStore = useNotificationStore()
        notificationStore.error('Track not found')
      } catch (notifError) {
        console.log('Notification store not available:', notifError)
      }
      return
    }

    // Ensure track has required properties
    if (!track.id) {
      console.error('Track missing id:', track)
      try {
        const notificationStore = useNotificationStore()
        notificationStore.error('Track ID is missing')
      } catch (notifError) {
        console.log('Notification store not available:', notifError)
      }
      return
    }

    currentTrack.value = track

    // Initialize audio
    if (!audio.value) {
      audio.value = new Audio()
      audio.value.volume = volume.value
      
      // Progress listener
      audio.value.addEventListener('timeupdate', () => {
        if (audio.value.duration) {
          currentTime.value = audio.value.currentTime
          duration.value = audio.value.duration
          progress.value = (audio.value.currentTime / audio.value.duration) * 100
        }
      })
      
      // Duration listener
      audio.value.addEventListener('loadedmetadata', () => {
        if (audio.value.duration) {
          duration.value = audio.value.duration
        }
      })
      
      // End listener
      audio.value.addEventListener('ended', () => {
        isPlaying.value = false
      })
      
      // Error listener - handle gracefully
      audio.value.addEventListener('error', (e) => {
        console.log('Audio error:', e)
        isPlaying.value = false
        // Don't show error to user - just stop playing
      })
      
      // Handle abort errors (when src changes while loading)
      audio.value.addEventListener('abort', () => {
        // This is normal when switching tracks
        console.log('Audio loading aborted (switching tracks)')
      })
    }

    // Record play in backend
    try {
      await api.post(`/tracks/${track.id}/play`)
    } catch (error) {
      console.log('API play ignored:', error)
    }

    // Get streaming URL from backend (region-restricted)
    let audioUrl = track.src // Fallback to preview URL
    
    try {
      const streamResponse = await api.get(`/stream/${track.id}`)
      if (streamResponse.data && streamResponse.data.streaming_url) {
        audioUrl = streamResponse.data.streaming_url
        console.log('Using streaming URL from backend:', audioUrl)
        
        // Show success message when track is available in user's region
        try {
          const notificationStore = useNotificationStore()
          const userRegion = streamResponse.data.region || 'your region'
          notificationStore.success(
            'Track Available',
            `This track is available in ${userRegion}. Streaming now...`
          )
        } catch (notifError) {
          // Silently fail if notification store is not available
          console.log('Notification store not available:', notifError)
        }
      }
    } catch (error) {
      // Handle region restriction errors
      if (error.response?.status === 403) {
        try {
          const notificationStore = useNotificationStore()
          const errorMessage = error.response?.data?.detail || 'This track is not available in your region'
          notificationStore.error(errorMessage)
        } catch (notifError) {
          console.log('Notification store not available:', notifError)
        }
        isPlaying.value = false
        return // Don't try to play if region-restricted
      }
      
      // For other errors, fall back to preview URL
      console.log('Streaming endpoint not available, using preview URL:', error.response?.status)
      if (error.response?.status !== 404) {
        // Only show notification for non-404 errors (404 is handled silently)
        try {
          const notificationStore = useNotificationStore()
          notificationStore.warning('Using preview audio. Full streaming may not be available.')
        } catch (notifError) {
          console.log('Notification store not available:', notifError)
        }
      }
    }

    // Play audio if URL exists
    if (audioUrl) {
      // Stop any currently playing audio first
      if (audio.value && !audio.value.paused) {
        audio.value.pause()
        audio.value.currentTime = 0
      }
      
      audio.value.src = audioUrl
      
      // Load the new source before playing
      audio.value.load()
      
      try {
        const playPromise = audio.value.play()
        
        // Handle the promise properly to avoid interruption errors
        if (playPromise !== undefined) {
          playPromise
            .then(() => {
              isPlaying.value = true
            })
            .catch((error) => {
              // Silently handle play errors (autoplay restrictions, etc.)
              console.log('Audio playback prevented:', error.name)
              isPlaying.value = false
            })
        } else {
          isPlaying.value = true
        }
      } catch (error) {
        // Silently handle errors
        console.log('Audio playback error:', error.name)
        isPlaying.value = false
      }
    } else {
      // No audio URL available, just mark as playing
      isPlaying.value = true
    }
  }

  // Toggle play/pause
  const togglePlay = async () => {
    if (!audio.value || !currentTrack.value) return
    
    try {
      if (isPlaying.value) {
        audio.value.pause()
        isPlaying.value = false
      } else {
        // Handle play promise properly
        const playPromise = audio.value.play()
        if (playPromise !== undefined) {
          await playPromise
          isPlaying.value = true
        } else {
          isPlaying.value = true
        }
      }
    } catch (error) {
      // Silently handle play errors
      console.log('Toggle play error:', error.name)
      isPlaying.value = false
    }
  }

  // Skip tracks
  const skipNext = () => {
    if (!currentTrack.value || availableTracks.value.length === 0) return
    const currentIndex = availableTracks.value.findIndex(t => t.id === currentTrack.value?.id)
    const nextIndex = (currentIndex + 1) % availableTracks.value.length
    playTrack(availableTracks.value[nextIndex])
  }

  const skipPrev = () => {
    if (!currentTrack.value || availableTracks.value.length === 0) return
    const currentIndex = availableTracks.value.findIndex(t => t.id === currentTrack.value?.id)
    const prevIndex = currentIndex === 0 ? availableTracks.value.length - 1 : currentIndex - 1
    playTrack(availableTracks.value[prevIndex])
  }

  // Controls
  const setVolume = (newVolume) => {
    volume.value = newVolume
    if (audio.value) audio.value.volume = newVolume
  }

  const seek = (percentage) => {
    if (audio.value && audio.value.duration) {
      const newTime = (percentage / 100) * audio.value.duration
      audio.value.currentTime = newTime
      currentTime.value = newTime
      progress.value = percentage
    }
  }
  
  const formatTime = (seconds) => {
    if (!seconds || isNaN(seconds)) return '0:00'
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  onMounted(fetchTracks)

  return {
    currentTrack, isPlaying, progress, volume, tracks, loading,
    currentTime, duration, formatTime,
    availableTracks, fetchTracks, playTrack, togglePlay, skipNext, skipPrev, setVolume, seek
  }
})
