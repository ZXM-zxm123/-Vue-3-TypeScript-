import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { User } from '@/types'
import { authApi } from '@/api'

export const useUserStore = defineStore('user', () => {
  const user = ref<User | null>(null)
  const accessToken = ref<string | null>(localStorage.getItem('accessToken'))
  const refreshToken = ref<string | null>(localStorage.getItem('refreshToken'))

  const isLoggedIn = computed(() => !!accessToken.value)

  async function login(usernameOrEmail: string, password: string) {
    const response = await authApi.login(usernameOrEmail, password)
    user.value = response.user
    accessToken.value = response.access_token
    refreshToken.value = response.refresh_token
    
    localStorage.setItem('accessToken', response.access_token)
    localStorage.setItem('refreshToken', response.refresh_token)
    
    return response
  }

  async function register(username: string, email: string, password: string) {
    const response = await authApi.register(username, email, password)
    user.value = response.user
    accessToken.value = response.access_token
    refreshToken.value = response.refresh_token
    
    localStorage.setItem('accessToken', response.access_token)
    localStorage.setItem('refreshToken', response.refresh_token)
    
    return response
  }

  async function fetchCurrentUser() {
    if (!accessToken.value) return
    
    try {
      const response = await authApi.getCurrentUser()
      user.value = response.user
    } catch {
      logout()
    }
  }

  function logout() {
    user.value = null
    accessToken.value = null
    refreshToken.value = null
    
    localStorage.removeItem('accessToken')
    localStorage.removeItem('refreshToken')
  }

  return {
    user,
    accessToken,
    refreshToken,
    isLoggedIn,
    login,
    register,
    fetchCurrentUser,
    logout
  }
})
