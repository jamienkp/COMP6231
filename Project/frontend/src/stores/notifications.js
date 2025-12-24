import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useNotificationStore = defineStore('notifications', () => {
  const notifications = ref([])

  const showNotification = (message, type = 'info', duration = 3000, title = null) => {
    const id = Date.now() + Math.random()
    const notification = {
      id,
      message,
      title,
      type, // 'success', 'error', 'info', 'warning'
      duration
    }
    
    notifications.value.push(notification)
    
    // Auto-remove after duration
    if (duration > 0) {
      setTimeout(() => {
        removeNotification(id)
      }, duration)
    }
    
    return id
  }

  const removeNotification = (id) => {
    const index = notifications.value.findIndex(n => n.id === id)
    if (index > -1) {
      notifications.value.splice(index, 1)
    }
  }

  // Helper to support both (message) and (title, message) formats
  const createNotification = (type, titleOrMessage, messageOrDuration, duration = 3000) => {
    // If second param is undefined or a number, treat first as message only
    if (messageOrDuration === undefined || typeof messageOrDuration === 'number') {
      const msg = titleOrMessage
      const dur = typeof messageOrDuration === 'number' ? messageOrDuration : duration
      return showNotification(msg, type, dur)
    }
    // Otherwise, treat as (title, message) or (title, message, duration)
    const dur = typeof duration === 'number' ? duration : 3000
    return showNotification(messageOrDuration, type, dur, titleOrMessage)
  }

  const success = (titleOrMessage, messageOrDuration, duration = 3000) => {
    return createNotification('success', titleOrMessage, messageOrDuration, duration)
  }
  const error = (titleOrMessage, messageOrDuration, duration = 3000) => {
    return createNotification('error', titleOrMessage, messageOrDuration, duration)
  }
  const info = (titleOrMessage, messageOrDuration, duration = 3000) => {
    return createNotification('info', titleOrMessage, messageOrDuration, duration)
  }
  const warning = (titleOrMessage, messageOrDuration, duration = 3000) => {
    return createNotification('warning', titleOrMessage, messageOrDuration, duration)
  }

  return {
    notifications,
    showNotification,
    removeNotification,
    success,
    error,
    info,
    warning
  }
})

