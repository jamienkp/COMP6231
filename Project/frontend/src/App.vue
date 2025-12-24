<template>
  <div class="h-screen flex">
    <!-- Sidebar -->
    <Sidebar v-if="showSidebar"/>
    
    <!-- Main Content -->
    <div class="flex-1 flex flex-col overflow-hidden">
      <main class="flex-1 overflow-y-auto p-8 pb-24">
        <router-view />
      </main>
      
      <!-- Persistent Player -->
      <AudioPlayer v-if="showSidebar"/>
    </div>
    
    <!-- Notification Toasts -->
    <NotificationToast />
  </div>
</template>

<script setup>
import Sidebar from './components/organisms/Sidebar.vue'
import AudioPlayer from './components/organisms/AudioPlayer.vue'
import NotificationToast from './components/atoms/NotificationToast.vue'
import { useAuthStore } from '@/stores/auth.js'
import { useRoute } from 'vue-router'
import { computed, onMounted, onErrorCaptured } from 'vue'
import { useNotificationStore } from '@/stores/notifications.js'

const route = useRoute()
const notificationStore = useNotificationStore()

const showSidebar = computed(() => route.path !== '/login' && route.path !== '/signup')

const authStore = useAuthStore()
authStore.init()

// Global error handler
onErrorCaptured((err, instance, info) => {
  console.error('Component error:', err, info)
  // Only show error if it's not a Pinia initialization error
  if (!err.message?.includes('getActivePinia') && !err.message?.includes('active Pinia')) {
    try {
      notificationStore.error('Something went wrong. Please try again.')
    } catch (notifError) {
      console.error('Could not show error notification:', notifError)
    }
  }
  return false // Prevent error from propagating
})

// Handle unhandled promise rejections
onMounted(() => {
  window.addEventListener('unhandledrejection', (event) => {
    console.error('Unhandled promise rejection:', event.reason)
    // Prevent default browser error display
    event.preventDefault()
    // Only show error if it's not a Pinia initialization error
    if (!event.reason?.message?.includes('getActivePinia') && 
        !event.reason?.message?.includes('active Pinia')) {
      try {
        const errorMsg = event.reason?.message || 'An unexpected error occurred'
        notificationStore.error(errorMsg)
      } catch (notifError) {
        console.error('Could not show error notification:', notifError)
      }
    }
  })
  
  // Handle general errors
  window.addEventListener('error', (event) => {
    // Only handle errors that aren't already handled
    if (event.error && !event.error.handled) {
      console.error('Global error:', event.error)
      // Don't show audio-related errors to users
      if (!event.error.message?.includes('play()') && 
          !event.error.message?.includes('pause()') &&
          !event.error.message?.includes('interrupted')) {
        notificationStore.error('An error occurred. Please refresh the page.')
      }
      event.error.handled = true
    }
  })
})
</script>
