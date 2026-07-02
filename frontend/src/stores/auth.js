import { defineStore } from 'pinia'
import { api } from '@/boot/axios'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: JSON.parse(localStorage.getItem('user') || 'null'),
    token: localStorage.getItem('token') || null,
    loading: false
  }),

  getters: {
    isLoggedIn: (state) => !!state.token,
    isAdmin: (state) => state.user?.role === 'admin',
    isMentor: (state) => state.user?.role === 'mentor',
    isAsesor: (state) => state.user?.role === 'asesor',
    isSertifikasi: (state) => state.user?.role === 'sertifikasi',
    isPeserta: (state) => state.user?.role === 'peserta',
    isStaff: (state) => ['admin', 'mentor', 'asesor', 'sertifikasi'].includes(state.user?.role),
    userName: (state) => state.user?.full_name || 'User',
    userRole: (state) => state.user?.role || 'guest',
    roleLabel: (state) => {
      const labels = {
        peserta: 'Peserta',
        mentor: 'Mentor/Fasilitator',
        asesor: 'Asesor',
        admin: 'Administrator',
        sertifikasi: 'Panel Sertifikasi'
      }
      return labels[state.user?.role] || 'Guest'
    }
  },

  actions: {
    async login(email, password) {
      this.loading = true
      try {
        const { data } = await api.post('/api/auth/login', { email, password })
        this.token = data.access_token
        this.user = data.user
        localStorage.setItem('token', data.access_token)
        localStorage.setItem('user', JSON.stringify(data.user))
        return data
      } finally {
        this.loading = false
      }
    },

    async register(userData) {
      this.loading = true
      try {
        const { data } = await api.post('/api/auth/register', userData)
        this.token = data.access_token
        this.user = data.user
        localStorage.setItem('token', data.access_token)
        localStorage.setItem('user', JSON.stringify(data.user))
        return data
      } finally {
        this.loading = false
      }
    },

    logout() {
      this.token = null
      this.user = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    },

    async fetchUser() {
      if (!this.token) return
      try {
        const { data } = await api.get('/api/auth/me')
        this.user = data
        localStorage.setItem('user', JSON.stringify(data))
      } catch {
        this.logout()
      }
    }
  }
})
