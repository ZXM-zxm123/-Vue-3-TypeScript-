import axios from 'axios'
import type {
  User,
  Vocabulary,
  GameScore,
  LeaderboardItem
} from '@/types'

const API_BASE_URL = '/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('accessToken')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      const refreshToken = localStorage.getItem('refreshToken')
      if (refreshToken) {
        try {
          const response = await axios.post(`${API_BASE_URL}/auth/refresh`, {}, {
            headers: { Authorization: `Bearer ${refreshToken}` }
          })
          const newAccessToken = response.data.access_token
          localStorage.setItem('accessToken', newAccessToken)
          originalRequest.headers.Authorization = `Bearer ${newAccessToken}`
          return api(originalRequest)
        } catch {
          localStorage.removeItem('accessToken')
          localStorage.removeItem('refreshToken')
          window.location.href = '/login'
        }
      }
    }
    return Promise.reject(error)
  }
)

export const authApi = {
  login: async (usernameOrEmail: string, password: string) => {
    const response = await api.post('/auth/login', {
      username: usernameOrEmail.includes('@') ? undefined : usernameOrEmail,
      email: usernameOrEmail.includes('@') ? usernameOrEmail : undefined,
      password
    })
    return response.data
  },

  register: async (username: string, email: string, password: string) => {
    const response = await api.post('/auth/register', {
      username,
      email,
      password
    })
    return response.data
  },

  getCurrentUser: async () => {
    const response = await api.get('/auth/me')
    return response.data
  }
}

export const vocabularyApi = {
  getVocabularies: async (): Promise<{ vocabularies: Vocabulary[] }> => {
    const response = await api.get('/vocabulary/')
    return response.data
  },

  getVocabulary: async (id: number): Promise<{ vocabulary: Vocabulary }> => {
    const response = await api.get(`/vocabulary/${id}`)
    return response.data
  },

  createVocabulary: async (data: {
    name: string
    words: { english: string; chinese: string }[]
    is_public?: boolean
  }): Promise<{ vocabulary: Vocabulary }> => {
    const response = await api.post('/vocabulary/', data)
    return response.data
  },

  uploadVocabulary: async (file: File, name?: string): Promise<{ vocabulary: Vocabulary }> => {
    const formData = new FormData()
    formData.append('file', file)
    if (name) {
      formData.append('name', name)
    }
    const response = await api.post('/vocabulary/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data
  },

  updateVocabulary: async (id: number, data: Partial<Vocabulary> & { words?: { english: string; chinese: string }[] }): Promise<{ vocabulary: Vocabulary }> => {
    const response = await api.put(`/vocabulary/${id}`, data)
    return response.data
  },

  deleteVocabulary: async (id: number): Promise<void> => {
    await api.delete(`/vocabulary/${id}`)
  }
}

export const gameApi = {
  submitScore: async (data: {
    score: number
    max_combo: number
    steps_used: number
    vocabulary_name?: string
  }): Promise<{ score: GameScore }> => {
    const response = await api.post('/game/scores', data)
    return response.data
  },

  getMyScores: async (page = 1, perPage = 20): Promise<{
    scores: GameScore[]
    total: number
    page: number
    per_page: number
    pages: number
  }> => {
    const response = await api.get(`/game/scores/my?page=${page}&per_page=${perPage}`)
    return response.data
  },

  getMyBestScores: async (): Promise<{ best_scores: Array<{
    vocabulary_name: string
    best_score: number
    best_combo: number
    games_played: number
  }> }> => {
    const response = await api.get('/game/scores/my/best')
    return response.data
  },

  getLeaderboard: async (page = 1, perPage = 20, vocabularyName?: string): Promise<{
    leaderboard: LeaderboardItem[]
    total: number
    page: number
    per_page: number
    pages: number
  }> => {
    let url = `/game/leaderboard?page=${page}&per_page=${perPage}`
    if (vocabularyName) {
      url += `&vocabulary_name=${encodeURIComponent(vocabularyName)}`
    }
    const response = await api.get(url)
    return response.data
  }
}

export default api
