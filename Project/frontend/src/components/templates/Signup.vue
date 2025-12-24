<template>
  <div class="auth-container">
    <div class="auth-card">
      <div class="logo mb-12">
        <h1 class="logo-text">Spotify</h1>
        <p class="logo-subtitle">Create your account</p>
      </div>
      
      <form @submit.prevent="handleSignup" class="form">
        <div class="input-group mb-6">
          <label>Username</label>
          <input v-model="username" type="text" required />
        </div>
        
        <div class="input-group mb-8">
          <label>Password</label>
          <input v-model="password" type="password" required />
        </div>

        <div class="input-group mb-8">
          <label>Confirm Password</label>
          <input v-model="confirmPassword" type="password" required />
        </div>

        <div class="input-group mb-8">
          <label>Region</label>
          <select v-model="region" class="input-select" required>
            <option value="us">United States</option>
            <option value="ca">Canada</option>
            <option value="uk">United Kingdom</option>
            <option value="test">Test</option>
          </select>
        </div>
        
        <button type="submit" class="auth-btn primary w-full mb-6">
          Sign Up
        </button>
      </form>
      
      <button @click="handleGoogleLogin" class="google-btn w-full mb-6">
        <i class="pi pi-google"></i>
        Continue with Google
      </button>
      
      <div class="divider">
        <span>or</span>
      </div>
      
      <p class="signup-prompt">
        Already have an account? 
        <router-link to="/login" class="signup-link">Login</router-link>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth.js'

const router = useRouter()
const authStore = useAuthStore()

const username = ref('')
const password = ref('')
const confirmPassword = ref('')
const region = ref('us')

const handleSignup = async () => {
  if (password.value !== confirmPassword.value) {
    alert('Passwords do not match')
    return
  }
  
  try {
    await authStore.signup({ 
      username: username.value, 
      password: password.value,
      region: region.value
    })
    router.push('/')
  } catch (error) {
    const errorMsg = error.response?.data?.detail || error.message || 'Signup failed'
    alert('Signup failed: ' + errorMsg)
  }
}

const handleGoogleLogin = () => {
  // Google OAuth not implemented in backend yet
  alert('Google login not available yet')
}
</script>

<style scoped lang="scss">
.auth-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #111827 0%, #000000 50%, #111827 100%);
  padding: 2rem;
}

.auth-card {
  width: 100%;
  max-width: 400px;
  background: rgba(24, 24, 24, 0.95);
  backdrop-filter: blur(20px);
  border-radius: 12px;
  padding: 3rem;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.logo-text {
  font-size: 3rem;
  font-weight: 900;
  background: linear-gradient(135deg, #1db954 0%, #1ed760 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 0 0 0.5rem 0;
}

.logo-subtitle {
  color: #b3b3b3;
  font-size: 1rem;
  margin: 0;
}

.input-group {
  label {
    display: block;
    color: #b3b3b3;
    font-size: 0.875rem;
    font-weight: 500;
    margin-bottom: 0.5rem;
  }
  
  input {
    width: 100%;
    padding: 1rem;
    background: rgba(40, 40, 40, 0.8);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 8px;
    color: white;
    font-size: 1rem;
    
    &:focus {
      outline: none;
      border-color: var(--spotify-green);
      box-shadow: 0 0 0 3px rgba(29, 185, 84, 0.1);
    }
    
    &::placeholder {
      color: #6b7280;
    }
  }
  
  select.input-select {
    width: 100%;
    padding: 1rem;
    background: rgba(40, 40, 40, 0.8);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 8px;
    color: white;
    font-size: 1rem;
    cursor: pointer;
    
    &:focus {
      outline: none;
      border-color: var(--spotify-green);
      box-shadow: 0 0 0 3px rgba(29, 185, 84, 0.1);
    }
    
    option {
      background: #181818;
      color: white;
    }
  }
}

.auth-btn {
  padding: 1rem 2rem;
  border-radius: 8px;
  font-weight: 600;
  font-size: 1rem;
  border: none;
  cursor: pointer;
  transition: all 0.2s ease;
  
  &.primary {
    background: var(--spotify-green);
    color: black;
    
    &:hover {
      background: #1ed760;
      transform: translateY(-1px);
    }
  }
}

.google-btn {
  background: #fff;
  color: #333;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  padding: 1rem;
  border-radius: 8px;
  font-weight: 500;
  
  &:hover {
    background: #f8f9fa;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  }
}

.divider {
  position: relative;
  text-align: center;
  color: #6b7280;
  margin: 2rem 0;
  
  &::before {
    content: '';
    position: absolute;
    top: 50%;
    left: 0;
    right: 0;
    height: 1px;
    background: rgba(255,255,255,0.1);
  }
  
  span {
    background: rgba(24,24,24,0.95);
    padding: 0 1rem;
  }
}

.signup-prompt {
  text-align: center;
  color: #b3b3b3;
  
  .signup-link {
    color: var(--spotify-green);
    text-decoration: none;
    font-weight: 600;
    
    &:hover {
      text-decoration: underline;
    }
  }
}
</style>
