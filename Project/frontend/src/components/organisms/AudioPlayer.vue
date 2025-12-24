<template>
  <div class="bg-gray-900 px-8 py-4 border-t border-gray-800 fixed bottom-0 left-0 right-0 z-40">
    <div class="flex items-center gap-4">
      <!-- Track Info -->
      <img 
        :src="currentTrack?.cover || '/placeholder.jpg'" 
        class="w-12 h-12 rounded object-cover"
        alt="Current track"
      />
      
      <div class="flex-1 min-w-0">
        <p class="font-medium text-white truncate">{{ currentTrack?.title }}</p>
        <p class="text-gray-400 text-sm truncate">{{ currentTrack?.artist }}</p>
      </div>

      <!-- Controls -->
      <div class="flex items-center gap-4 flex-1 max-w-md">
        <button 
          @click="playerStore.skipPrev"
          class="text-gray-400 hover:text-white p-2"
        >
          <i class="pi pi-step-backward text-xl"></i>
        </button>
        
        <button 
          @click="togglePlay"
          class="w-12 h-12 bg-white rounded-full flex items-center justify-center text-black hover:scale-105 transition-transform mx-2"
        >
          <i :class="isPlaying ? 'pi pi-pause' : 'pi pi-play'" class="text-xl"></i>
        </button>
        
        <button 
          @click="playerStore.skipNext"
          class="text-gray-400 hover:text-white p-2"
        >
          <i class="pi pi-step-forward text-xl"></i>
        </button>
      </div>

      <!-- Progress -->
      <div class="flex items-center gap-2 flex-1 max-w-md">
        <span class="text-xs text-gray-400 w-12 text-right">
          {{ playerStore.currentTrack && playerStore.duration > 0 ? playerStore.formatTime(playerStore.currentTime) : '0:00' }}
        </span>
        <div 
          class="flex-1 h-1 bg-gray-700 rounded-full cursor-pointer relative group"
          @click="handleSeek"
          ref="progressBarRef"
        >
          <div 
            class="absolute top-0 left-0 h-full bg-spotify-green rounded-full transition-all"
            :style="{ width: playerStore.progress + '%' }"
          ></div>
          <div 
            class="absolute top-1/2 -translate-y-1/2 w-3 h-3 bg-white rounded-full opacity-0 group-hover:opacity-100 transition-opacity"
            :style="{ left: playerStore.progress + '%', transform: 'translate(-50%, -50%)' }"
          ></div>
        </div>
        <span class="text-xs text-gray-400 w-12">
          {{ playerStore.currentTrack && playerStore.duration > 0 ? playerStore.formatTime(playerStore.duration) : '0:00' }}
        </span>
      </div>

      <!-- Volume & More -->
      <div class="flex items-center gap-2">
        <button 
          @click="toggleMute"
          class="text-gray-400 hover:text-white cursor-pointer p-2"
        >
          <i :class="isMuted ? 'pi pi-volume-off' : volumeLevel === 0 ? 'pi pi-volume-off' : volumeLevel < 0.5 ? 'pi pi-volume-down' : 'pi pi-volume-up'"></i>
        </button>
        <div 
          class="w-24 h-1 bg-gray-700 rounded-full cursor-pointer relative group"
          @click="handleVolumeSeek"
          ref="volumeBarRef"
        >
          <div 
            class="absolute top-0 left-0 h-full bg-white rounded-full transition-all"
            :style="{ width: (playerStore.volume * 100) + '%' }"
          ></div>
        </div>
        <i class="pi pi-bars text-gray-400 hover:text-white cursor-pointer p-2"></i>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { usePlayerStore } from '../../stores/player.js'

const playerStore = usePlayerStore()
const { currentTrack, isPlaying, togglePlay, progress, volume, setVolume } = playerStore

const progressBarRef = ref(null)
const volumeBarRef = ref(null)
const isMuted = ref(false)
const previousVolume = ref(0.5)

const volumeLevel = computed(() => isMuted.value ? 0 : volume.value)

const handleSeek = (event) => {
  if (!progressBarRef.value) return
  
  const rect = progressBarRef.value.getBoundingClientRect()
  const clickX = event.clientX - rect.left
  const percentage = (clickX / rect.width) * 100
  playerStore.seek(Math.max(0, Math.min(100, percentage)))
}

const handleVolumeSeek = (event) => {
  if (!volumeBarRef.value) return
  
  const rect = volumeBarRef.value.getBoundingClientRect()
  const clickX = event.clientX - rect.left
  const percentage = Math.max(0, Math.min(100, (clickX / rect.width) * 100))
  const newVolume = percentage / 100
  
  if (isMuted.value && newVolume > 0) {
    isMuted.value = false
  }
  
  setVolume(newVolume)
}

const toggleMute = () => {
  if (isMuted.value) {
    // Unmute - restore previous volume
    setVolume(previousVolume.value)
    isMuted.value = false
  } else {
    // Mute - save current volume and set to 0
    previousVolume.value = volume.value
    setVolume(0)
    isMuted.value = true
  }
}
</script>
