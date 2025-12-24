<template>
  <TransitionGroup
    name="notification"
    tag="div"
    class="fixed top-4 right-4 z-50 space-y-2"
  >
    <div
      v-for="notification in notifications"
      :key="notification.id"
      :class="[
        'min-w-[300px] max-w-md p-4 rounded-lg shadow-lg flex items-start gap-3',
        getNotificationClass(notification.type)
      ]"
    >
      <i :class="getIconClass(notification.type)" class="text-xl mt-0.5"></i>
      <div class="flex-1">
        <p v-if="notification.title" class="text-sm font-semibold mb-1">{{ notification.title }}</p>
        <p class="text-sm" :class="notification.title ? 'font-normal' : 'font-medium'">{{ notification.message }}</p>
      </div>
      <button
        @click="removeNotification(notification.id)"
        class="text-gray-400 hover:text-white transition-colors"
      >
        <i class="pi pi-times"></i>
      </button>
    </div>
  </TransitionGroup>
</template>

<script setup>
import { useNotificationStore } from '@/stores/notifications.js'
import { storeToRefs } from 'pinia'

const notificationStore = useNotificationStore()
const { notifications } = storeToRefs(notificationStore)
const { removeNotification } = notificationStore

const getNotificationClass = (type) => {
  const classes = {
    success: 'bg-green-600 text-white',
    error: 'bg-red-600 text-white',
    info: 'bg-blue-600 text-white',
    warning: 'bg-yellow-600 text-white'
  }
  return classes[type] || classes.info
}

const getIconClass = (type) => {
  const icons = {
    success: 'pi pi-check-circle',
    error: 'pi pi-exclamation-circle',
    info: 'pi pi-info-circle',
    warning: 'pi pi-exclamation-triangle'
  }
  return icons[type] || icons.info
}
</script>

<style scoped>
.notification-enter-active,
.notification-leave-active {
  transition: all 0.3s ease;
}

.notification-enter-from {
  opacity: 0;
  transform: translateX(100%);
}

.notification-leave-to {
  opacity: 0;
  transform: translateX(100%);
}

.notification-move {
  transition: transform 0.3s ease;
}
</style>

