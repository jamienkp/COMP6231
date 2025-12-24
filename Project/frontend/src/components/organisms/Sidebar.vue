<template>
  <!-- Desktop Sidebar -->
  <nav class="sidebar-nav" v-show="!isMobile || sidebarOpen">
    <!-- Logo -->
    <div class="logo-section">
      <h1 class="logo">Spotify</h1>
    </div>

    <!-- Navigation -->
    <nav class="nav-section">
      <router-link
        v-for="item in navItems"
        :key="item.icon"
        :to="item.route"
        class="nav-item"
      >
        <i :class="item.icon" class="nav-icon"></i>
        <span class="nav-label">{{ item.label }}</span>
      </router-link>
    </nav>

    <!-- Playlists (Collections/Genres) -->
    <div class="playlists-section">
      <h3 class="playlists-title">Collections</h3>
      <div v-if="loadingCollections" class="text-gray-400 text-sm px-3 py-2">
        Loading...
      </div>
      <div 
        v-for="playlist in playlists" 
        :key="playlist" 
        class="playlist-item"
        @click="() => router.push(`/collections/${encodeURIComponent(playlist)}`)"
      >
        {{ playlist }}
      </div>
      <div v-if="!loadingCollections && playlists.length === 0" class="text-gray-400 text-sm px-3 py-2">
        No collections available
      </div>
    </div>
    <!--authentication-->
    <!-- <div
      v-if="authStore.isLoggedIn"
      class="user-section mt-8 pt-8 border-t border-gray-800"
    > -->
    <div v-if="authStore.isLoggedIn" class="user-section mt-8 pt-8 border-t flex justify-center items-center border-gray-800">
      <div class="user-info flex items-center gap-3">
        <div
          class="user-avatar w-10 h-10 bg-gradient-to-r from-purple-500 to-pink-500 rounded-full flex items-center justify-center"
        >
          {{ (authStore.user?.username || 'S').charAt(0).toUpperCase() }}
        </div>
        <div>
          <p class="text-white font-medium">{{ authStore.user?.username || 'User' }}</p>
        </div>
      </div>

      <button @click="handleLogout" class="logout-btn w-full login">
        Log out
      </button>
    </div>
    
    <div v-else class="user-section mt-8 pt-8 border-t flex justify-center items-center border-gray-800">
      <button @click="handleLogin" class="logout-btn w-full flex items-center login">
        Log In
      </button>
    </div>
  </nav>

  <!-- Mobile Menu Button -->
  <!-- <button 
    class="mobile-menu-btn" 
    @click="toggleSidebar"
    :class="{ 'menu-open': sidebarOpen }"
  >
    <i class="pi" :class="sidebarOpen ? 'pi pi-times' : 'pi pi-bars'"></i>
  </button> -->

  <!-- Mobile Overlay -->
  <div
    v-if="isMobile && sidebarOpen"
    class="mobile-overlay"
    @click="closeSidebar"
  ></div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from '@/stores/auth.js';
import api from '@/services/api.js';

const authStore = useAuthStore() 
const router = useRouter()

const sidebarOpen = ref(false);
const playlists = ref([]);
const loadingCollections = ref(false);

const navItems = [
  { icon: "pi pi-home", label: "Home", route: "/" },
  { icon: "pi pi-search", label: "Search", route: "/search" },
  { icon: "pi pi-bookmark", label: "Library", route: "/library" },
];

const isMobile = computed(() => window.innerWidth < 1024);

const fetchCollections = async () => {
  if (!authStore.isLoggedIn) {
    playlists.value = []
    return
  }
  
  loadingCollections.value = true
  try {
    const response = await api.get('/collections')
    playlists.value = (response.data.genres || []).slice(0, 10) // Limit to 10 for sidebar
  } catch (error) {
    console.error('Failed to fetch collections:', error)
    playlists.value = []
  } finally {
    loadingCollections.value = false
  }
}

// Watch for auth changes to reload collections
watch(() => authStore.isLoggedIn, (isLoggedIn) => {
  if (isLoggedIn) {
    fetchCollections()
  } else {
    playlists.value = []
  }
})

const closeSidebar = () => {
  sidebarOpen.value = false;
};

const handleResize = () => {
  if (window.innerWidth >= 1024) {
    sidebarOpen.value = false;
  }
};

const handleLogin = () => {
  router.push('/login')
};

const handleLogout = () => {
  authStore.logout()
  router.push('/login')
}

// Close sidebar on route change
router.afterEach(() => {
  if (isMobile.value) {
    sidebarOpen.value = false;
  }
});

onMounted(() => {
  window.addEventListener("resize", handleResize);
  if (authStore.isLoggedIn) {
    fetchCollections()
  }
});

onUnmounted(() => {
  window.removeEventListener("resize", handleResize);
});
</script>

<style scoped lang="scss">
// DESKTOP SIDEBAR (same as before)
.sidebar-nav {
  width: 240px;
  height: 100vh;
  background: linear-gradient(180deg, #000000 0%, #121212 100%);
  padding: 32px;
  display: flex;
  flex-direction: column;
  position: fixed;
  top: 0;
  left: 0;
  z-index: 1000;
  overflow-y: auto;
  transform: translateX(0);
  transition: transform 0.3s ease;

  @media (min-width: 1024px) {
    position: sticky;
    transform: none !important;
  }
}

// MOBILE SIDEBAR (slide-in animation)
@media (max-width: 720px) {
  .sidebar-nav {
    width: 280px;
    transform: translateX(-100%);

    &.menu-open {
      transform: translateX(0);
    }
  }
}

// Logo, Nav, Playlists (same as before)
.logo-section {
  margin-bottom: 48px;
}
.logo {
  font-size: 32px;
  font-weight: 900;
  background: linear-gradient(135deg, #1db954 0%, #1ed760 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.nav-section {
  margin-bottom: 48px;

  .nav-item {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 12px 16px;
    margin-bottom: 8px;
    border-radius: 8px;
    color: #b3b3b3;
    text-decoration: none;
    font-weight: 500;
    font-size: 14px;
    transition: all 0.2s ease;
    width: 25px;
    height: 25px;

    &:hover,
    &.router-link-active {
      // background: rgba(54, 54, 54, 0.8);
      color: #1db954;

      .nav-icon {
        transform: scale(1.1);
      }
    }
  }
}

.nav-icon {
  width: 24px;
  height: 24px;
  transition: transform 0.2s ease;
}
.playlists-section {
  flex: 1;
}
.playlists-title {
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
  color: #b3b3b3;
  letter-spacing: 0.05em;
  margin-bottom: 16px;
}
.playlist-item {
  color: #b3b3b3;
  font-size: 14px;
  margin-bottom: 8px;
  padding: 8px 12px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s ease;
  &:hover {
    color: #ffffff;
    background: rgba(54, 54, 54, 0.5);
    margin-left: 8px;
  }
}

// MOBILE BUTTON
.mobile-menu-btn {
  position: fixed;
  top: 20px;
  left: 20px;
  z-index: 1001;
  width: 48px;
  height: 48px;
  background: rgba(24, 24, 24, 0.9);
  backdrop-filter: blur(10px);
  border: none;
  border-radius: 50%;
  color: #b3b3b3;
  font-size: 20px;
  cursor: pointer;
  transition: all 0.2s ease;

  &:hover {
    background: rgba(40, 40, 40, 0.9);
    color: #ffffff;
    transform: scale(1.05);
  }

  &.menu-open {
    background: rgba(29, 185, 84, 0.2);
    color: #1db954;
  }
}

// MOBILE OVERLAY
.mobile-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 999;
  backdrop-filter: blur(4px);
}

// Scrollbar
.sidebar-nav::-webkit-scrollbar {
  width: 6px;
}
.sidebar-nav::-webkit-scrollbar-track {
  background: transparent;
}
.sidebar-nav::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.2);
  border-radius: 3px;
  &:hover {
    background: rgba(255, 255, 255, 0.4);
  }
}

.login {
   &:hover,
    &.router-link-active {
      // background: rgba(54, 54, 54, 0.8);
      color: #1db954;

      .nav-icon {
        transform: scale(1.1);
      }
    }
}
</style>
