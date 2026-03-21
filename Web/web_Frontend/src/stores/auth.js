import { defineStore } from 'pinia'
import api from '../api'
import router from '../router'

// 认证状态管理
export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || null,
    user: JSON.parse(localStorage.getItem('user')) || null,
    isLoading: false
  }),

  getters: {
    isAuthenticated: (state) => !!state.token,
    userRole: (state) => state.user?.role || 'user'
  },

  actions: {
    // 登录
    async login(username, password) {
      this.isLoading = true
      try {
        const response = await api.auth.login({ username, password })
        if (response.code === 200) {
          this.token = response.data.token
          this.user = response.data.user
          localStorage.setItem('token', response.data.token)
          localStorage.setItem('user', JSON.stringify(response.data.user))
          return true
        }
        return false
      } catch (error) {
        console.error('Login error:', error)
        return false
      } finally {
        this.isLoading = false
      }
    },

    // 登出
    async logout() {
      try {
        await api.auth.logout()
      } catch (error) {
        console.error('Logout error:', error)
      } finally {
        this.token = null
        this.user = null
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        // 跳转到登录页，并替换当前历史记录，防止后退
        router.replace('/login')
      }
    },

    // 检查登录状态
    checkLoginStatus() {
      const token = localStorage.getItem('token')
      const user = localStorage.getItem('user')
      if (token && user) {
        this.token = token
        this.user = JSON.parse(user)
      }
    }
  }
})