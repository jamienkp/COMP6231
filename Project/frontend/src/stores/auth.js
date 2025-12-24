import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/services/api.js'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const isLoggedIn = ref(false)
  const loading = ref(false)

  const login = async (credentials) => {
    loading.value = true
    try {
      // Backend expects username and password as form data (application/x-www-form-urlencoded)
      const formData = new URLSearchParams()
      formData.append('username', credentials.username || credentials.email)
      formData.append('password', credentials.password)
      
      const response = await api.post('/login', formData, {
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded'
        }
      })
      const { access_token } = response.data
      const token = access_token || response.data.token
      
      if (token) {
        localStorage.setItem('token', token)
        // Store username from credentials
        const userData = { username: credentials.username || credentials.email }
        localStorage.setItem('user', JSON.stringify(userData))
        user.value = userData
        isLoggedIn.value = true
      }
    } catch (error) {
      console.error('Login failed:', error)
      // Re-throw with better error message
      if (error.response) {
        const detail = error.response.data?.detail || error.response.data?.message || 'Invalid credentials'
        error.message = detail
      }
      throw error
    } finally {
      loading.value = false
    }
  }

  const signup = async (userData) => {
    loading.value = true
    try {
      // Backend expects username, password, region as form data
      const formData = new URLSearchParams()
      formData.append('username', userData.username || userData.name || userData.email)
      formData.append('password', userData.password)
      formData.append('region', userData.region || 'us')
      
      const response = await api.post('/register', formData, {
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded'
        }
      })
      
      // After registration, automatically login
      if (response.data) {
        await login({
          username: userData.username || userData.name || userData.email,
          password: userData.password
        })
      }
    } catch (error) {
      console.error('Signup failed:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const logout = async () => {
    try {
      // Backend doesn't have logout endpoint, just clear local storage
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      user.value = null
      isLoggedIn.value = false
    } catch (error) {
      console.error('Logout failed:', error)
    }
  }

  const init = () => {
    const storedUser = localStorage.getItem('user')
    const token = localStorage.getItem('token')
    if (storedUser && token) {
      user.value = JSON.parse(storedUser)
      isLoggedIn.value = true
    }
  }

  return { user, isLoggedIn, loading, login, signup, logout, init }
})
